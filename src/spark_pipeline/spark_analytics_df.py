from datetime import date
from pyspark.sql import functions as F

def filter_sales(sales,country=None,start=None,end=None,top_n=10):
    """Sales dòng bán hàng → sales đã lọc, chưa action. Ngày gồm cả hai đầu."""
    if isinstance(top_n,bool) or not isinstance(top_n,int) or not 1<=top_n<=50:
        raise ValueError('Top N phải là số nguyên từ 1 đến 50.')
    try:
        start=date.fromisoformat(str(start)) if start else None
        end=date.fromisoformat(str(end)) if end else None
    except ValueError as exc: raise ValueError('Ngày không hợp lệ, cần yyyy-MM-dd.') from exc
    if start and end and start>end: raise ValueError('Ngày bắt đầu phải trước hoặc bằng ngày kết thúc.')
    # [SPARK-06] Transformation: lọc các dòng bán hàng theo quốc gia khách hàng và ngày.
    if country: sales=sales.filter(F.col('Country')==F.lit(country))
    if start: sales=sales.filter(F.col('OrderDate')>=F.lit(start))
    if end: sales=sales.filter(F.col('OrderDate')<=F.lit(end))
    return sales

def analytics_df(filtered,top_n):
    """Sales đã lọc → 3 DataFrames nhỏ: KPI một dòng, tháng một dòng/tháng, top một dòng/SP.
    groupBy/agg/orderBy/limit chỉ dựng kế hoạch; action nằm trong collect_report.
    """
    zero=F.lit(0).cast('decimal(38,8)')
    kpi=filtered.agg(F.coalesce(F.sum('Revenue'),zero).alias('Revenue'),F.countDistinct('OrderID').alias('Orders'),F.countDistinct('CustomerID').alias('Customers'),F.coalesce(F.sum('Quantity'),F.lit(0)).alias('Quantity'))
    monthly=filtered.groupBy('OrderMonth').agg(F.sum('Revenue').alias('Revenue')).orderBy('OrderMonth')
    top=(filtered.groupBy('ProductID','ProductName').agg(F.sum('Revenue').alias('Revenue'),F.sum('Quantity').alias('Quantity'))
        .orderBy(F.desc('Revenue'),F.asc('ProductID')).limit(top_n))
    return {'kpi':kpi,'monthly':monthly,'top_products':top}

def collect_report(frames):
    """Action collect chỉ trên báo cáo tổng hợp nhỏ (Top≤50), giữ Decimal để đối chiếu/xuất."""
    # [SPARK-07] Action: kích hoạt tính toán và lấy kết quả tổng hợp để hiển thị.
    return {key:[r.asDict() for r in df.collect()] for key,df in frames.items()}
