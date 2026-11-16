"""CSV staging: giữ chuỗi gốc trước khi Spark cast."""
import csv, re
from pathlib import Path
from pyspark.sql import functions as F, types as T

REQUIRED = {'Customers':['CustomerID','CompanyName','Country'],
            'Products':['ProductID','ProductName'],
            'Orders':['OrderID','CustomerID','OrderDate'],
            'OrderDetails':['OrderID','ProductID','UnitPrice','Quantity','Discount']}

def read_staging(spark, folder, encoding='utf-8', delimiter=','):
    """Đọc 4 CSV; mỗi dòng là dòng nguồn. Chưa action; Python chỉ kiểm header."""
    result={}
    for table, required in REQUIRED.items():
        path=Path(folder)/f'{table}.csv'
        with path.open(encoding=encoding,newline='') as f:
            header=next(csv.reader(f,delimiter=delimiter))
        # Mapping tường minh qua dạng không khoảng trắng/underscore, không phân biệt hoa thường.
        normalize=lambda s:re.sub(r'[ _]','',s.strip()).lower()
        lookup={normalize(c):c for c in required}
        mapped=[lookup.get(normalize(c),c.strip()) for c in header]
        if len(set(mapped)) != len(mapped) or any(c not in mapped for c in required):
            raise ValueError(f'{table}: thiếu hoặc trùng cột bắt buộc {required}; header={header}')
        schema=T.StructType([T.StructField(c,T.StringType()) for c in mapped]+[T.StructField('_corrupt_record',T.StringType())])
        # [SPARK-02] Đọc CSV thành Spark DataFrame với schema staging chuỗi.
        df=(spark.read.schema(schema).option('header',True).option('encoding',encoding)
            .option('sep',delimiter).option('mode','PERMISSIVE').option('multiLine',True)
            .option('columnNameOfCorruptRecord','_corrupt_record').csv(str(path)))
        result[table]=df.withColumn('_source',F.to_json(F.struct(*[F.col(c) for c in df.columns]),options={'ignoreNullFields':'false'}))
    return result
