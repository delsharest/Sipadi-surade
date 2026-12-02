from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import sklearn

ROOT = Path(__file__).resolve().parent
MODEL_VERSION = '1.6.1'
CAT = ['nama_desa', 'musim_tanam', 'varietas_dominan', 'teknik_tanam']
NUM = ['luas_tanam_ha', 'tenaga_kerja_hok_ha', 'luas_serangan_opt_ha',
       'curah_hujan_musim_mm', 'hari_hujan_musim', 'suhu_rata_c']
FEATURES = CAT + NUM
LABELS = dict(zip(FEATURES, ['Desa', 'Musim tanam', 'Varietas', 'Teknik tanam',
    'Luas tanam (ha)', 'Tenaga kerja (HOK/ha)', 'Serangan OPT (ha)',
    'Curah hujan (mm/musim)', 'Hari hujan (hari/musim)', 'Suhu (°C)']))

def load_model(strict=True):
    if strict and sklearn.__version__ != MODEL_VERSION:
        raise RuntimeError(f'Gunakan scikit-learn {MODEL_VERSION}; terpasang {sklearn.__version__}. Jalankan pip install -r requirements.txt.')
    # Only load the bundled model from the user's own Colab experiment.
    bundle = joblib.load(ROOT / 'model' / 'model_surade.joblib')
    if bundle['features'] != FEATURES or bundle['target'] != 'produktivitas_asli':
        raise ValueError('Skema model tidak cocok.')
    return bundle

def load_data():
    train = pd.read_csv(ROOT/'data'/'train.csv', dtype={'kode_desa':str})
    test = pd.read_csv(ROOT/'data'/'test.csv', dtype={'kode_desa':str})
    return train, test

def predict_season(bundle, frame, expected_villages):
    x = frame[FEATURES].copy()
    if len(x) != len(expected_villages) or set(x.nama_desa) != set(expected_villages) or x.nama_desa.duplicated().any():
        raise ValueError('Isi tepat satu baris untuk setiap desa dalam cakupan dataset.')
    if x.isna().any().any() or x[CAT].astype(str).apply(lambda s:s.str.strip().eq('')).any().any():
        raise ValueError('Semua fitur wajib diisi.')
    if x.musim_tanam.nunique() != 1 or x.musim_tanam.iloc[0] not in ['MT1','MT2']:
        raise ValueError('Gunakan satu musim tanam MT1 atau MT2.')
    x[NUM] = x[NUM].apply(pd.to_numeric, errors='raise')
    if not np.isfinite(x[NUM].to_numpy()).all():
        raise ValueError('Nilai numerik harus terbatas.')
    if (x[[n for n in NUM if n!='suhu_rata_c']] < 0).any().any() or x.luas_tanam_ha.sum() <= 0:
        raise ValueError('Nilai luas dan kondisi pertanian tidak boleh negatif; total luas harus positif.')
    if (x.luas_serangan_opt_ha > x.luas_tanam_ha).any():
        raise ValueError('Luas serangan OPT tidak boleh melebihi luas tanam.')
    if (x.hari_hujan_musim > 184).any():
        raise ValueError('Jumlah hari hujan tidak boleh melebihi 184 dalam satu periode enam bulan.')
    pred = bundle['pipeline'].predict(x.to_numpy(dtype=object))
    if not np.isfinite(pred).all() or (pred < 0).any():
        raise ValueError('Prediksi di luar batas wajar. Periksa input.')
    result = x[['nama_desa','musim_tanam','luas_tanam_ha']].copy()
    result['prediksi_produktivitas_skala_asli'] = pred
    result['prediksi_produksi_skala_excel'] = x.luas_tanam_ha.to_numpy() * pred / 10
    return result

def warnings_for(bundle, frame, train):
    messages=[]
    known = bundle['pipeline'].named_steps['preprocess'].named_transformers_['category'].categories_
    for col, values in zip(CAT, known):
        unknown = sorted(set(frame[col].dropna()) - set(values))
        if unknown:
            messages.append(f'{LABELS[col]} belum dikenal saat training: {", ".join(map(str, unknown))}. Encoding mengabaikan kategori baru; prediksi perlu ditafsirkan hati-hati.')
    for col in NUM:
        series = pd.to_numeric(frame[col], errors='coerce')
        lo, hi = train[col].min(), train[col].max()
        count = int(((series < lo) | (series > hi)).sum())
        if count:
            messages.append(f'{LABELS[col]}: {count} nilai di luar rentang data latih ({lo:g}–{hi:g}).')
    return messages
