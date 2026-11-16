from datetime import date
from decimal import Decimal
from streamlit.testing.v1 import AppTest
from src.spark_pipeline.spark_session import ROOT

def test_app_state_submit_engine_empty_invalid_reload(spark):
    app=AppTest.from_file(str(ROOT/'app.py'),default_timeout=180)
    app.session_state['dataset']='Fixture tiny'
    app.run()
    assert not app.exception
    version=app.session_state['data']['version']
    app.button(key='FormSubmitter:filters-Phân tích').click().run()
    assert not app.exception
    assert app.session_state['result']['report']['kpi'][0]['Revenue']==Decimal('53')
    old_id=app.session_state['result']['metadata']['run_id']
    app.run()  # download/rerun logic keeps stored result, no query submit
    assert app.session_state['result']['metadata']['run_id']==old_id
    app.selectbox(key=f'country_{version}').select('France')
    app.number_input(key='top_n').set_value(1)
    app.selectbox(key='engine').select('Spark SQL')
    app.button(key='FormSubmitter:filters-Đối chiếu hai cách').click().run()
    assert not app.exception
    assert app.session_state['result']['report']['kpi'][0]['Revenue']==Decimal('33')
    assert app.session_state['result']['comparison']['status']=='PASS'
    app.date_input(key=f'start_{version}').set_value(date(2025,1,1))
    app.date_input(key=f'end_{version}').set_value(date(2025,1,31))
    app.button(key='FormSubmitter:filters-Phân tích').click().run()
    assert app.session_state['result']['report']['kpi'][0]['Orders']==0
    app.date_input(key=f'start_{version}').set_value(date(2025,2,1))
    app.button(key='FormSubmitter:filters-Phân tích').click().run()
    assert app.error and 'Ngày bắt đầu' in app.error[0].value
    assert 'result' not in app.session_state
    app.button(key='reload').click().run()
    assert not app.exception and 'result' not in app.session_state
    app.button(key='rdd_button').click().run()
    assert not app.exception and app.session_state['rdd']['status']=='PASS'
    assert app.session_state['rdd']['quantities']==[(1,3),(2,3)]
    app.selectbox(key='dataset').select('Bộ lỗi cố ý (dirty)').run()
    assert not app.exception
    assert app.session_state['data']['quality']['Customers']['rejected_rows']==3
    assert 'result' not in app.session_state

def test_ui_changed_version_and_friendly_error(spark):
    path=ROOT/'data/fixtures/tiny/Products.csv'
    original=path.read_bytes()
    app=AppTest.from_file(str(ROOT/'app.py'),default_timeout=180)
    app.session_state['dataset']='Fixture tiny'; app.run()
    app.button(key='FormSubmitter:filters-Phân tích').click().run()
    version=app.session_state['data']['version']
    try:
        path.write_text(original.decode('utf-8').replace('Sản phẩm 1','Tên đổi'),encoding='utf-8')
        app.run()
        assert app.session_state['data']['version']!=version
        assert 'result' not in app.session_state
        assert app.warning
        path.write_text('WrongHeader\nx\n',encoding='utf-8')
        app.button(key='reload').click().run()
        assert not app.exception
        assert app.error and 'Không thể nạp bộ dữ liệu' in app.error[0].value
    finally:
        path.write_bytes(original)
