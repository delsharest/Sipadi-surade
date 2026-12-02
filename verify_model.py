import numpy as np
import pandas as pd
from engine import ROOT, load_model, load_data, predict_season

bundle=load_model()
train,test=load_data()
expected=pd.read_csv(ROOT/'hasil'/'hasil_testing.csv')
all_preds=[]
for _, group in test.groupby('periode_id',sort=True):
    out=predict_season(bundle,group,sorted(train.nama_desa.unique()))
    all_preds.extend(out.prediksi_produktivitas_skala_asli)
assert np.allclose(all_preds,expected.prediksi,atol=1e-8,rtol=1e-8)
print('OK: 48 prediksi identik dengan hasil testing Colab (toleransi numerik).')
