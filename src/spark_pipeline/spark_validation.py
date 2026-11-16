"""Tất cả cast, quality, duplicate, conflict, FK và cascade dùng Spark."""
from pyspark.sql import functions as F, types as T

KEYS={'Customers':['CustomerID'],'Products':['ProductID'],'Orders':['OrderID'],'OrderDetails':['OrderID','ProductID']}
DESCRIPTIONS={'Customers':['CompanyName','Country'],'Products':['ProductName']}
TYPES={'CustomerID':T.StringType(),'OrderID':T.IntegerType(),'ProductID':T.IntegerType(),
       'OrderDate':T.DateType(),'UnitPrice':T.DecimalType(18,4),'Quantity':T.IntegerType(),'Discount':T.DecimalType(8,4)}

def add_reason(df, condition, code):
    return df.withColumn('_reasons', F.concat(F.col('_reasons'),F.when(condition,F.array(F.lit(code))).otherwise(F.array().cast('array<string>'))))

def validate_tables(staging):
    """Chuỗi nguồn → typed sạch và reject. Grain từng bảng; count/collect là action.
    Dedupe bản giống hệt; reject toàn bộ nhóm khóa xung đột; FK cascade theo chiều phụ thuộc.
    """
    clean={}; rejected={}; quality={}; held=[]
    try:
        for table in ('Customers','Products','Orders','OrderDetails'):
            raw=staging[table].cache(); held.append(raw)
            raw_count=raw.count()
            distinct=raw.dropDuplicates().cache(); held.append(distinct)
            distinct_count=distinct.count()
            df=distinct.withColumn('_reasons',F.array().cast('array<string>'))
            df=add_reason(df,F.col('_corrupt_record').isNotNull(),'CSV_MALFORMED')
            for col in list(df.columns):
                if col.startswith('_'): continue
                trimmed=F.trim(F.col(col))
                source=F.when(F.length(trimmed)>0,trimmed)
                df=df.withColumn(col,source)
            # [SPARK-03] Transformation: chuẩn hóa và kiểm tra dữ liệu trước khi bỏ giá trị nguồn.
            for col in [c for c in TYPES if c in df.columns]:
                source=F.col(col)
                kind=TYPES[col]
                if col=='OrderDate':
                    casted=F.to_date(source,'yyyy-MM-dd')
                    bad_format=~source.rlike(r'^\d{4}-\d{2}-\d{2}$')
                else:
                    casted=source.cast(kind)
                    if isinstance(kind,T.IntegerType): bad_format=~source.rlike(r'^[+-]?\d+$')
                    elif isinstance(kind,T.DecimalType): bad_format=~source.rlike(r'^[+-]?\d+(\.\d{1,4})?$')
                    else: bad_format=F.lit(False)
                df=add_reason(df,source.isNull(),f'MISSING_{col}')
                df=add_reason(df,source.isNotNull() & (casted.isNull() | bad_format),f'PARSE_{col}')
                df=df.withColumn(col,casted)
            for col in DESCRIPTIONS.get(table,[]):
                df=df.withColumn(col,F.coalesce(F.col(col),F.lit('Không xác định')))
            if table=='OrderDetails':
                for condition,code in [(F.col('UnitPrice')<0,'NEGATIVE_PRICE'),(F.col('Quantity')<=0,'INVALID_QUANTITY'),((F.col('Discount')<0)|(F.col('Discount')>1),'INVALID_DISCOUNT')]:
                    df=add_reason(df,condition,code)
            # Action checkpoint: cắt lineage dài của staging/cast để plan không phình khi tự join.
            df=df.checkpoint(eager=True)
            keys=KEYS[table]
            conflicts=df.groupBy(*keys).count().filter('count > 1').select(*keys).withColumn('_conflict',F.lit(True))
            df=df.join(conflicts,keys,'left')
            df=add_reason(df,F.coalesce(F.col('_conflict'),F.lit(False)),'CONFLICTING_KEY').drop('_conflict')
            relations=[]
            if table=='Orders': relations=[('CustomerID','Customers')]
            if table=='OrderDetails': relations=[('OrderID','Orders'),('ProductID','Products')]
            for key,parent in relations:
                # left_anti tìm các khóa mồ côi sau khi dimension/Orders đã được kiểm sạch.
                candidates=df.filter(F.size('_reasons')==0)
                orphans=candidates.select(key).distinct().join(clean[parent].select(key),key,'left_anti').withColumn('_orphan',F.lit(True))
                df=df.join(orphans,key,'left')
                df=add_reason(df,F.coalesce(F.col('_orphan'),F.lit(False)),f'ORPHAN_{parent}').drop('_orphan')
            df=df.cache(); held.append(df)
            bad=df.filter(F.size('_reasons')>0).withColumn('_table',F.lit(table)).withColumn('_description',F.concat_ws('; ',F.col('_reasons'))).cache()
            good=df.filter(F.size('_reasons')==0).drop('_source','_reasons','_corrupt_record').checkpoint(eager=True).cache()
            rejected_count=bad.count(); accepted=good.count()
            flags={r['reason']:r['count'] for r in bad.select(F.explode('_reasons').alias('reason')).groupBy('reason').count().collect()}
            summary={'raw_rows':raw_count,'accepted_rows':accepted,'rejected_rows':rejected_count,'duplicates_removed':raw_count-distinct_count,'error_flags':flags}
            assert raw_count==accepted+rejected_count+summary['duplicates_removed']
            quality[table]=summary; clean[table]=good; rejected[table]=bad
        return clean,rejected,quality
    except Exception:
        for df in list(clean.values())+list(rejected.values()): df.unpersist()
        raise
    finally:
        for df in held: df.unpersist()
