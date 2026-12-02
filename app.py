import streamlit as st
import pandas as pd
from engine import ROOT, FEATURES, LABELS, NUM, load_model, load_data, predict_season, warnings_for

st.set_page_config(page_title='SIPADI Surade', page_icon='🌾', layout='wide')

@st.cache_resource
def get_model():
    return load_model()

@st.cache_data
def get_data():
    train, test = load_data()
    return train, test, pd.concat([train,test],ignore_index=True)

try:
    bundle = get_model()
    train, test, data = get_data()
except Exception as exc:
    st.error(str(exc))
    st.stop()

villages = sorted(train.nama_desa.unique())
results = ROOT/'hasil'
validation = pd.read_csv(results/'hasil_validasi.csv')
eval_test = pd.read_csv(results/'evaluasi_testing.csv').rename(columns={'Unnamed: 0':'Model'})
season_test = pd.read_csv(results/'hasil_testing_per_musim.csv')

st.sidebar.title('🌾 SIPADI Surade')
st.sidebar.caption('Prototipe penelitian · UMMI 2026')
page = st.sidebar.radio('Navigasi', ['Dashboard','Prediksi produksi','Dataset','Evaluasi model'])
st.sidebar.divider()
st.sidebar.caption('Model: Multiple Linear Regression | 120 data latih | 48 data uji')
st.title('SIPADI Surade')
st.caption('Sistem prediksi produksi padi per musim tanam — Kecamatan Surade')
st.warning('Prototipe penelitian: satuan produktivitas belum dikonfirmasi. Produksi ditampilkan pada skala asli Excel, bukan ton tervalidasi. Luas tanam digunakan sebagai proksi luas panen.')

if page == 'Dashboard':
    c=st.columns(4)
    c[0].metric('Observasi',len(data)); c[1].metric('Desa tercatat',len(villages)); c[2].metric('Musim historis',data.periode_id.nunique()); c[3].metric('R² produktivitas uji',f'{eval_test.R2.iloc[0]:.4f}')
    st.subheader('Riwayat produksi tercatat')
    history=data.groupby(['tahun','musim_tanam'],as_index=False).produksi_ton_asli.sum()
    history['periode']=history.tahun.astype(str)+' '+history.musim_tanam
    st.line_chart(history.set_index('periode').produksi_ton_asli.rename('Produksi (skala Excel)'))
    st.info('Satu model dilatih dengan data seluruh desa. Prediksi produksi tiap desa dijumlahkan untuk mendapatkan estimasi cakupan kecamatan. Pilih menu Prediksi produksi untuk mencoba.')

elif page == 'Prediksi produksi':
    st.subheader('Form prediksi satu musim tanam')
    st.write('Pilih periode tujuan, kemudian isi kondisi pertanian setiap desa. Angka awal adalah contoh historis yang dapat diedit, bukan data realtime otomatis.')
    c1,c2,c3=st.columns(3)
    year=c1.number_input('Tahun akhir periode (label)', min_value=2020,max_value=2100,value=2027,step=1)
    season=c2.selectbox('Musim tanam', ['MT1','MT2'])
    years=sorted(data[data.musim_tanam==season].tahun.unique(),reverse=True)
    example_year=c3.selectbox('Contoh input dari tahun',years)
    st.caption('Tahun hanya label laporan; tidak menjadi fitur model. MT1: Oktober–Maret; MT2: April–September.')
    sample=data[(data.tahun==example_year)&(data.musim_tanam==season)][FEATURES].sort_values('nama_desa').reset_index(drop=True)
    config={c:st.column_config.NumberColumn(LABELS[c],format='%.4f',required=True) for c in NUM}
    config['nama_desa']=st.column_config.TextColumn('Desa')
    for col in ['varietas_dominan','teknik_tanam']:
        config[col]=st.column_config.SelectboxColumn(LABELS[col],options=sorted(data[col].unique()),required=True)
    form_key=f'{year}_{season}_{example_year}'
    with st.form('prediksi_'+form_key):
        edited=st.data_editor(sample.drop(columns='musim_tanam'),column_config=config,disabled=['nama_desa'],hide_index=True,num_rows='fixed',use_container_width=True,key='editor_'+form_key)
        submit=st.form_submit_button('Submit Prediksi',type='primary',use_container_width=True)
    if submit:
        try:
            edited=edited.copy(); edited['musim_tanam']=season
            r=predict_season(bundle,edited,villages)
            r.insert(0,'tahun',int(year))
            st.session_state['prediction']=(form_key,r,warnings_for(bundle,edited,train))
        except Exception as exc:
            st.session_state.pop('prediction',None);st.error(str(exc))
    saved=st.session_state.get('prediction')
    if saved and saved[0]==form_key:
        _,r,alerts=saved
        st.success(f'Hasil prediksi untuk {int(year)} {season} — {len(r)} desa dalam dataset.')
        for msg in alerts: st.warning(msg)
        c=st.columns(3)
        total=r.prediksi_produksi_skala_excel.sum(); area=r.luas_tanam_ha.sum()
        c[0].metric('Estimasi produksi (skala Excel)',f'{total:,.2f}')
        c[1].metric('Total luas tanam (ha)',f'{area:,.2f}')
        c[2].metric('Produktivitas tertimbang (skala asli)',f'{total*10/area:.4f}')
        st.caption('Rumus sementara: luas tanam × produktivitas hasil model ÷ 10, dijumlahkan untuk semua desa. Belum dikonversi ke ton yang tervalidasi.')
        st.bar_chart(r.set_index('nama_desa').prediksi_produksi_skala_excel)
        st.dataframe(r.round(4),hide_index=True,use_container_width=True)
        st.download_button('Unduh hasil prediksi CSV',r.to_csv(index=False).encode('utf-8-sig'),f'prediksi_{int(year)}_{season}.csv','text/csv')
        st.caption('Jika mengedit input lagi, tekan Submit Prediksi untuk memperbarui hasil.')

elif page == 'Dataset':
    st.subheader('Dataset penelitian')
    split=st.selectbox('Kelompok data',['Semua','Training','Testing'])
    frame={'Semua':data,'Training':train,'Testing':test}[split]
    st.caption(f'{len(frame)} observasi · Training 2020–2024 · Testing 2025–2026')
    st.dataframe(frame,hide_index=True,use_container_width=True)
    st.download_button('Unduh dataset CSV',frame.to_csv(index=False).encode('utf-8-sig'),'dataset_surade.csv','text/csv')

else:
    st.subheader('Perbandingan algoritma pada validasi waktu')
    st.dataframe(validation.round(4),hide_index=True,use_container_width=True)
    st.bar_chart(validation.set_index('Model').RMSE_produksi_skala_excel)
    st.caption('Model terpilih berdasarkan RMSE produksi agregat terkecil: Linear Regression. Data testing tidak digunakan untuk pemilihan model.')
    st.subheader('Pengujian akhir produktivitas (48 observasi)')
    cols=st.columns(4)
    for col,name in zip(cols,['MAE','MSE','RMSE','R2']): col.metric(name,f'{eval_test[name].iloc[0]:.4f}')
    st.caption('RMSE semakin kecil semakin baik; R² bukan persentase akurasi.')
    st.subheader('Produksi aktual vs prediksi (4 musim uji)')
    season_test['periode']=season_test.tahun.astype(str)+' '+season_test.musim_tanam
    st.line_chart(season_test.set_index('periode')[['aktual','prediksi']])
    st.dataframe(season_test.round(4),hide_index=True,use_container_width=True)
    st.caption('Skala Excel; empat musim uji, kemungkinan data historis berulang, dan cakupan 12 desa merupakan keterbatasan penelitian.')
