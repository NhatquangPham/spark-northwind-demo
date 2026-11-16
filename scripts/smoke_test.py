import sys, json, platform
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.spark_pipeline.spark_session import create_spark, ROOT
spark = create_spark('Northwind runtime smoke')
try:
    value = spark.createDataFrame([(1,), (2,), (3,)], ['value']).groupBy().sum('value').first()[0]
    assert value == 6
    target = ROOT / 'work/smoke.parquet'
    spark.range(3).write.mode('overwrite').parquet(str(target))
    assert spark.read.parquet(str(target)).count() == 3
    result = {'status': 'PASS', 'sum': value, 'parquet_rows': 3, 'python':sys.version,
              'spark':spark.version, 'platform':platform.platform(), 'ui':spark.sparkContext.uiWebUrl}
    (ROOT / 'evidence/runtime_smoke.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))
finally:
    spark.stop()
