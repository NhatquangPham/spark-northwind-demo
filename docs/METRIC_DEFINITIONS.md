# Định nghĩa chỉ số

- Grain sales: một ProductID trong một OrderID; không phải một dòng/đơn.
- Revenue=OrderDetails.UnitPrice × Quantity × (1−Discount). Doanh thu hàng bán sau chiết khấu, không cộng freight/thuế; không lấy Products.CatalogPrice.
- Doanh thu KPI=sum Revenue, số đơn=countDistinct OrderID, số khách=countDistinct CustomerID, lượng=sum Quantity.
- Tháng: ngày đầu tháng gồm cả năm; tháng 1 hai năm khác nhau là hai nhóm. Chỉ hiện tháng có giao dịch, không chèn tháng 0.
- Top SP: groupBy ProductID+ProductName, sum Revenue/Quantity, order Revenue DESC rồi ProductID ASC, limit N (1–50). Không lấy đồng hạng vượt quá N.
- Quốc gia: Customers.Country. Ngày đầu/cuối đều được bao gồm. Range đảo/ngày sai/Top N sai được chặn; range không có dòng cho KPI 0 và bảng rỗng đúng cột.
- Decimal giữ 8 số thập phân ở Revenue; UI chỉ làm tròn 2 số, Plotly chuyển float trên bảng tổng hợp nhỏ. CSV UTF-8 BOM/comma/dấu chấm thập phân giữ giá trị Decimal gốc để đối chiếu chính xác.
- Fixture tiny: KPI 53/2/2/6; France 33/1/1/5; tháng 01/2023=33 và 02/2023=20; SP1=38 (3), SP2=15 (3). CatalogPrice 999/888 nên fixture kiểm đúng giá bán.

Thời gian metadata đo bằng perf_counter: filter plan, aggregate collect, đối chiếu tùy chọn và inspect. Không gồm startup/validation/export CSV/Parquet. Đây là quan sát local, không chứng minh Spark nhanh hơn engine khác.
