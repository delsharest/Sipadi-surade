import pandas as pd
import streamlit as st

from engine import (
    ROOT,
    get_default_record,
    get_village_codes,
    load_data,
    load_evaluation_artifacts,
    load_model,
)
from ui_components import (
    apply_record_to_state,
    render_dataset_page,
    render_evaluation_page,
    render_footer,
    render_home_page,
    render_navbar,
    render_prediction_page,
    restore_form_store,
    save_form_store,
    scroll_to_top,
)
from ui_styles import inject_design_system

st.set_page_config(
    page_title='SIPADI Surade',
    page_icon='🌾',
    layout='wide',
    initial_sidebar_state='collapsed',
)

inject_design_system()

HERO_IMAGE = ROOT / 'assets' / 'hero_padi.jpg'


@st.cache_resource
def get_model():
    return load_model()


@st.cache_data
def get_data():
    train, test = load_data()
    return train, test, pd.concat([train, test], ignore_index=True)


@st.cache_data
def get_evaluations():
    return load_evaluation_artifacts()


try:
    bundle = get_model()
    train, test, data = get_data()
    validation_df, eval_test_df = get_evaluations()
except Exception as exc:
    st.error(f'Gagal memuat sumber daya aplikasi: {exc}')
    st.stop()

village_codes = get_village_codes(data)
villages = list(village_codes.keys())

if 'page' not in st.session_state:
    st.session_state['page'] = 'Home'
    st.session_state['_last_rendered_page'] = 'Home'

if not st.session_state.get('inp_initialized'):
    default_desa = 'Surade' if 'Surade' in villages else villages[0]
    default_rec = get_default_record(data, default_desa, 'MT1')
    apply_record_to_state(default_rec, keep_tahun=False, mount_widgets=False)
    st.session_state['pred_seq'] = 1
    st.session_state['inp_initialized'] = True

# Snapshot active form widget values only when Prediksi Produksi is active
if st.session_state['page'] == 'Prediksi Produksi':
    save_form_store()

current_page = st.session_state['page']
prev_rendered_page = st.session_state.get('_last_rendered_page')
if prev_rendered_page is not None and prev_rendered_page != current_page:
    if not st.session_state.get('_scroll_to_top_pending'):
        st.session_state['_scroll_to_top_pending'] = True
        st.session_state['_scroll_to_top_nonce'] = int(st.session_state.get('_scroll_to_top_nonce', 0)) + 1
st.session_state['_last_rendered_page'] = current_page

render_navbar(current_page)

if current_page == 'Home':
    render_home_page(
        train=train,
        test=test,
        data=data,
        hero_image=HERO_IMAGE,
    )
elif current_page == 'Prediksi Produksi':
    restore_form_store()
    render_prediction_page(
        bundle=bundle,
        train=train,
        data=data,
        villages=villages,
        village_codes=village_codes,
    )
    save_form_store()
elif current_page == 'Dataset':
    render_dataset_page(
        train=train,
        test=test,
        data=data,
    )
else:
    render_evaluation_page(
        validation_df=validation_df,
        eval_test_df=eval_test_df,
    )

render_footer()

if st.session_state.pop('_scroll_to_top_pending', False):
    scroll_to_top(int(st.session_state.get('_scroll_to_top_nonce', 1)))
