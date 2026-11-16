import json,inspect
from datetime import date
import pandas as pd
import streamlit as st
from src.data_generation.prepare import ROOT,dataset_version,HEADERS
from src.spark_pipeline.spark_session import create_spark
from src.spark_pipeline.spark_service import load_dataset,release_dataset,run_analysis
from src.spark_pipeline.spark_inspection import runtime_info
from src.spark_pipeline.spark_export import csv_bytes,export_parquet,write_json
from src.spark_pipeline.spark_rdd_demo import rdd_demo
from src.spark_pipeline import spark_analytics_df,spark_analytics_sql,spark_sales
from src.ui.render import render_report

st.set_page_config(page_title='Northwind · Phân tích bằng Spark',page_icon='📊',layout='wide')
st.markdown('''<style>.block-container{padding-top:2rem}h1,h2,h3{color:#174b5a}
div[data-testid="stMetric"]{background:#eaf2f3;padding:18px;border-radius:10px}</style>''',unsafe_allow_html=True)
st.title('Northwind · Phân tích bán hàng bằng Apache Spark')
st.caption('Demo học phần Cơ sở dữ liệu · PySpark xử lý, Streamlit trình bày · chạy local trên một máy')

@st.cache_resource
def get_spark(): return create_spark('Northwind Streamlit demo')

datasets={'Bộ chính':('data/raw','main'),'Bộ lỗi cố ý (dirty)':('data/fixtures/dirty','dirty'),
          'Fixture tiny':('data/fixtures/tiny','tiny')}
if (ROOT/'data/synthetic_offline/Orders.csv').exists():
    datasets['Bộ mô phỏng offline (5.000 đơn)']=('data/synthetic_offline','synthetic_offline')
dataset=st.sidebar.selectbox('Bộ dữ liệu',list(datasets),key='dataset')
folder=ROOT/datasets[dataset][0]
manifest_name=datasets[dataset][1]
reload_clicked=st.sidebar.button('Nạp lại dữ liệu',key='reload')
try:
    version=dataset_version(folder)
    identity=(str(folder),version)
    if reload_clicked or st.session_state.get('identity')!=identity:
        if 'data' in st.session_state: release_dataset(st.session_state.pop('data'))
        for key in ('result','rdd','roundtrip','identity'): st.session_state.pop(key,None)
        with st.spinner('Spark đang đọc, kiểm tra và ghép dữ liệu…'):
            st.session_state.data=load_dataset(get_spark(),folder)
            st.session_state.identity=identity
    data=st.session_state.data
    manifest=json.loads((ROOT/f'data/manifests/{manifest_name}.json').read_text(encoding='utf-8'))
except Exception as exc:
    st.error(f'Không thể nạp bộ dữ liệu: {exc}. Kiểm tra bốn CSV và header; xem docs/SETUP_TROUBLESHOOTING.md.')
    st.stop()
if manifest['mode'] in ('synthetic','fixture'):
    st.info('Dữ liệu bán hàng mô phỏng theo cấu trúc Northwind' + (' — fixture kiểm thử' if manifest['mode']=='fixture' else ''))
else: st.info('Dữ liệu mẫu Northwind của Microsoft; đơn vị tiền nguồn chưa được xác định.')
if not data['bounds'][0]: st.warning('Bộ dữ liệu không còn dòng bán hàng hợp lệ sau kiểm tra.'); st.stop()

with st.sidebar.form('filters'):
    st.subheader('Bộ lọc phân tích')
    country=st.selectbox('Quốc gia khách hàng',['Tất cả']+data['countries'],key=f'country_{version}')
    begin,end=data['bounds']
    start=st.date_input('Ngày bắt đầu',begin,key=f'start_{version}')
    finish=st.date_input('Ngày kết thúc',end,key=f'end_{version}')
    st.caption(f'Khoảng dữ liệu: {begin} → {end}. Có thể chọn ngoài khoảng để kiểm tra kết quả rỗng.')
    top=st.number_input('Top N sản phẩm',1,50,10,key='top_n')
    engine=st.selectbox('Cách phân tích',['DataFrame API','Spark SQL'],key='engine')
    analyze=st.form_submit_button('Phân tích',use_container_width=True)
    compare=st.form_submit_button('Đối chiếu hai cách',use_container_width=True)
st.sidebar.caption('Thay lựa chọn rồi bấm nút. Kết quả luôn ghi bộ lọc đã áp dụng; mỗi submit thực hiện Spark actions.')
if analyze or compare:
    st.session_state.pop('result',None)
    try:
        with st.spinner('Spark đang thực thi báo cáo…'):
            st.session_state.result=run_analysis(get_spark(),data,None if country=='Tất cả' else country,start,finish,int(top),engine,compare)
    except Exception as exc: st.error(f'Không thể phân tích: {exc}')

tab_data,tab_report,tab_spark=st.tabs(['Dữ liệu và chất lượng','Phân tích bán hàng','Spark hoạt động như thế nào?'])
with tab_data:
    st.subheader('Nguồn dữ liệu và phiên bản')
    st.write({'mode':manifest['mode'],'source':manifest['source'],'currency':manifest['currency'],'version_thực_tế':version,'date_min':str(begin),'date_max':str(end)})
    if version!=manifest['version']: st.warning('CSV đã thay đổi so với manifest. Báo cáo dùng checksum mới; hãy cập nhật manifest khi bàn giao bộ mới.')
    with st.expander('Manifest và checksum'): st.json(manifest)
    st.subheader('Đối soát chất lượng bằng Spark')
    quality=[{'table':t,**{k:v for k,v in q.items() if k!='error_flags'}} for t,q in data['quality'].items()]
    st.dataframe(pd.DataFrame(quality),hide_index=True,use_container_width=True)
    st.caption('raw = accepted + rejected + duplicates removed. Error flags có thể chồng lặp trên cùng dòng; không cộng flags để tính rejected.')
    st.download_button('Tải quality.csv',csv_bytes(quality,['table','raw_rows','accepted_rows','rejected_rows','duplicates_removed']),'quality.csv','text/csv',on_click='ignore')
    st.json({t:q['error_flags'] for t,q in data['quality'].items() if q['error_flags']})
    for table in HEADERS:
        with st.expander(f'{table}: schema và preview (tối đa 100 dòng)'):
            st.code(data['clean'][table].schema.simpleString())
            st.dataframe(pd.DataFrame(data['preview'][table]),hide_index=True,use_container_width=True)
    st.caption('Reject giữ _source JSON, _table, _reasons, _description. Xem Parquet trong data/rejected sau khi xuất.')
with tab_report:
    if 'result' not in st.session_state: st.info('Chọn bộ lọc và bấm “Phân tích” để Spark thực thi báo cáo.')
    else:
        render_report(st.session_state.result,manifest['currency'])
        if st.button('Lưu Parquet và đọc lại kiểm chứng',key='export_parquet'):
            try:
                with st.spinner('Spark đang ghi và đọc lại Parquet…'):
                    st.session_state.roundtrip=export_parquet(get_spark(),data['clean'],data['rejected'],data['sales'],version,ROOT)
                    write_json(ROOT/st.session_state.result['output']/'parquet_roundtrip.json',st.session_state.roundtrip)
            except Exception as exc: st.error(f'Xuất Parquet thất bại: {exc}')
        if 'roundtrip' in st.session_state: st.success(f"Parquet round-trip: {st.session_state.roundtrip['status']}, {st.session_state.roundtrip['rows']} dòng")
with tab_spark:
    st.subheader('CSV → Spark → báo cáo nhỏ → Streamlit')
    st.code('CSV staging → cast/validate → join N:1 → Revenue → filter → groupBy/SQL → collect → biểu đồ',language='text')
    st.write('Driver tạo kế hoạch; local[4] dùng tối đa 4 luồng trên máy này. Transformation như filter/join/agg được đánh giá lười. Action như count/collect/write kích hoạt jobs; job chia stages rồi tasks theo partition. Một lần bấm có thể tạo nhiều jobs. DataFrame và SQL cùng dùng Spark SQL engine, PySpark DataFrame không phải typed Dataset API.')
    info=runtime_info(get_spark()); st.json(info)
    if info['ui_url']: st.link_button('Mở Spark UI thực tế',info['ui_url'])
    st.caption('Spark UI → Jobs: tìm run_id ở Description / Job Group; Stages: tasks và shuffle; SQL: plan của query. AQE có thể gộp partitions, broadcast có thể tránh shuffle. Số luồng không bằng số tasks.')
    result=st.session_state.get('result')
    if result:
        st.write(f"Top products hiện quan sát được {result['inspection']['partitions']} partition(s).")
        with st.expander('Schema sales'): st.code(data['sales'].schema.simpleString())
        with st.expander('Kế hoạch formatted của lần chạy'): st.code(result['inspection']['formatted'],language='text')
        module=spark_analytics_sql if result['metadata']['engine']=='Spark SQL' else spark_analytics_df
        st.code(inspect.getsource(module),language='python')
    with st.expander('Code join và tính doanh thu [SPARK-04/05]'): st.code(inspect.getsource(spark_sales),language='python')
    st.write('Dữ liệu clean/sales được Spark persist để tái sử dụng; session_state giữ kết quả nhỏ đã chạy. Nạp lại sẽ unpersist và xoá kết quả. Tải CSV hoặc đổi tab không chạy lại tổng hợp.')
    if st.button('Chạy ví dụ RDD tiny',key='rdd_button'):
        try:
            with st.spinner('Thực thi RDD map/reduceByKey và đối chiếu DataFrame…'): st.session_state.rdd=rdd_demo(get_spark())
        except Exception as exc:
            st.session_state.pop('rdd',None)
            st.error(f'Ví dụ RDD chưa chạy được: {exc}. Nếu vừa sửa source, hãy khởi động lại server để tạo runtime nhất quán.')
    if 'rdd' in st.session_state: st.json(st.session_state.rdd)
