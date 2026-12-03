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


def get_village_codes(data: pd.DataFrame) -> dict[str, str]:
    """Return sorted mapping of nama_desa to kode_desa from the dataset."""
    pairs = (
        data[['nama_desa', 'kode_desa']]
        .dropna()
        .drop_duplicates(subset=['nama_desa'])
        .sort_values('nama_desa')
    )
    return dict(zip(pairs['nama_desa'], pairs['kode_desa'].astype(str)))


def get_default_record(data: pd.DataFrame, nama_desa: str, musim_tanam: str) -> dict:
    """Return latest historical record for a village and season as form defaults."""
    subset = data[(data['nama_desa'] == nama_desa) & (data['musim_tanam'] == musim_tanam)]
    if subset.empty:
        subset = data[data['nama_desa'] == nama_desa]
    if subset.empty:
        subset = data
    row = subset.sort_values(['tahun', 'periode_id']).iloc[-1]
    ket = row.get('keterangan', '')
    return {
        'kode_desa': str(row['kode_desa']),
        'nama_desa': str(row['nama_desa']),
        'kecamatan': str(row['kecamatan']),
        'tahun': int(row['tahun']),
        'musim_tanam': str(row['musim_tanam']),
        'luas_tanam_ha': float(row['luas_tanam_ha']),
        'luas_panen_ha': float(row['luas_panen_ha']),
        'luas_puso_ha': float(row['luas_puso_ha']),
        'varietas_dominan': str(row['varietas_dominan']),
        'jenis_pengairan': str(row['jenis_pengairan']),
        'teknik_tanam': str(row['teknik_tanam']),
        'tenaga_kerja_hok_ha': float(row['tenaga_kerja_hok_ha']),
        'indeks_pertanaman': int(row['indeks_pertanaman']),
        'pupuk_urea_kg_ha': float(row['pupuk_urea_kg_ha']),
        'pupuk_sp36_kg_ha': float(row['pupuk_sp36_kg_ha']),
        'pupuk_kcl_kg_ha': float(row['pupuk_kcl_kg_ha']),
        'pupuk_npk_kg_ha': float(row['pupuk_npk_kg_ha']),
        'pupuk_organik_kg_ha': float(row['pupuk_organik_kg_ha']),
        'luas_serangan_opt_ha': float(row['luas_serangan_opt_ha']),
        'jenis_opt_dominan': str(row['jenis_opt_dominan']),
        'curah_hujan_musim_mm': float(row['curah_hujan_musim_mm']),
        'hari_hujan_musim': int(row['hari_hujan_musim']),
        'suhu_rata_c': float(row['suhu_rata_c']),
        'keterangan': '' if pd.isna(ket) else str(ket),
    }


def compute_cek_puso(luas_tanam_ha: float, luas_panen_ha: float, luas_puso_ha: float) -> dict[str, str]:
    """Compute cek_puso status automatically from land area inputs."""
    if luas_tanam_ha <= 0:
        return {
            'status': 'Perlu Verifikasi',
            'detail': 'Luas tanam harus lebih besar dari 0 ha.',
            'tone': 'danger',
        }
    if luas_puso_ha > luas_tanam_ha or luas_panen_ha > luas_tanam_ha:
        return {
            'status': 'Perlu Verifikasi',
            'detail': 'Luas panen atau luas puso melebihi luas tanam.',
            'tone': 'danger',
        }
    selisih = abs((luas_tanam_ha - luas_puso_ha) - luas_panen_ha)
    if selisih > 0.05:
        return {
            'status': 'Tidak Konsisten',
            'detail': f'Selisih antara (luas tanam - puso) dan luas panen sebesar {selisih:,.2f} ha.',
            'tone': 'warning',
        }
    if luas_puso_ha == 0:
        return {
            'status': 'OK',
            'detail': 'Tidak ada lahan puso; seluruh luas tanam tercatat panen.',
            'tone': 'success',
        }
    if luas_puso_ha >= luas_tanam_ha - 1e-6:
        return {
            'status': 'Puso Total (100%)',
            'detail': 'Seluruh area tanam mengalami gagal panen (puso).',
            'tone': 'danger',
        }
    pct = (luas_puso_ha / luas_tanam_ha) * 100
    return {
        'status': f'Ada Puso ({pct:.1f}%)',
        'detail': f'Terdapat {luas_puso_ha:,.2f} ha lahan puso dari {luas_tanam_ha:,.2f} ha luas tanam.',
        'tone': 'warning',
    }


def predict_single(bundle: dict, record: dict) -> dict:
    """Validate a single observation dict and predict productivity and production using the existing model."""
    frame = pd.DataFrame([record])
    x = frame[FEATURES].copy()
    if x.isna().any().any() or x[CAT].astype(str).apply(lambda s: s.str.strip().eq('')).any().any():
        raise ValueError('Semua fitur wajib (desa, musim tanam, varietas, teknik tanam, dan nilai numerik utama) harus diisi.')
    if x.musim_tanam.iloc[0] not in ['MT1', 'MT2']:
        raise ValueError('Pilih musim tanam MT1 atau MT2.')
    x[NUM] = x[NUM].apply(pd.to_numeric, errors='raise')
    if not np.isfinite(x[NUM].to_numpy()).all():
        raise ValueError('Nilai numerik harus berupa angka terbatas yang valid.')
    if (x[[n for n in NUM if n != 'suhu_rata_c']] < 0).any().any() or float(x.luas_tanam_ha.iloc[0]) <= 0:
        raise ValueError('Luas tanam harus > 0 dan nilai input tidak boleh negatif.')
    if float(x.luas_serangan_opt_ha.iloc[0]) > float(x.luas_tanam_ha.iloc[0]):
        raise ValueError('Luas serangan OPT tidak boleh melebihi luas tanam.')
    if float(x.hari_hujan_musim.iloc[0]) > 184:
        raise ValueError('Jumlah hari hujan tidak boleh melebihi 184 hari dalam satu musim tanam.')

    pred = float(bundle['pipeline'].predict(x.to_numpy(dtype=object))[0])
    if not np.isfinite(pred) or pred < 0:
        raise ValueError('Hasil prediksi di luar batas wajar. Periksa kembali nilai input.')

    luas_tanam = float(x.luas_tanam_ha.iloc[0])
    produksi_ton = luas_tanam * pred / 10.0
    cek_puso = compute_cek_puso(
        luas_tanam,
        float(record.get('luas_panen_ha', luas_tanam)),
        float(record.get('luas_puso_ha', 0.0)),
    )
    return {
        'produktivitas_ku_ha': pred,
        'produksi_ton': produksi_ton,
        'cek_puso': cek_puso,
    }


def load_evaluation_artifacts() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load validation comparison and final testing evaluation tables from hasil/."""
    results_dir = ROOT / 'hasil'
    validation = pd.read_csv(results_dir / 'hasil_validasi.csv')
    eval_test = pd.read_csv(results_dir / 'evaluasi_testing.csv').rename(columns={'Unnamed: 0': 'Model'})
    return validation, eval_test


def compute_land_status(luas_tanam_ha: float, luas_panen_ha: float, luas_puso_ha: float) -> dict[str, str]:
    """Return human-readable Indonesian land area consistency status for UI display."""
    raw = compute_cek_puso(luas_tanam_ha, luas_panen_ha, luas_puso_ha)
    status = raw['status']
    if status == 'OK':
        label = 'Sesuai (Tanpa Puso)'
    elif status.startswith('Ada Puso'):
        label = status.replace('Ada Puso', 'Terdapat Lahan Puso')
    elif status.startswith('Puso Total'):
        label = 'Puso Total (100%)'
    elif status == 'Tidak Konsisten':
        label = 'Perlu Pemeriksaan Selisih Luas'
    else:
        label = 'Perlu Verifikasi Luas Lahan'
    return {
        'label': label,
        'raw_status': status,
        'detail': raw['detail'],
        'tone': raw['tone'],
    }
