# Từ điển dữ liệu

CSV UTF-8, delimiter dấu phẩy, header, ngày ISO yyyy-MM-dd. Discount là tỷ lệ 0–1, không suy diễn phần trăm. Giá và discount nguồn giữ chuỗi trước cast; các giá trị numeric quá 4 số thập phân bị reject để không tự làm tròn nguồn.

| Bảng | Grain/khóa | Cột typed và ý nghĩa |
|---|---|---|
| Customers | một khách, CustomerID string | CustomerID; CompanyName string; Country string: quốc gia khách, không phải ShipCountry |
| Products | một SP, ProductID integer | ProductID; ProductName string; CatalogPrice string tùy chọn lấy từ giá danh mục, không dùng Revenue |
| Orders | một đơn, OrderID integer | CustomerID string FK Customers; OrderDate DateType |
| OrderDetails | một dòng đơn/SP, (OrderID,ProductID) | UnitPrice decimal(18,4) giá bán; Quantity integer >0; Discount decimal(8,4) trong [0,1] |
| sales | một dòng đơn/SP | Cột khóa, ngày/khách/quốc gia/SP, giá/lượng/discount, Revenue decimal(38,8), OrderMonth ngày đầu tháng |

Khóa bắt buộc; ngày/giá/lượng/discount không được đoán bù. Chuỗi trim, blank→null có chủ đích. CompanyName/Country/ProductName thiếu thì “Không xác định”, không xoá dòng chỉ vì thiếu mô tả. CatalogPrice chỉ bảo tồn cột phụ để minh họa khác giá bán.

Header hỗ trợ dạng canonical và biến thể khác chữ hoa/thường hoặc khoảng trắng/underscore (`Order ID`, `order_id`→OrderID). Thiếu hoặc hai header cùng map một tên sẽ chặn bộ. Encoding/delimiter khác cần gọi read_staging cấu hình tương ứng; bản auto/synthetic đều chuẩn UTF-8/comma.

Reject Parquet có `_source` JSON của giá trị staging, `_table`, `_reasons` array mã lỗi, `_description`. Dòng nguồn CSV sai số cột có CSV_MALFORMED. Parse integer/decimal/date lỗi có PARSE_<column>; thiếu có MISSING_<column>; quy tắc miền có NEGATIVE_PRICE/INVALID_QUANTITY/INVALID_DISCOUNT. Khóa xung đột reject cả nhóm. FK left_anti dùng parent đã sạch, do đó cascade loại đơn rồi chi tiết.

Exact duplicates chỉ giữ một bản và thống kê duplicates_removed. raw=accepted+rejected+duplicates_removed. Error flags có thể chồng lặp và chỉ để chẩn đoán, không cộng để tính số rejected. Raw không bị sửa trong clean. Checkpoint lưu work/checkpoints để cắt lineage validation; clean/rejected/sales xuất Spark Parquet khi CLI chạy hoặc người dùng yêu cầu.
