# Northwind Sales Analytics · Apache Spark

[![Verify demo](https://github.com/NhatquangPham/spark-northwind-demo/actions/workflows/verify.yml/badge.svg)](https://github.com/NhatquangPham/spark-northwind-demo/actions/workflows/verify.yml)

Demo phân tích bán hàng trên dữ liệu mẫu Northwind. PySpark kiểm tra và ghép bốn bảng, tính doanh thu sau chiết khấu rồi tổng hợp theo bộ lọc. Giao diện Streamlit tiếng Việt trình bày KPI, doanh thu theo tháng và nhóm sản phẩm đóng góp cao nhất.

- Lọc theo quốc gia khách hàng, khoảng ngày đặt đơn và Top N.
- Đối chiếu báo cáo từ DataFrame API và Spark SQL trên cùng một bộ lọc.
- Xem chất lượng dữ liệu, kế hoạch thực thi và jobs trong Spark UI.
- Tải báo cáo CSV và metadata. Ghi dữ liệu sạch, dữ liệu bị loại và bảng sales ra Parquet.

## Chạy trên Windows

Cần **Git**, **Python 3.11** và **JDK 17** có `java` và `javac`. Bước cài đặt cần mạng để lấy thư viện. Bốn bộ dữ liệu demo đã có sẵn trong repo.

Mở PowerShell và chạy:

```powershell
git clone https://github.com/NhatquangPham/spark-northwind-demo.git
cd spark-northwind-demo
py -3.11 --version
java -version
javac -version
.\scripts\setup.ps1
.\scripts\run_demo.ps1
```

Mở [http://127.0.0.1:8501](http://127.0.0.1:8501). Lần đầu, đợi Spark đọc, kiểm tra và ghép dữ liệu. Các lần sau chạy `.\scripts\run_demo.ps1` hoặc mở `Run_Demo.cmd`. Dừng server bằng **Ctrl+C**.

`setup.ps1` tạo `.venv`, cài các phiên bản trong `requirements-lock.txt`, biên dịch adapter filesystem Windows từ mã Java và chạy thử Spark/Parquet. Nếu dùng Python 3.11 qua đường dẫn riêng hoặc PowerShell chặn script, xem [xử lý khi cài đặt](docs/SETUP_TROUBLESHOOTING.md).

<details>
<summary>Chạy bằng shell trên Linux hoặc macOS</summary>

Cài Python 3.11 và JDK 17. Đặt `JAVA_HOME` trỏ tới JDK 17 và đưa thư mục `bin` của JDK vào `PATH`. Tại thư mục vừa clone, chạy:

```sh
sh scripts/setup.sh
sh scripts/run_demo.sh
```

Mở [http://127.0.0.1:8501](http://127.0.0.1:8501). Quy trình cài đặt và kiểm thử được xác minh trên Windows.

</details>

## Thử một lượt demo

1. Chọn **Bộ chính**. Mở **Dữ liệu và chất lượng**, xem 830 đơn và 2.155 dòng chi tiết hợp lệ.
2. Ở thanh bên, chọn **France**, **1997/01/01 → 1997/12/31**, **Top 5** và **Spark SQL**. Bấm **Đối chiếu hai cách**.
3. Mở **Phân tích bán hàng**. Kỳ vọng **45.263,3825** doanh thu sau chiết khấu, **39** đơn, **9** khách và **1.807** đơn vị hàng. Màn hình làm tròn doanh thu còn hai chữ số. Thông báo **PASS** xác nhận KPI, doanh thu theo tháng và Top sản phẩm khớp giữa hai API.
4. Mở **Spark hoạt động như thế nào?** → **Kế hoạch formatted của lần chạy** hoặc **Mở Spark UI thực tế**. Trong mục Jobs, đối chiếu Job Group với run ID hiển thị ở báo cáo.
5. Quay lại **Phân tích bán hàng** và tải **kpi.csv** cùng **metadata bộ lọc**.

Có thể chọn **Bộ lỗi cố ý (dirty)** để xem lý do loại dòng, **Fixture tiny** để kiểm tra doanh thu bằng tay hoặc **Bộ mô phỏng offline (5.000 đơn)** để đổi nguồn. [Hướng dẫn thao tác](docs/USER_GUIDE.md) · [Định nghĩa chỉ số](docs/METRIC_DEFINITIONS.md)

## Kiểm tra sau khi cài

```powershell
.\.venv\Scripts\python.exe -X utf8 -m pytest --basetemp work/pytest
```

Chạy cùng tình huống France 1997 bằng CLI:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/run_pipeline.py --country France --start 1997-01-01 --end 1997-12-31 --top-n 5 --engine 'Spark SQL' --compare
```

CLI lưu CSV, JSON, metadata, plan và thông tin kiểm chứng ghi/đọc Parquet. Dùng `--no-parquet` để chỉ chạy báo cáo. Workflow GitHub Actions chạy smoke test và pytest trên Windows.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `app.py`, `src/ui/` | Giao diện Streamlit, biểu đồ, bảng và tải báo cáo |
| `src/spark_pipeline/` | Đọc CSV, kiểm dữ liệu, join, tổng hợp và xuất Parquet |
| `src/data_generation/`, `scripts/prepare_data.py` | Chuẩn bị dữ liệu tùy chọn |
| `data/raw/`, `data/fixtures/`, `data/synthetic_offline/` | Dữ liệu mẫu, dữ liệu kiểm thử và bộ mô phỏng |
| `data/manifests/` | Nguồn và checksum của từng bộ CSV |
| `scripts/` | Cài đặt, chạy ứng dụng, chạy CLI và smoke test |
| `tests/` | Kiểm thử PySpark, Streamlit và phép tính Decimal độc lập |

Các lần chạy tạo báo cáo trong `output/`, lưu Parquet vào `data/clean/` và `data/rejected/`, lưu nhật ký Spark trong `evidence/events/`.

Demo chạy theo lô trên một máy với Spark `local[4]`. [Kiến trúc](docs/ARCHITECTURE.md) · [Đọc mã Spark](docs/SPARK_WALKTHROUGH.md)

## Nguồn dữ liệu

Dữ liệu Northwind lấy từ bộ mẫu SQL Server của Microsoft. Repo lưu bốn bảng CSV đã chuyển đổi cùng thông tin nguồn trong [manifest](data/manifests/main.json) và [thông báo bản quyền MIT của dữ liệu nguồn](docs/NORTHWIND_SOURCE_LICENSE.txt). Đơn vị tiền tệ của dữ liệu mẫu chưa được xác định.
