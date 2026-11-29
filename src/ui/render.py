"""Các bảng đưa lên web đã tổng hợp hoặc preview tối đa 100 dòng."""
import json
import pandas as pd
import plotly.express as px
import streamlit as st
from src.spark_pipeline.spark_export import REPORT_COLUMNS,csv_bytes
from src.ui.theme import PALETTE,style_figure

CHART_CONFIG={'displayModeBar':False}

def small_frame(rows,columns):
    frame=pd.DataFrame(rows,columns=columns)
    if 'Revenue' in frame: frame['Revenue']=frame['Revenue'].map(float)
    return frame

def monthly_figure(monthly):
    """Đường doanh thu theo tháng: nét cong, vùng tô nhạt, tooltip có tháng và giá trị."""
    fig=px.line(monthly,x='OrderMonth',y='Revenue',markers=True,labels={'OrderMonth':'Tháng','Revenue':'Doanh thu'})
    fig.update_traces(line=dict(color=PALETTE['amber'],width=3,shape='spline',smoothing=.7),fill='tozeroy',
        fillcolor='rgba(217,164,91,.14)',marker=dict(size=8,color=PALETTE['amber'],line=dict(color=PALETTE['bg'],width=2)),
        hovertemplate='<b>%{x|%m/%Y}</b><br>Doanh thu: %{y:,.2f}<extra></extra>')
    fig.update_xaxes(tickformat='%m/%Y',title=None,nticks=5)
    fig.update_yaxes(title=None,tickformat=',.0f',rangemode='tozero',automargin=True)
    return style_figure(fig)

def top_figure(top):
    """Thanh ngang: thang màu từ xanh lục trầm đến hổ phách theo doanh thu, nhãn giá trị ở đầu thanh."""
    fig=px.bar(top,x='Revenue',y='ProductName',orientation='h',color='Revenue',
        color_continuous_scale=[PALETTE['sage'],PALETTE['amber']],labels={'Revenue':'Doanh thu','ProductName':'Sản phẩm'})
    fig.update_traces(texttemplate='%{x:,.0f}',textposition='outside',cliponaxis=False,textfont=dict(color=PALETTE['text'],size=12),
        marker=dict(cornerradius=6),hovertemplate='<b>%{y}</b><br>Doanh thu: %{x:,.2f}<extra></extra>')
    fig.update_layout(coloraxis_showscale=False,yaxis=dict(categoryorder='total ascending'),bargap=.35)
    fig.update_xaxes(title=None,showgrid=True,tickformat='~s',nticks=4)
    fig.update_yaxes(title=None,showgrid=False,automargin=True)
    style_figure(fig,height=max(300,52*len(top)+60))
    # Đặt lề phải sau style_figure để nhãn giá trị ngoài đầu thanh dài nhất không bị cắt.
    return fig.update_layout(margin=dict(l=16,r=76,t=20,b=32))

def render_report(result,currency):
    report=result['report']; meta=result['metadata']; kpi=report['kpi'][0]
    st.caption(f"Đã áp dụng: {meta['filters']} · {meta['engine']} · phiên bản {meta['dataset_version']}")
    st.caption(f"Run {meta['run_id']} · UTC {meta['started_utc']} · {meta['elapsed_seconds']:.2f} giây (tổng hợp, lấy kết quả, đối chiếu nếu chọn và quan sát plan; không gồm nạp/validation/xuất Parquet)")
    cols=st.columns(4)
    for col,label,value in zip(cols,['Doanh thu','Số đơn hàng','Số khách hàng','Số lượng bán'],[f"{kpi['Revenue']:,.2f}",f"{kpi['Orders']:,}",f"{kpi['Customers']:,}",f"{kpi['Quantity']:,}"]): col.metric(label,value)
    st.caption(f'Đơn vị doanh thu: {currency}. CSV giữ đủ độ chính xác; màn hình làm tròn 2 chữ số.')
    if kpi['Orders']==0: st.info('Không có dữ liệu phù hợp với bộ lọc đã áp dụng. Các KPI bằng 0.')
    left,right=st.columns([1,1])
    monthly=small_frame(report['monthly'],REPORT_COLUMNS['monthly'])
    top=small_frame(report['top_products'],REPORT_COLUMNS['top_products'])
    with left:
        st.subheader('Doanh thu theo năm–tháng')
        if not monthly.empty: st.plotly_chart(monthly_figure(monthly),use_container_width=True,theme=None,config=CHART_CONFIG)
        st.dataframe(monthly,hide_index=True,use_container_width=True)
    with right:
        st.subheader('Sản phẩm đóng góp cao nhất')
        if not top.empty: st.plotly_chart(top_figure(top),use_container_width=True,theme=None,config=CHART_CONFIG)
        st.dataframe(top,hide_index=True,use_container_width=True)
    if result['comparison']:
        status=result['comparison']['status']
        if status=='PASS': st.success('Đối chiếu DataFrame API / Spark SQL: PASS — KPI, tháng và Top sản phẩm khớp chính xác.')
        else: st.error(f"Đối chiếu FAIL: {result['comparison']['differences']}")
    st.subheader('Tải báo cáo của lần chạy này')
    cols=st.columns(4)
    for col,(key,columns) in zip(cols,REPORT_COLUMNS.items()):
        col.download_button(f'Tải {key}.csv',csv_bytes(report[key],columns),f"{meta['run_id']}_{key}.csv",'text/csv',key=f'download_{key}',on_click='ignore')
    cols[3].download_button('Tải metadata bộ lọc',json.dumps(meta,ensure_ascii=False,indent=2).encode('utf-8'),f"{meta['run_id']}_metadata.json",'application/json',on_click='ignore')
