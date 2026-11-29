# Kịch bản thuyết trình và demo

Thời lượng: khoảng 12 phút trình bày và demo, cộng 3 đến 5 phút hỏi đáp. Phần cuối có bản rút gọn 6 phút nếu giáo viên giới hạn thời gian.

Cách đọc kịch bản: mỗi phần có **Thao tác** (việc cần làm trên màn hình) và **Lời nói** (gợi ý câu nói, xưng "em"). Lời nói chỉ là gợi ý, hãy nói lại theo cách của bạn. Mọi con số trong kịch bản đã được chạy lại và đối chiếu trên bộ dữ liệu chính.

## 0. Chuẩn bị trước giờ trình bày

1. Cài sẵn và chạy thử trước ít nhất 10 phút, vì lần nạp đầu tiên mất 20 đến 30 giây để Spark khởi động.
2. Mở PowerShell tại thư mục repo và chạy `.\scripts\run_demo.ps1`. Mở http://127.0.0.1:8501 và chờ trang hiện tab Dữ liệu.
3. Đóng các ứng dụng nặng khác (trình duyệt nhiều tab, máy ảo). Cắm sạc, tắt chế độ tiết kiệm pin.
4. Mở sẵn trong trình soạn thảo các file sẽ cho xem mã: `src/spark_pipeline/spark_validation.py`, `spark_sales.py`, `spark_analytics_sql.py`. Phóng chữ đủ lớn để cả lớp đọc được.
5. Chạy trước một lần kịch bản France 1997 (phần 3) để biết kết quả hiện ra đúng, rồi bấm **Nạp lại dữ liệu** để về trạng thái sạch.
6. Chuẩn bị phương án dự phòng: chạy `.\.venv\Scripts\python.exe -X utf8 scripts/run_pipeline.py --final-demo --compare` để có thư mục `output/final_demo` (báo cáo CSV, plan, so sánh), và chụp sẵn ảnh màn hình các bước chính.
7. Nếu mở bằng Chrome trên màn hình rộng, giao diện hiển thị đầy đủ nhất. Phông chữ tải từ Google Fonts, nếu mất mạng sẽ tự dùng phông hệ thống, không ảnh hưởng chức năng.

## 1. Mở đầu: vấn đề và mục tiêu (1 phút)

**Thao tác:** Đang ở tab **Dữ liệu và chất lượng**, chưa bấm gì. Để giáo viên thấy tiêu đề "Phân tích bán hàng bằng Apache Spark".

**Lời nói:**

> Thưa thầy/cô, đề tài của em là một demo phân tích bán hàng trên bộ dữ liệu mẫu Northwind của Microsoft. Bài toán em muốn giải quyết là: từ bốn bảng quan hệ Customers, Products, Orders và OrderDetails, làm sao kiểm tra chất lượng dữ liệu, ghép các bảng lại, rồi tính doanh thu sau chiết khấu theo từng bộ lọc, và chứng minh kết quả đúng.
>
> Em dùng Apache Spark (PySpark) để xử lý và Streamlit để trình bày. Điểm em muốn nhấn mạnh là toàn bộ phần xử lý nghiệp vụ nằm trong Spark, giao diện chỉ nhận về những bảng kết quả nhỏ để vẽ.

## 2. Kiến trúc và luồng dữ liệu (1,5 phút)

**Thao tác:** Chuyển sang tab **Spark hoạt động như thế nào?** và chỉ vào dòng luồng xử lý: `CSV staging → cast/validate → join N:1 → Revenue → filter → groupBy/SQL → collect → biểu đồ`. Không cần mở sơ đồ khác.

**Lời nói:**

> Luồng xử lý gồm sáu bước. Một, Spark đọc bốn file CSV dưới dạng chuỗi, chưa ép kiểu, để nếu có lỗi thì còn biết giá trị gốc. Hai, em ép kiểu và kiểm tra: khóa chính, khóa ngoại, miền giá trị của giá, số lượng và chiết khấu. Dòng lỗi không bị xóa mà được tách sang bảng rejected kèm lý do. Ba, ghép bốn bảng theo quan hệ nhiều-một để ra bảng sales, mỗi dòng là một sản phẩm trong một đơn hàng. Bốn, tính doanh thu và lọc theo quốc gia, khoảng ngày. Năm, tổng hợp bằng DataFrame API hoặc Spark SQL. Sáu, chỉ lấy về driver ba bảng tổng hợp nhỏ để vẽ biểu đồ.
>
> Spark chạy chế độ `local[4]`, tức là bốn luồng trên một máy, không phải cluster nhiều máy. Em nói rõ điều này để không nói quá về quy mô.

**Gắn với môn học:** nếu giáo viên quan tâm tới CSDL, nhấn thêm rằng bước kiểm tra khóa ngoại dùng phép `left_anti` join, và phép ghép N:1 được kiểm tra bảo toàn số dòng (không bị nhân dòng).

## 3. Demo 1: chất lượng dữ liệu (2,5 phút)

**Thao tác:**

1. Về tab **Dữ liệu và chất lượng**, bộ **Bộ chính**. Chỉ vào bảng "Đối soát chất lượng bằng Spark" và dòng ghi nguồn, checksum, khoảng ngày 1996-07-04 đến 1998-05-06.
2. Ở sidebar, đổi **Bộ dữ liệu** sang **Bộ lỗi cố ý (dirty)** và chờ nạp xong.
3. Chỉ vào bảng chất lượng và khối JSON `error_flags`.
4. Quay lại **Bộ chính** để chuẩn bị phần sau.

**Lời nói (bộ chính):**

> Đây là bộ chính, lấy từ Northwind. Sau kiểm tra còn 830 đơn hàng và 2.155 dòng chi tiết hợp lệ. Mỗi bộ dữ liệu có checksum, nên nếu ai sửa file CSV thì hệ thống nhận ra phiên bản đã đổi và nạp lại.

**Lời nói (bộ dirty):**

> Bộ này em cố ý tạo lỗi để chứng minh bước kiểm tra hoạt động. Ví dụ bảng Customers có 6 dòng thô: 1 dòng trùng hệt bị bỏ, 3 dòng bị loại vì khóa xung đột hoặc thiếu khóa, còn 2 dòng hợp lệ. Bảng OrderDetails có 13 dòng thô, chỉ 4 dòng được giữ, các dòng còn lại bị loại với lý do cụ thể như giá âm, số lượng không hợp lệ, chiết khấu ngoài khoảng 0 đến 1, hoặc khóa ngoại mồ côi.
>
> Có một công thức đối soát em kiểm tra bằng `assert`: số dòng thô bằng số dòng chấp nhận cộng số dòng bị loại cộng số dòng trùng bị bỏ. Ở bộ dirty, doanh thu còn lại là 55 và chỉ có 4 dòng sales, đúng với đáp án em tính tay.

## 4. Demo 2: phân tích bán hàng France 1997 (3 phút)

**Thao tác:**

1. Chọn **Bộ chính**. Ở sidebar nhập: **Quốc gia khách hàng** = France, **Ngày bắt đầu** = 1997/01/01, **Ngày kết thúc** = 1997/12/31, **Top N sản phẩm** = 5, **Cách phân tích** = Spark SQL.
2. Bấm **Đối chiếu hai cách** (nút phụ, dưới nút "Phân tích").
3. Sang tab **Phân tích bán hàng** và chờ kết quả.
4. Chỉ lần lượt vào: bốn thẻ KPI, biểu đồ doanh thu theo tháng, biểu đồ Top 5, thông báo PASS.
5. Bấm **Tải kpi.csv** hoặc **Tải metadata bộ lọc** để cho thấy bộ lọc được ghi lại.

**Kết quả kỳ vọng (đã kiểm tra):**

| Chỉ số | Giá trị |
|---|---|
| Doanh thu sau chiết khấu | 45.263,38 (CSV giữ 45.263,3825) |
| Số đơn hàng | 39 |
| Số khách hàng | 9 |
| Số lượng bán | 1.807 |
| Top 1 | Carnarvon Tigers, doanh thu 7.456,25, số lượng 128 |
| Top 2 đến 5 | Tarte au sucre 6.799,00; Uncle Bob's Organic Dried Pears 2.989,80; Thüringer Rostbratwurst 2.352,01; Ikura 2.176,20 |
| Doanh thu theo tháng | 12 tháng, từ 01/1997 (4.105,60) đến 12/1997 (7.365,36) |
| Đối chiếu hai cách | PASS |

**Lời nói:**

> Em chọn khách hàng ở Pháp trong năm 1997. Lưu ý thay đổi bộ lọc chưa chạy gì cả, phải bấm nút thì Spark mới thực thi. Em bấm "Đối chiếu hai cách" để cùng một bộ lọc chạy bằng cả DataFrame API và Spark SQL.
>
> Kết quả là doanh thu 45.263 đơn vị tiền, 39 đơn, 9 khách và 1.807 sản phẩm. Doanh thu của mỗi dòng là đơn giá nhân số lượng nhân một trừ chiết khấu, tính bằng kiểu Decimal chứ không dùng số thực, nên không bị sai số làm tròn. Màn hình làm tròn hai chữ số, còn file CSV giữ nguyên độ chính xác.
>
> Thông báo PASS nghĩa là KPI, doanh thu theo tháng và Top sản phẩm khớp tuyệt đối giữa hai cách viết. Em cũng nói thật là hai cách này cùng chạy trên một engine Spark SQL, nên PASS chưa phải bằng chứng duy nhất. Vì vậy em còn một bộ kiểm thử với đáp án tính độc lập bằng Python thuần, em sẽ nói ở phần sau.

**Mở mã (tùy chọn, 30 giây):** mở `spark_analytics_sql.py` cho giáo viên thấy câu `SELECT ... FROM filtered_sales GROUP BY ... ORDER BY Revenue DESC` là SQL thuần, rồi so với `spark_analytics_df.py` là cùng phép tính viết bằng API.

## 5. Demo 3: Spark thực sự chạy như thế nào (2 phút)

**Thao tác:**

1. Vào tab **Spark hoạt động như thế nào?**. Chỉ vào khối thông tin phiên Spark: phiên bản, master `local[4]`, application ID, UTC.
2. Mở mục **Kế hoạch formatted của lần chạy** và chỉ vào kế hoạch thực thi.
3. Bấm **Mở Spark UI thực tế**. Ở tab **Jobs**, tìm job có Description chứa `Spark SQL: báo cáo bán hàng` và đối chiếu với `run_id` hiển thị ở báo cáo.
4. Quay lại, bấm **Chạy ví dụ RDD tiny** và chỉ vào kết quả `[(1, 3), (2, 3)]`.

**Lời nói:**

> Em muốn cho thấy đây là Spark thật chứ không phải mô phỏng. Tab này hiện phiên bản Spark, master và application ID. Mỗi lần chạy có một run_id, và trong Spark UI em tìm được các job thuộc về đúng lần chạy đó.
>
> Điểm quan trọng về cách Spark hoạt động là đánh giá lười. Các phép lọc, ghép, nhóm chỉ dựng kế hoạch. Chỉ khi có action như `count`, `collect` hoặc ghi file thì Spark mới chia thành job, stage và task. Một lần bấm nút có thể tạo ra nhiều job, vì ngoài báo cáo còn có đối chiếu và quan sát kế hoạch.
>
> Ngoài ra em có một ví dụ RDD nhỏ dùng `map` và `reduceByKey` để cộng số lượng theo sản phẩm, rồi so với kết quả của DataFrame. Phần này chỉ để minh họa khái niệm, không thay thế pipeline chính.

**Lưu ý khi nói:** chỉ nhận xét về `BroadcastHashJoin` hoặc `Exchange` nếu thật sự thấy chúng trong kế hoạch đang hiển thị. Số task không bằng số luồng `local[4]`. Trong plan cuối có thể không thấy bước đọc CSV vì dữ liệu sạch đã được lưu đệm.

## 6. Lưu Parquet và tải báo cáo (1 phút, có thể bỏ nếu thiếu thời gian)

**Thao tác:** Quay lại tab **Phân tích bán hàng**, bấm **Lưu Parquet và đọc lại kiểm chứng** và chờ thông báo "Parquet round-trip: PASS, ... dòng".

**Lời nói:**

> Em còn có chức năng ghi dữ liệu sạch, dữ liệu bị loại và bảng sales ra Parquet bằng Spark, sau đó đọc lại và so sánh hai chiều cả schema lẫn dữ liệu. PASS nghĩa là dữ liệu ghi ra và đọc lại hoàn toàn giống nhau.

## 7. Độ tin cậy và kiểm thử (1 phút)

**Lời nói:**

> Để chắc chắn kết quả đúng, em có 26 bài kiểm thử tự động chạy Spark thật và đều đạt. Có fixture nhỏ để tính tay, ví dụ tổng doanh thu là 53, riêng France là 33. Có bộ dữ liệu lỗi để kiểm tra từng mã lý do loại dòng. Quan trọng nhất là một "oracle" viết bằng Python thuần với Decimal, không dùng Spark, để đối chiếu kết quả của bộ chính, trong đó có đúng kịch bản France 1997 vừa demo. Dự án cũng có GitHub Actions chạy cài đặt và kiểm thử trên Windows.

## 8. Kết luận và hạn chế (1 phút)

**Lời nói:**

> Tóm lại, sản phẩm làm được bốn việc: kiểm tra chất lượng dữ liệu có lý do rõ ràng, ghép và tính doanh thu chính xác bằng Decimal, cho phép phân tích theo bộ lọc bằng hai cách DataFrame và SQL, và cho phép quan sát Spark chạy thật.
>
> Về hạn chế, em xin nêu thẳng: một, Spark chỉ chạy `local[4]` trên một máy, không phải cluster. Hai, giao diện chỉ phục vụ một người dùng tại một thời điểm vì dùng temp view dùng chung. Ba, đơn vị tiền của dữ liệu mẫu Northwind chưa được xác định. Bốn, thời gian chạy em đo chỉ là quan sát cục bộ, không dùng để kết luận Spark nhanh hơn công cụ khác. Với dữ liệu 830 đơn thì Spark không cần thiết về hiệu năng, em chọn nó để minh họa cách xử lý và kiểm chứng dữ liệu theo cách có thể mở rộng.
>
> Em xin cảm ơn thầy/cô đã lắng nghe và sẵn sàng trả lời câu hỏi ạ.

## 9. Câu hỏi dự kiến và gợi ý trả lời

1. **Dữ liệu nhỏ như vậy sao phải dùng Spark?** Mục tiêu của đề tài là học cách tổ chức xử lý dữ liệu theo mô hình Spark: đọc, kiểm tra, ghép, tổng hợp, kiểm chứng. Về nguyên tắc, mã Spark này có thể đổi master (biến môi trường `SPARK_MASTER`) để chạy ở quy mô lớn hơn, nhưng em chưa thử trên cluster nên không khẳng định điều đó. Em cũng không khẳng định Spark nhanh hơn ở quy mô này. Bộ mô phỏng offline 5.000 đơn có thể dùng để thử quy mô lớn hơn một chút.
2. **Vì sao dùng Decimal chứ không dùng float?** Float có sai số nhị phân, cộng nhiều dòng sẽ lệch ở chữ số cuối. Decimal(38,8) cho kết quả chính xác và so sánh bằng được giữa hai engine.
3. **Doanh thu tính như thế nào? Có tính phí vận chuyển không?** Doanh thu = UnitPrice × Quantity × (1 − Discount) lấy từ bảng OrderDetails. Không cộng phí vận chuyển hay thuế, và không dùng CatalogPrice của bảng Products.
4. **Khác nhau giữa DataFrame API và Spark SQL?** Cả hai đi qua cùng bộ tối ưu Catalyst nên cùng kết quả và cùng kế hoạch thực thi. Khác biệt chỉ là cách viết: API là chuỗi hàm, SQL là câu truy vấn trên temp view.
5. **Lazy evaluation là gì? Ở đâu trong code?** Transformation như `filter`, `join`, `groupBy` chỉ dựng kế hoạch. Action như `count`, `collect`, `write` mới kích hoạt job. Trong code, `filter_sales` và `analytics_df` là transformation, `collect_report` là action.
6. **Dòng lỗi được xử lý thế nào, có bị xóa không?** Không xóa. Dòng lỗi vào bảng rejected kèm `_source` (giá trị gốc dạng JSON), `_reasons` và `_description`. Nhóm có khóa xung đột bị loại toàn bộ để không đoán bừa dòng nào đúng.
7. **Khóa ngoại kiểm tra bằng gì?** Dùng `left_anti` join giữa bảng con và bảng cha đã sạch. Đơn hàng trỏ tới khách bị loại cũng bị loại theo, rồi đến các dòng chi tiết của đơn đó (cascade).
8. **Vì sao cần `checkpoint` và `cache`?** Pipeline kiểm tra tự ghép nhiều lần, nếu không cắt lineage thì kế hoạch phình to. `checkpoint` ghi ra đĩa để cắt lineage, `cache` giữ dữ liệu sạch trong bộ nhớ để các lần bấm sau không đọc lại CSV.
9. **Job, stage, task khác nhau thế nào?** Mỗi action tạo một job. Job chia thành stage tại ranh giới shuffle (như `groupBy`, `join`). Mỗi stage chia thành task theo partition. Chạy `local[4]` nghĩa là tối đa bốn task chạy song song.
10. **Nếu file CSV bị sửa thì sao?** Hệ thống tính checksum SHA-256 các file. Phiên bản đổi thì giao diện cảnh báo, giải phóng dữ liệu cũ và nạp lại. Báo cáo luôn ghi phiên bản dữ liệu đã dùng.
11. **Vì sao ghi Parquet mà không chỉ CSV?** Parquet là định dạng cột có schema, giữ nguyên kiểu Decimal và ngày, nén tốt và Spark đọc nhanh. CSV chỉ dùng để xuất báo cáo nhỏ cho người dùng mở bằng Excel.
12. **Dữ liệu lấy từ đâu?** Từ bộ mẫu Northwind của Microsoft (có giấy phép MIT), đã chuyển thành bốn bảng CSV. Có manifest ghi nguồn và checksum. Bộ mô phỏng 5.000 đơn do generator của dự án tạo với seed cố định.

## 10. Xử lý sự cố khi đang demo

| Sự cố | Cách xử lý |
|---|---|
| Trang trắng hoặc quay mãi sau khi mở | Đợi thêm 30 giây vì Spark khởi động lần đầu. Nếu vẫn không lên, bấm F5, hoặc chạy lại `run_demo.ps1`. |
| Báo "Không thể nạp bộ dữ liệu" | Bấm **Nạp lại dữ liệu**. Kiểm tra bốn CSV trong `data/raw` chưa bị sửa. |
| Bấm nút không có kết quả | Chờ spinner "Spark đang thực thi báo cáo" kết thúc rồi mới chuyển tab. |
| Không mở được Spark UI | Dùng nút **Mở Spark UI thực tế** thay vì gõ địa chỉ, vì cổng có thể là 4040 hoặc 4041. Nếu vẫn lỗi, mở `Kế hoạch formatted của lần chạy` để thay thế. |
| Server hỏng hẳn | Chạy lệnh CLI: `.\.venv\Scripts\python.exe -X utf8 scripts/run_pipeline.py --country France --start 1997-01-01 --end 1997-12-31 --top-n 5 --engine 'Spark SQL' --compare` và trình bày từ kết quả JSON và thư mục `output`. |
| Mất điện, máy treo | Dùng ảnh chụp màn hình và thư mục `output/final_demo` đã chuẩn bị. |

## 11. Bản rút gọn 6 phút

Bỏ phần 6 (Parquet) và phần 5 (Spark UI), giữ lại:

1. Mở đầu (30 giây).
2. Luồng dữ liệu (45 giây).
3. Chất lượng dữ liệu: chỉ cho xem bộ dirty (1 phút).
4. France 1997 với **Đối chiếu hai cách** (2 phút).
5. Spark hoạt động như thế nào: chỉ nói về lazy evaluation và `run_id`, không mở Spark UI (45 giây).
6. Kiểm thử và hạn chế (1 phút).
