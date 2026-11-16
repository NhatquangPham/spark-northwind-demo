# Kiến trúc

```mermaid
flowchart LR
  M[Microsoft SQL hoặc generator] --> C[4 CSV raw + manifest]
  C --> S[Spark staging chuỗi + source JSON]
  S --> V[Spark cast / keys / domain / FK cascade]
  V --> R[Rejected có reasons]
  V --> D[Typed clean + checkpoint]
  D --> J[Join N:1 / sales dòng đơn-SP]
  J --> F[Form filters]
  F --> A[DataFrame API hoặc Spark SQL]
  A --> B[collect báo cáo nhỏ]
  B --> W[Streamlit / Plotly / CSV]
  J --> P[Parquet ghi-đọc Spark]
  A --> E[Plans / run metadata / job group]
  A --> U[Spark UI + event logs]
```

Driver Python điều phối JVM Spark. local[4] dùng một máy, không cluster nhiều máy. `src/spark_pipeline/` xử lý nghiệp vụ; `src/ui/` dựng chart/table/download; `src/data_generation/` tạo/download dữ liệu. Các phép tính báo cáo không đi qua Pandas.

Validation theo Customers→Products→Orders→OrderDetails, cô lập conflict trước FK, FK so với parent sạch, cascade trước inner joins. Count trước/sau join kiểm bảo toàn grain, null Revenue overflow bị chặn. Checkpoint thật trên disk trong work giúp kế hoạch validation không nở do tự join; cache clean/sales giúp submit tiếp theo không nạp lại raw. Plan analytics đọc clean đã materialize vì vậy không nhất thiết hiện CSV scan trong plan cuối.

SparkSession qua cache_resource; dataset/small result trong session_state. Identity=(folder, checksum bytes) mỗi rerun. Reload hoặc đổi version unpersist dữ liệu cũ và xoá report/RDD/Parquet status. Mỗi submit collect Spark thật; không cache toàn bộ report bằng cache_data. Local một người demo; temp view SQL chưa hỗ trợ concurrent nhiều người.

Output: data/clean/<version>/<table|sales>, data/rejected/<version>/<table>; output/<version>/<run_id>/report CSV+JSON/metadata/plans/quality; final_demo là snapshot riêng từ CLI nghiệm thu.
