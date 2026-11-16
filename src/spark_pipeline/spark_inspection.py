import contextlib, io

def inspect_frame(df):
    """Quan sát plan/schema/partition thật; explain public API, không tạo số tasks giả."""
    # [SPARK-09] Quan sát kế hoạch, partition và Spark UI qua public API.
    plans={}
    for mode in ('formatted','extended'):
        with contextlib.redirect_stdout(io.StringIO()) as capture: df.explain(mode=mode)
        plans[mode]=capture.getvalue()
    return {'schema':df.schema.jsonValue(),'partitions':df.rdd.getNumPartitions(),**plans}

def runtime_info(spark):
    sc=spark.sparkContext
    return {'spark_version':spark.version,'master':sc.master,'application_id':sc.applicationId,'ui_url':sc.uiWebUrl,'timezone':spark.conf.get('spark.sql.session.timeZone')}
