def analytics_sql(filtered,top_n):
    """Sales đã lọc → KPI/tháng/top bằng Spark SQL. Chưa action; không nối input vào SQL."""
    if isinstance(top_n,bool) or not isinstance(top_n,int) or not 1<=top_n<=50:
        raise ValueError('Top N phải từ 1 đến 50.')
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
