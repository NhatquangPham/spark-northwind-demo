from pyspark.sql import functions as F
from .spark_reader import read_staging
from .spark_session import ROOT

def rdd_demo(spark):
    """RDD fixture tiny: map/reduceByKey tổng lượng theo SP, collect và đối chiếu DataFrame."""
    stage=read_staging(spark,ROOT/'data/fixtures/tiny')['OrderDetails']
    frame=stage.select(F.col('ProductID').cast('int'),F.col('Quantity').cast('int'))
    quantities=sorted(frame.rdd.map(lambda r:(r['ProductID'],r['Quantity'])).reduceByKey(lambda a,b:a+b).collect())
    expected=sorted((r[0],r[1]) for r in frame.groupBy('ProductID').agg(F.sum('Quantity')).collect())
    assert quantities==expected
    return {'status':'PASS','quantities':quantities,'fixture':'data/fixtures/tiny'}
