import csv, io, json
from datetime import date,datetime
from decimal import Decimal
from pathlib import Path

REPORT_COLUMNS={'kpi':['Revenue','Orders','Customers','Quantity'], 'monthly':['OrderMonth','Revenue'], 'top_products':['ProductID','ProductName','Revenue','Quantity']}

def json_value(value):
    if isinstance(value,(Decimal,date,datetime)): return str(value)
    raise TypeError(str(type(value)))

def write_json(path,value):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,default=json_value),encoding='utf-8')

def csv_bytes(rows,columns):
    buffer=io.StringIO(newline='')
    writer=csv.DictWriter(buffer,fieldnames=columns,lineterminator='\n')
    writer.writeheader(); writer.writerows(rows)
    return buffer.getvalue().encode('utf-8-sig')

def export_reports(report,metadata,dest):
    dest=Path(dest); dest.mkdir(parents=True,exist_ok=True)
    for key,columns in REPORT_COLUMNS.items(): (dest/f'{key}.csv').write_bytes(csv_bytes(report[key],columns))
    write_json(dest/'metadata.json',metadata)
    write_json(dest/'report.json',report)

def export_parquet(spark,clean,rejected,sales,version,root):
    """Action ghi thư mục Parquet bằng Spark, đọc lại và đối soát cả hai chiều và schema."""
    root=Path(root)
    # [SPARK-10] Action: lưu clean/reject/sales sang Parquet (nhiều part files).
    for table,df in clean.items(): df.write.mode('overwrite').parquet(str(root/'data/clean'/version/table))
    for table,df in rejected.items(): df.write.mode('overwrite').parquet(str(root/'data/rejected'/version/table))
    target=root/'data/clean'/version/'sales'
    sales.write.mode('overwrite').parquet(str(target))
    loaded=spark.read.parquet(str(target))
    passed=(sales.schema.simpleString()==loaded.schema.simpleString()
        and sales.exceptAll(loaded).limit(1).count()==0 and loaded.exceptAll(sales).limit(1).count()==0)
    if not passed: raise ValueError('Parquet round-trip không khớp schema hoặc dữ liệu.')
    return {'status':'PASS','rows':loaded.count(),'schema':loaded.schema.jsonValue(),'relative_path':target.relative_to(root).as_posix()}
