"""Runtime local, dùng cùng interpreter cho driver và Python workers."""
import os
import sys
from pathlib import Path
from pyspark.sql import SparkSession

ROOT = Path(__file__).resolve().parents[2]

def create_spark(name="Northwind Sales"):
    """Đầu vào tên ứng dụng; đầu ra một SparkSession local. Khởi tạo runtime thật."""
    os.environ['PYSPARK_PYTHON'] = sys.executable
    os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable
    os.environ.setdefault('SPARK_LOCAL_IP', '127.0.0.1')
    for folder in ('evidence/events', 'work/spark-local', 'work/warehouse'):
        (ROOT / folder).mkdir(parents=True, exist_ok=True)
    # [SPARK-01] Khởi tạo SparkSession: điểm vào để xử lý dữ liệu.
    builder = (SparkSession.builder.appName(name)
        .master(os.environ.get('SPARK_MASTER', 'local[4]'))
        .config('spark.sql.shuffle.partitions', '4')
        .config('spark.sql.session.timeZone', 'UTC')
        .config('spark.sql.ansi.enabled', 'false')
        .config('spark.driver.memory', '1g')
        .config('spark.driver.host', '127.0.0.1')
        .config('spark.driver.bindAddress', '127.0.0.1')
        .config('spark.local.dir', str(ROOT / 'work/spark-local'))
        .config('spark.sql.warehouse.dir', (ROOT / 'work/warehouse').as_uri())
        .config('spark.eventLog.enabled', 'true')
        .config('spark.eventLog.dir', (ROOT / 'evidence/events').as_uri())
        .config('spark.ui.enabled', 'true'))
    jar = ROOT / 'runtime/localfs.jar'
    if os.name == 'nt' and jar.exists():
        builder = (builder.config('spark.driver.extraClassPath', str(jar))
            .config('spark.hadoop.fs.file.impl', 'demo.PortableLocalFileSystem'))
    spark = builder.getOrCreate()
    spark.sparkContext.setCheckpointDir(str(ROOT / 'work/checkpoints'))
    spark.sparkContext.setLogLevel('ERROR')
    return spark
