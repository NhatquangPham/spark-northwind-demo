# Cài đặt và xử lý lỗi

## Python 3.11 và JDK 17

Chạy `py -3.11 --version`, `java -version` và `javac -version` trong PowerShell. Nếu máy dùng nhiều phiên bản Python, truyền đường dẫn đến Python 3.11:

```powershell
.\scripts\setup.ps1 -PythonCommand 'C:\duong-dan\Python311\python.exe'
```

Nếu cần chọn JDK 17 cho terminal hiện tại, đặt `JAVA_HOME` tới thư mục gốc của JDK:

```powershell
$env:JAVA_HOME = 'C:\duong-dan\jdk-17'
$env:PATH = (Join-Path $env:JAVA_HOME 'bin') + ';' + $env:PATH
```

## Lỗi cú pháp hoặc chữ vỡ khi chạy tệp .ps1

Windows PowerShell 5.1 đọc tệp `.ps1` không có BOM theo bảng mã ANSI, nên thông báo tiếng Việt có thể vỡ chữ hoặc gây lỗi cú pháp. Các tệp `scripts/*.ps1` trong repo được lưu UTF-8 có BOM để tránh lỗi này. Nếu sửa tệp `.ps1`, hãy giữ định dạng UTF-8 with BOM.

## PowerShell chặn tệp .ps1

Tại thư mục chứa `app.py`, có thể thực hiện các bước cài đặt và khởi động trực tiếp:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -X utf8 scripts/build_localfs.py
.\.venv\Scripts\python.exe -X utf8 scripts/check_env.py
.\.venv\Scripts\python.exe -X utf8 scripts/smoke_test.py
.\.venv\Scripts\python.exe -X utf8 -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

## Web hoặc Spark UI chưa mở được

- Nếu cổng 8501 bận, đổi thành `--server.port 8502` ở lệnh chạy trực tiếp và mở cổng tương ứng.
- Mở Spark UI từ tab **Spark hoạt động như thế nào?** sau khi nạp dữ liệu. Địa chỉ gắn với phiên Spark đang chạy.
- Nếu ứng dụng báo lỗi nạp dữ liệu, kiểm tra bốn CSV trong `data/raw/` và đối chiếu với `data/manifests/main.json`. Giữ nguyên bytes của các tệp CSV để checksum khớp.
- Nếu Spark lỗi I/O trên Windows, chạy lại bước build adapter và smoke test, sau đó khởi động lại Streamlit.
- Dùng `scripts/check_env.py` để xem phiên bản môi trường và `scripts/smoke_test.py` để kiểm tra đọc/ghi Parquet.
