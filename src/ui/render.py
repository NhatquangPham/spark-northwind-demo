"""Các bảng đưa lên web đã tổng hợp hoặc preview tối đa 100 dòng."""
import pandas as pd
import plotly.express as px
import streamlit as st
from src.spark_pipeline.spark_export import REPORT_COLUMNS,csv_bytes

def small_frame(rows,columns):
    frame=pd.DataFrame(rows,columns=columns)
    if 'Revenue' in frame: frame['Revenue']=frame['Revenue'].map(float)
    return frame

def render_report(result,currency):
    report=result['report']; meta=result['metadata']; kpi=report['kpi'][0]
    st.caption(f"Đã áp dụng: {meta['filters']} · {meta['engine']} · phiên bản {meta['dataset_version']}")
    st.caption(f"Run {meta['run_id']} · UTC {meta['started_utc']} · {meta['elapsed_seconds']:.2f} giây (tổng hợp, lấy kết quả, đối chiếu nếu chọn và quan sát plan; không gồm nạp/validation/xuất Parquet)")
    cols=st.columns(4)
    for col,label,value in zip(cols,['Doanh thu','Số đơn hàng','Số khách hàng','Số lượng bán'],[f"{kpi['Revenue']:,.2f}",kpi['Orders'],kpi['Customers'],kpi['Quantity']]): col.metric(label,value)
    st.caption(f'Đơn vị doanh thu: {currency}. CSV giữ đủ độ chính xác; màn hình làm tròn 2 chữ số.')
    if kpi['Orders']==0: st.info('Không có dữ liệu phù hợp với bộ lọc đã áp dụng. Các KPI bằng 0.')
    left,right=st.columns([1,1])
    monthly=small_frame(report['monthly'],REPORT_COLUMNS['monthly'])
    top=small_frame(report['top_products'],REPORT_COLUMNS['top_products'])
    with left:
        st.subheader('Doanh thu theo năm–tháng')
        if not monthly.empty: st.plotly_chart(px.line(monthly,x='OrderMonth',y='Revenue',markers=True,color_discrete_sequence=['#007f78'],labels={'OrderMonth':'Tháng','Revenue':'Doanh thu'}),use_container_width=True)
        st.dataframe(monthly,hide_index=True,use_container_width=True)
    with right:
        st.subheader('Sản phẩm đóng góp cao nhất')
        if not top.empty: st.plotly_chart(px.bar(top,x='Revenue',y='ProductName',orientation='h',color_discrete_sequence=['#159b96'],labels={'Revenue':'Doanh thu','ProductName':'Sản phẩm'}).update_layout(yaxis={'categoryorder':'total ascending'}),use_container_width=True)
        st.dataframe(top,hide_index=True,use_container_width=True)
    if result['comparison']:
        status=result['comparison']['status']
        if status=='PASS': st.success('Đối chiếu DataFrame API / Spark SQL: PASS — KPI, tháng và Top sản phẩm khớp chính xác.')
        else: st.error(f"Đối chiếu FAIL: {result['comparison']['differences']}")
    st.subheader('Tải báo cáo của lần chạy này')
    cols=st.columns(4)
    for col,(key,columns) in zip(cols,REPORT_COLUMNS.items()):
        col.download_button(f'Tải {key}.csv',csv_bytes(report[key],columns),f"{meta['run_id']}_{key}.csv",'text/csv',key=f'download_{key}',on_click='ignore')
    import json
    cols[3].download_button('Tải metadata bộ lọc',json.dumps(meta,ensure_ascii=False,indent=2).encode('utf-8'),f"{meta['run_id']}_metadata.json",'application/json',on_click='ignore')
