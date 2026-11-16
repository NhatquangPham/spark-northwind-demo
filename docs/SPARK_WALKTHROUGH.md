# Đọc code từ CSV đến biểu đồ

Snippets dưới đây được trích từ source thực tế bằng scripts/write_walkthrough.py, không phải pseudocode.

## SPARK-01 · src/spark_pipeline/spark_session.py:16

Khởi tạo SparkSession. local[4] là bốn luồng trên một máy. Python workers dùng đúng interpreter. Event logs/đường dẫn đều nằm trong project.

```python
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
```

## SPARK-02 · src/spark_pipeline/spark_reader.py:25

Python chỉ đọc header metadata. CSV staging chuỗi và _source JSON do Spark đọc; chưa ép kiểu nên lỗi parse còn chẩn đoán được.

```python
        # [SPARK-02] Đọc CSV thành Spark DataFrame với schema staging chuỗi.
        df=(spark.read.schema(schema).option('header',True).option('encoding',encoding)
            .option('sep',delimiter).option('mode','PERMISSIVE').option('multiLine',True)
            .option('columnNameOfCorruptRecord','_corrupt_record').csv(str(path)))
        result[table]=df.withColumn('_source',F.to_json(F.struct(*[F.col(c) for c in df.columns]),options={'ignoreNullFields':'false'}))
    return result
```

## SPARK-03 · src/spark_pipeline/spark_validation.py:30

Trim/null/cast bằng Spark built-ins. Reason flags giữ lỗi. Count/collect/checkpoint là action; checkpoint giúp cắt lineage tự join. Nhóm conflict reject toàn bộ, FK left_anti chạy trên parent sạch.

```python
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
```

## SPARK-04 · src/spark_pipeline/spark_sales.py:9

Ghép Details→Orders→Customers→Products. N:1 nhờ validation khóa. select dùng aliases rõ ràng; count trước/sau đối soát grain.

```python
    # [SPARK-04] Join: ghép chi tiết → đơn → khách → sản phẩm đã kiểm khóa.
    joined=(details.join(orders,F.col('d.OrderID')==F.col('o.OrderID'))
        .join(customers,F.col('o.CustomerID')==F.col('c.CustomerID'))
        .join(products,F.col('d.ProductID')==F.col('p.ProductID'))
        .select('d.OrderID','o.OrderDate','o.CustomerID','c.CompanyName','c.Country','d.ProductID','p.ProductName','d.UnitPrice','d.Quantity','d.Discount'))
    # [SPARK-05] Transformation: doanh thu từng dòng bằng giá bán, không dùng CatalogPrice.
    # Giá (14 chữ số nguyên) × integer dương (tối đa 10) vừa decimal(28,4).
    # Cast trung gian loại precision dư của quy tắc nhân, giữ đủ 8 chữ số sau hai phép nhân.
    line_amount=(F.col('UnitPrice')*F.col('Quantity').cast('decimal(10,0)')).cast('decimal(28,4)')
    sales=(joined.withColumn('Revenue',(line_amount*(F.lit(1).cast('decimal(1,0)')-F.col('Discount'))).cast('decimal(38,8)'))
```

## SPARK-05 · src/spark_pipeline/spark_sales.py:14

Revenue dùng giá bán chi tiết, lượng và discount fraction. Decimal trung gian giữ đủ 8 chữ số thập phân; null overflow bị chặn.

```python
    # [SPARK-05] Transformation: doanh thu từng dòng bằng giá bán, không dùng CatalogPrice.
    # Giá (14 chữ số nguyên) × integer dương (tối đa 10) vừa decimal(28,4).
    # Cast trung gian loại precision dư của quy tắc nhân, giữ đủ 8 chữ số sau hai phép nhân.
    line_amount=(F.col('UnitPrice')*F.col('Quantity').cast('decimal(10,0)')).cast('decimal(28,4)')
    sales=(joined.withColumn('Revenue',(line_amount*(F.lit(1).cast('decimal(1,0)')-F.col('Discount'))).cast('decimal(38,8)'))
        .withColumn('OrderMonth',F.trunc('OrderDate','month')).cache())
    if sales.count()!=clean['OrderDetails'].count():
        sales.unpersist(); raise ValueError('Join không bảo toàn grain (fan-out hoặc mất dòng).')
    if sales.filter(F.col('Revenue').isNull()).limit(1).count():
        sales.unpersist(); raise ValueError('Doanh thu overflow Decimal; không tiếp tục báo cáo.')
```

## SPARK-06 · src/spark_pipeline/spark_analytics_df.py:13

filter Sales theo Country/ngày inclusive, groupBy/agg/orderBy/limit dựng kế hoạch lười. KPI dùng countDistinct để không đếm đơn nhiều dòng nhiều lần.

```python
    # [SPARK-06] Transformation: lọc các dòng bán hàng theo quốc gia khách hàng và ngày.
    if country: sales=sales.filter(F.col('Country')==F.lit(country))
    if start: sales=sales.filter(F.col('OrderDate')>=F.lit(start))
    if end: sales=sales.filter(F.col('OrderDate')<=F.lit(end))
    return sales

def analytics_df(filtered,top_n):
    """Sales đã lọc → 3 DataFrames nhỏ: KPI một dòng, tháng một dòng/tháng, top một dòng/SP.
    groupBy/agg/orderBy/limit chỉ dựng kế hoạch; action nằm trong collect_report.
    """
```

## SPARK-07 · src/spark_pipeline/spark_analytics_df.py:32

collect kích hoạt tính toán và chỉ lấy các bảng report nhỏ; không lấy toàn bộ sales bằng toPandas. Decimal giữ nguyên để CSV/đối chiếu.

```python
    # [SPARK-07] Action: kích hoạt tính toán và lấy kết quả tổng hợp để hiển thị.
    return {key:[r.asDict() for r in df.collect()] for key,df in frames.items()}
```

## SPARK-08 · src/spark_pipeline/spark_analytics_sql.py:5

View đăng ký từ Sales đã lọc. SQL không chứa chuỗi input; Top N validation rồi limit qua API. Spark SQL và DataFrame cùng engine.

```python
    # [SPARK-08] Spark SQL: view đã lọc, cùng Spark SQL engine với DataFrame API.
    filtered.createOrReplaceTempView('filtered_sales')
    spark=filtered.sparkSession
    kpi=spark.sql('''SELECT COALESCE(SUM(Revenue),CAST(0 AS DECIMAL(38,8))) Revenue,
        COUNT(DISTINCT OrderID) Orders, COUNT(DISTINCT CustomerID) Customers,
        COALESCE(SUM(Quantity),0) Quantity FROM filtered_sales''')
    monthly=spark.sql('SELECT OrderMonth, SUM(Revenue) Revenue FROM filtered_sales GROUP BY OrderMonth ORDER BY OrderMonth')
    top=spark.sql('''SELECT ProductID, ProductName, SUM(Revenue) Revenue, SUM(Quantity) Quantity
        FROM filtered_sales GROUP BY ProductID, ProductName ORDER BY Revenue DESC, ProductID ASC''').limit(top_n)
    return {'kpi':kpi,'monthly':monthly,'top_products':top}
```

## SPARK-09 · src/spark_pipeline/spark_inspection.py:5

explain(mode=formatted/extended) public API, capture stdout. partitions lấy từ RDD của report, UI URL lấy từ SparkContext. Không suy số tasks từ local[4].

```python
    # [SPARK-09] Quan sát kế hoạch, partition và Spark UI qua public API.
    plans={}
    for mode in ('formatted','extended'):
        with contextlib.redirect_stdout(io.StringIO()) as capture: df.explain(mode=mode)
        plans[mode]=capture.getvalue()
    return {'schema':df.schema.jsonValue(),'partitions':df.rdd.getNumPartitions(),**plans}

def runtime_info(spark):
    sc=spark.sparkContext
    return {'spark_version':spark.version,'master':sc.master,'application_id':sc.applicationId,'ui_url':sc.uiWebUrl,'timezone':spark.conf.get('spark.sql.session.timeZone')}
```

## SPARK-10 · src/spark_pipeline/spark_export.py:31

Spark ghi Parquet directory, đọc lại và so schema/exceptAll hai chiều. Đây là action; web chỉ làm khi bấm nút xuất, CLI mặc định xuất.

```python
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
```

## Từ kết quả lên web

app.py gọi load_dataset một lần theo identity=(folder,checksum). Form submit gọi run_analysis → filter_sales → analytics_df hoặc analytics_sql → collect_report → inspect → lưu output. session_state giữ report nhỏ. src/ui/render.py nhận list rows nhỏ để Pandas/Plotly vẽ. Giá trị cho CSV lấy trực tiếp report Decimal, không tính lại bằng Pandas. Nhãn đã áp dụng/run_id/version tránh kết quả cũ bị hiểu là filter mới. Reload unpersist rồi xoá result.

## Đọc Spark UI

Mở link thật trong tab Spark; Jobs tìm run_id/Description, Stages xem tasks/shuffle, SQL xem plan. Chỉ nói BroadcastHashJoin/Exchange khi xuất hiện trong plan thực; AQE có thể gộp partitions. Metadata ghi job IDs thật của job group. Event log là JSON events, không gọi là ảnh UI. Cache Spark clean/sales khác session_state report nhỏ; checkpoint lưu file là lớp thứ ba.

## RDD minh họa

spark_rdd_demo.py đọc fixture tiny bằng Spark, select lượng/ProductID, dùng RDD map/reduceByKey/collect và so với DataFrame groupBy. SP1=3, SP2=3; phần này riêng với pipeline sản phẩm. Tests dùng Spark thật, đáp án business độc lập (tiny cố định và tests/oracle.py) nên đối chiếu hai API không phải bằng chứng duy nhất.
