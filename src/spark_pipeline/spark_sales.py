from pyspark.sql import functions as F

def build_sales(clean):
    """Bốn bảng typed sạch → mỗi dòng một (OrderID, ProductID). Join N:1.
    count trước/sau join là action đối soát; Revenue là transformation Decimal.
    """
    details=clean['OrderDetails'].alias('d'); orders=clean['Orders'].alias('o')
    customers=clean['Customers'].alias('c'); products=clean['Products'].alias('p')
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
        .withColumn('OrderMonth',F.trunc('OrderDate','month')).cache())
    if sales.count()!=clean['OrderDetails'].count():
        sales.unpersist(); raise ValueError('Join không bảo toàn grain (fan-out hoặc mất dòng).')
    if sales.filter(F.col('Revenue').isNull()).limit(1).count():
        sales.unpersist(); raise ValueError('Doanh thu overflow Decimal; không tiếp tục báo cáo.')
    return sales
