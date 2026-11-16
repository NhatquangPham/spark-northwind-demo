import csv, json, shutil
from datetime import date
from decimal import Decimal
from pathlib import Path
import pytest
from pyspark.sql import functions as F
from src.data_generation.prepare import generate,write_tables,dataset_version,tiny_tables
from src.spark_pipeline.spark_session import ROOT
from src.spark_pipeline.spark_reader import read_staging
from src.spark_pipeline.spark_service import load_dataset,release_dataset,run_analysis
from src.spark_pipeline.spark_analytics_df import filter_sales,analytics_df,collect_report
from src.spark_pipeline.spark_analytics_sql import analytics_sql
from src.spark_pipeline.spark_export import export_reports,export_parquet,REPORT_COLUMNS
from src.spark_pipeline.spark_rdd_demo import rdd_demo

@pytest.fixture
def scratch(tmp_path):
    # pytest tmp nằm trong project qua --basetemp khi chạy suite.
    return tmp_path

def get_report(data,country=None,start=None,end=None,n=10,engine='df'):
    frame=filter_sales(data['sales'],country,start,end,n)
    return collect_report(analytics_df(frame,n) if engine=='df' else analytics_sql(frame,n))

def test_generator_reproducible(scratch):
    a=scratch/'a'; b=scratch/'b'
    write_tables(a,generate(123,12,8,30)); write_tables(b,generate(123,12,8,30))
    assert dataset_version(a)==dataset_version(b)
    rows=list(csv.DictReader((a/'OrderDetails.csv').open(encoding='utf-8')))
    assert len({(r['OrderID'],r['ProductID']) for r in rows})==len(rows)
    assert all(Decimal(r['UnitPrice'])>=0 and 0<=Decimal(r['Discount'])<=1 and int(r['Quantity'])>0 for r in rows)

def test_header_missing(spark,scratch):
    write_tables(scratch,tiny_tables())
    (scratch/'Orders.csv').write_text('OrderID,CustomerID\n1,F\n',encoding='utf-8')
    with pytest.raises(ValueError,match='thiếu'): read_staging(spark,scratch)

def test_schema_and_source(tiny,dirty):
    assert tiny['clean']['Orders'].schema['OrderDate'].dataType.simpleString()=='date'
    assert tiny['clean']['Customers'].schema['CustomerID'].dataType.simpleString()=='string'
    assert tiny['clean']['OrderDetails'].schema['UnitPrice'].dataType.simpleString()=='decimal(18,4)'
    assert tiny['sales'].schema['Revenue'].dataType.simpleString()=='decimal(38,8)'
    assert '_source' in dirty['rejected']['Orders'].columns

def test_tiny_independent_expected(tiny):
    report=get_report(tiny)
    assert report['kpi']==[{'Revenue':Decimal('53'),'Orders':2,'Customers':2,'Quantity':6}]
    assert report['monthly']==[{'OrderMonth':date(2023,1,1),'Revenue':Decimal('33')},{'OrderMonth':date(2023,2,1),'Revenue':Decimal('20')}]
    assert [(r['ProductID'],r['Revenue'],r['Quantity']) for r in report['top_products']]==[(1,Decimal('38'),3),(2,Decimal('15'),3)]
    # CatalogPrice=999/888 nên đáp án 53 cũng kiểm tra đúng giá bán chi tiết.

def test_country_inclusive_dates_and_distinct(tiny):
    report=get_report(tiny,'France','2023-01-10','2023-01-10',1)
    assert report['kpi']==[{'Revenue':Decimal('33'),'Orders':1,'Customers':1,'Quantity':5}]
    assert len(report['top_products'])==1
    assert tiny['sales'].count()==3
    assert tiny['sales'].select('OrderID','ProductID').distinct().count()==3

@pytest.mark.parametrize('country,start,end',[('Unknown',None,None),(None,'2025-01-01','2025-02-01')])
def test_empty(tiny,country,start,end):
    report=get_report(tiny,country,start,end)
    assert report['kpi']==[{'Revenue':Decimal(0),'Orders':0,'Customers':0,'Quantity':0}]
    assert report['monthly']==[] and report['top_products']==[]

@pytest.mark.parametrize('start,end,n',[('bad',None,10),('2023-02-01','2023-01-01',10),(None,None,0),(None,None,51),(None,None,True),(None,None,1.5)])
def test_invalid_filters(tiny,start,end,n):
    with pytest.raises(ValueError): filter_sales(tiny['sales'],None,start,end,n)

@pytest.mark.parametrize('country,start,end',[(None,None,None),('France','2023-01-10','2023-01-10'),('Unknown',None,None)])
def test_df_sql_equivalence(tiny,country,start,end):
    assert get_report(tiny,country,start,end)==get_report(tiny,country,start,end,engine='sql')

def test_quality_reconcile_and_flags(dirty):
    expected={'Customers':(6,2,3,1),'Products':(5,3,2,0),'Orders':(7,3,4,0),'OrderDetails':(13,4,8,1)}
    for table,values in expected.items():
        q=dirty['quality'][table]
        assert tuple(q[k] for k in ('raw_rows','accepted_rows','rejected_rows','duplicates_removed'))==values
        assert q['raw_rows']==q['accepted_rows']+q['rejected_rows']+q['duplicates_removed']
    flags=dirty['quality']['OrderDetails']['error_flags']
    assert all(code in flags for code in ['NEGATIVE_PRICE','INVALID_QUANTITY','INVALID_DISCOUNT','PARSE_UnitPrice','PARSE_Quantity','PARSE_Discount','MISSING_OrderID','ORPHAN_Orders','ORPHAN_Products'])
    assert dirty['quality']['Orders']['error_flags']['PARSE_OrderDate']==1
    assert dirty['quality']['Customers']['error_flags']['CONFLICTING_KEY']==2
    assert dirty['sales'].count()==4
    assert get_report(dirty)['kpi'][0]['Revenue']==Decimal('55')
    assert dirty['clean']['Products'].filter('ProductID=4').first()['ProductName']=='Không xác định'

def test_months_across_years(spark):
    data=load_dataset(spark,ROOT/'data/fixtures/years')
    try:
        report=get_report(data)
        assert [str(r['OrderMonth']) for r in report['monthly']]==['2023-01-01','2023-02-01','2024-01-01']
        assert report['kpi'][0]['Revenue']==Decimal('60')
    finally: release_dataset(data)

def test_ties_and_decimal_smallest(spark,scratch):
    tables=tiny_tables()
    tables['OrderDetails']=[[1,2,'10',1,'0'],[1,1,'10',1,'0'],[2,1,'0.0001',1,'0.9999']]
    write_tables(scratch,tables); data=load_dataset(spark,scratch)
    try:
        report=get_report(data)
        assert report['kpi'][0]['Revenue']==Decimal('20.00000001')
        tied=get_report(data,None,'2023-01-10','2023-01-10',1)
        assert tied['top_products'][0]['ProductID']==1
    finally: release_dataset(data)

def test_parquet_roundtrip(spark,tiny,scratch):
    result=export_parquet(spark,tiny['clean'],tiny['rejected'],tiny['sales'],tiny['version'],scratch)
    assert result['status']=='PASS' and result['rows']==3
    loaded=spark.read.parquet(str(scratch/result['relative_path']))
    assert loaded.agg(F.sum('Revenue')).first()[0]==Decimal('53')

def test_csv_and_applied_metadata(spark,tiny,scratch):
    result=run_analysis(spark,tiny,'France','2023-01-10','2023-01-10',2,compare=True)
    dest=ROOT/result['output']
    with (dest/'kpi.csv').open(encoding='utf-8-sig') as f:
        row=next(csv.DictReader(f)); assert Decimal(row['Revenue'])==Decimal('33')
    assert json.loads((dest/'metadata.json').read_text(encoding='utf-8'))['filters']==result['metadata']['filters']
    assert result['comparison']['status']=='PASS'
    assert result['metadata']['job_ids']

def test_version_changes(scratch):
    write_tables(scratch,tiny_tables()); old=dataset_version(scratch)
    path=scratch/'Products.csv'; path.write_text(path.read_text(encoding='utf-8').replace('999','998'),encoding='utf-8')
    assert dataset_version(scratch)!=old

def test_rdd_real(spark):
    assert rdd_demo(spark)=={'status':'PASS','quantities':[(1,3),(2,3)],'fixture':'data/fixtures/tiny'}

def test_main_against_independent_decimal_oracle(spark):
    from tests.oracle import oracle
    data=load_dataset(spark,ROOT/'data/raw')
    try:
        for country,start,end,n in [(None,None,None,10),('France','1997-01-01','1997-12-31',5)]:
            expected=oracle(ROOT/'data/raw',country,start,end,n)
            report=get_report(data,country,start,end,n)
            assert report==expected
            assert get_report(data,country,start,end,n,engine='sql')==expected
    finally: release_dataset(data)
