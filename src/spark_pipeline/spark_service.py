"""Điều phối Spark; giao diện chỉ gọi hàm, không tính nghiệp vụ bằng Pandas."""
import time, uuid
from datetime import datetime,timezone
from pathlib import Path
from src.data_generation.prepare import dataset_version
from .spark_session import ROOT
from .spark_reader import read_staging
from .spark_validation import validate_tables
from .spark_sales import build_sales
from .spark_analytics_df import filter_sales, analytics_df, collect_report
from .spark_analytics_sql import analytics_sql
from .spark_inspection import inspect_frame,runtime_info
from .spark_export import export_reports,write_json,export_parquet,csv_bytes

def load_dataset(spark,folder):
    """Nạp phiên bản theo checksum thực tế. Spark validate/join/materialize một lần."""
    folder=Path(folder); version=dataset_version(folder)
    spark.sparkContext.setJobGroup(f'load-{version}','Đọc, kiểm tra và join dữ liệu')
    try:
        clean,rejected,quality=validate_tables(read_staging(spark,folder))
        sales=build_sales(clean)
        bounds=sales.agg({'OrderDate':'min'}).first()[0],sales.agg({'OrderDate':'max'}).first()[0]
        countries=[r[0] for r in sales.select('Country').distinct().orderBy('Country').collect()]
        preview={t:[r.asDict() for r in df.limit(100).collect()] for t,df in clean.items()}
        return {'version':version,'clean':clean,'rejected':rejected,'quality':quality,'sales':sales,'bounds':bounds,'countries':countries,'preview':preview}
    finally:
        spark.sparkContext.setLocalProperty('spark.jobGroup.id',None)
        spark.sparkContext.setLocalProperty('spark.job.description',None)

def release_dataset(data):
    for df in [data['sales'],*data['clean'].values(),*data['rejected'].values()]: df.unpersist()

def run_analysis(spark,data,country=None,start=None,end=None,top_n=10,engine='DataFrame API',compare=False,export=False):
    """Một submit → Spark actions thật. Kết quả nhỏ giữ Decimal, metadata/plan lưu theo run_id."""
    if engine not in ('DataFrame API','Spark SQL'): raise ValueError('Engine không hợp lệ.')
    filtered=filter_sales(data['sales'],country,start,end,top_n)
    run_id=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'_'+uuid.uuid4().hex[:6]
    dest=ROOT/'output'/data['version']/run_id
    began=time.perf_counter()
    started_utc=datetime.now(timezone.utc).isoformat()
    sc=spark.sparkContext; sc.setJobGroup(run_id,f'{engine}: báo cáo bán hàng',interruptOnCancel=True)
    try:
        frames=analytics_df(filtered,top_n) if engine=='DataFrame API' else analytics_sql(filtered,top_n)
        report=collect_report(frames)
        comparison=None
        if compare:
            df_report=collect_report(analytics_df(filtered,top_n)); sql_report=collect_report(analytics_sql(filtered,top_n))
            differences=[k for k in report if df_report[k]!=sql_report[k]]
            comparison={'status':'FAIL' if differences else 'PASS','differences':differences,'dataframe':df_report,'sql':sql_report}
        inspection=inspect_frame(frames['top_products'])
        metadata={'run_id':run_id,'dataset_version':data['version'],'filters':{'country':country,'start':str(start) if start else None,'end':str(end) if end else None,'top_n':top_n},
            'engine':engine,'started_utc':started_utc,'elapsed_seconds':time.perf_counter()-began,
            'timing_scope':'filter plan + aggregate collect + optional comparison + inspect; excludes startup/validation/export',
            'spark':runtime_info(spark),'job_ids':list(sc.statusTracker().getJobIdsForGroup(run_id))}
        export_reports(report,metadata,dest)
        write_json(dest/'inspection.json',inspection)
        (dest/'formatted_plan.txt').write_text(inspection['formatted'],encoding='utf-8')
        (dest/'extended_plan.txt').write_text(inspection['extended'],encoding='utf-8')
        if comparison: write_json(dest/'comparison.json',comparison)
        if export:
            roundtrip=export_parquet(spark,data['clean'],data['rejected'],data['sales'],data['version'],ROOT)
            write_json(dest/'parquet_roundtrip.json',roundtrip)
        write_json(dest/'quality.json',data['quality'])
        quality_rows=[{'table':t,**{k:v for k,v in q.items() if k!='error_flags'}} for t,q in data['quality'].items()]
        (dest/'quality.csv').write_bytes(csv_bytes(quality_rows,['table','raw_rows','accepted_rows','rejected_rows','duplicates_removed']))
        return {'report':report,'metadata':metadata,'inspection':inspection,'comparison':comparison,'output':dest.relative_to(ROOT).as_posix()}
    finally:
        sc.setLocalProperty('spark.jobGroup.id',None); sc.setLocalProperty('spark.job.description',None)
        sc.setLocalProperty('spark.job.interruptOnCancel',None)
