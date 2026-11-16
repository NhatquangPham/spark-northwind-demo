# Hướng dẫn người dùng

1. Chạy web, chờ spinner nạp dữ liệu. Tab Dữ liệu ghi nguồn, checksum, khoảng ngày, số accepted/rejected/duplicate; mở từng bảng để xem schema và preview ≤100 dòng.
2. Sidebar chọn quốc gia khách hàng, ngày đầu/cuối, Top N, engine. Thay lựa chọn chưa phải là chạy; bấm Phân tích. Nhãn “Đã áp dụng” bên report mô tả chính xác lần chạy hiện tại.
3. Tab Phân tích xem bốn KPI, tháng theo năm và Top sản phẩm. Số tiền trên màn hình làm tròn 2 số; CSV giữ chính xác Decimal.
4. Bấm Đối chiếu hai cách để cùng bộ lọc chạy DF và SQL, so KPI/monthly/top. PASS chỉ khi mọi giá trị khớp, không phải hai engine độc lập.
5. Tải từng CSV cùng metadata bộ lọc ở ngoài form. Kết quả không mất và run_id giữ nguyên khi download/đổi tab. Nút Parquet mới ghi/đọc file nặng; CSV report đã nhỏ.
   Các nút download dùng on_click=ignore để không gây rerun hay đổi tab. Nếu Excel mở CSV thành một cột, dùng Data → From Text/CSV, chọn UTF-8, delimiter comma và decimal dấu chấm; không sửa giá trị file báo cáo.
6. Chọn Bộ lỗi cố ý (dirty): xem lỗi parse, giá/lượng/discount, xung đột khóa và cascade. Đây là bộ riêng; web không trộn dirty vào chính. Chọn Fixture tiny để kiểm chứng nhanh 53/33.
7. Nạp lại sẽ unpersist và xoá kết quả cũ; checksum thay đổi cũng làm invalidation. Nếu source lỗi, web báo tiếng Việt. Thay CSV phải giữ schema hoặc dùng prepare vào thư mục mới.
8. Chọn ngày sau khoảng dữ liệu để thấy KPI 0, bảng rỗng. Ngày đầu lớn hơn cuối: báo lỗi và xoá report cũ; không hiện số cũ như kết quả mới.
9. Tab Spark mở URL UI thực tế, xem master/application ID/schema/partitions/plan và code đang dùng. Spark UI Jobs có nhiều jobs cho mỗi run_id; SQL cho kế hoạch, Stages cho tasks. Chạy RDD tiny minh họa riêng, không thay báo cáo sản phẩm.
10. Cấu hình demo tắt source file watcher để giữ runtime Spark/Python nhất quán. Nếu sửa mã nguồn, dừng rồi mở lại server; việc đổi CSV vẫn dùng Nạp lại và checksum, không cần sửa code.
