# Bản đồ code Spark

| Nhãn | File / hàm | Lý thuyết | Tính năng web | Bằng chứng |
|---|---|---|---|---|
| SPARK-01 | spark_session.py / create_spark | SparkSession, driver, local master | cache_resource runtime | evidence/runtime_smoke.json; environment.json |
| SPARK-02 | spark_reader.py / read_staging | DataFrame staging schema string | nạp CSV / preview | tests header/schema; quality.json |
| SPARK-03 | spark_validation.py / validate_tables | transformation trim/cast/flags, conflict groupBy, left_anti FK | chất lượng/dirty | pytest quality_reconcile_and_flags; data/rejected |
| SPARK-04 | spark_sales.py / build_sales | N:1 joins, grain, count action đối soát | sales nền cho report | fixture distinct/grain, oracle chính |
| SPARK-05 | spark_sales.py / build_sales | Decimal built-ins, giá bán sau discount | Revenue | tiny 53/33; decimal_smallest test |
| SPARK-06 | spark_analytics_df.py / filter_sales, analytics_df | lazy filter/groupBy/agg/orderBy/limit | form filters/KPI/tháng/top | tests inclusive/empty/ties |
| SPARK-07 | spark_analytics_df.py / collect_report | collect action trên kết quả nhỏ | spinner, bảng và chart | output metadata.job_ids, event logs |
| SPARK-08 | spark_analytics_sql.py / analytics_sql | temporary view, Spark SQL engine chung | engine và đối chiếu | output/final_demo/comparison.json |
| SPARK-09 | spark_inspection.py / inspect_frame, runtime_info | explain public, partition thật, Spark UI | tab học thuật | formatted_plan.txt/inspection.json/screenshots UI thật |
| SPARK-10 | spark_export.py / export_parquet | write action + read Parquet + exceptAll | nút xuất / CLI | parquet_roundtrip.json và tests |

Đường dẫn các file trên đều trong src/spark_pipeline/. Action ngoài collect còn có count, checkpoint(eager=True), RDD collect và ghi Parquet. Transformation không đồng nghĩa job. Runtime/startup/validation có thể tạo nhiều jobs trước lần bấm đầu tiên. JobGroup đặt/clear công khai trong spark_service.py theo load-version và run_id.
