"""Modular 4-page UI components for SIPADI Surade (Phase 03 — Home, Prediksi Produksi, Dataset, Hasil Evaluasi)."""

from pathlib import Path
import html
import math
import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from engine import (
    compute_land_status,
    get_default_record,
    predict_single,
    warnings_for,
)


FORM_KEYS = [
    'inp_kode_desa', 'inp_nama_desa', 'inp_kecamatan', 'inp_tahun', 'inp_musim_tanam',
    'inp_luas_tanam_ha', 'inp_luas_panen_ha', 'inp_luas_puso_ha',
    'inp_varietas_dominan', 'inp_jenis_pengairan', 'inp_teknik_tanam',
    'inp_tenaga_kerja_hok_ha', 'inp_indeks_pertanaman',
    'inp_pupuk_urea_kg_ha', 'inp_pupuk_sp36_kg_ha', 'inp_pupuk_kcl_kg_ha',
    'inp_pupuk_npk_kg_ha', 'inp_pupuk_organik_kg_ha',
    'inp_luas_serangan_opt_ha', 'inp_jenis_opt_dominan',
    'inp_curah_hujan_musim_mm', 'inp_hari_hujan_musim', 'inp_suhu_rata_c',
    'inp_keterangan',
]


def _render_html(raw_html: str) -> None:
    """Render HTML flattened onto one line so CommonMark never parses indented tags as code blocks."""
    compact = ' '.join(line.strip() for line in raw_html.splitlines() if line.strip())
    st.markdown(compact, unsafe_allow_html=True)


def svg_icon(name: str, size: int = 18, color: str = '#254D39') -> str:
    """Return a lightweight monochrome inline SVG icon."""
    icons = {
        'rice': (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M12 22V8"/><path d="M12 13c-3.5 0-6-2.2-6-5.5 3.3 0 6 2.2 6 5.5Z"/>'
            '<path d="M12 16c3.5 0 6-2.2 6-5.5-3.3 0-6 2.2-6 5.5Z"/>'
            '<path d="M12 8c-2.2-1.8-2.5-4.2-1-6 2 1.2 2.5 3.6 1 6Z"/></svg>'
        ),
        'map': (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/>'
            '<circle cx="12" cy="10" r="3"/></svg>'
        ),
        'sprout': (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M7 20h10"/><path d="M10 20c5.5-2.5.8-6.4 3-10"/>'
            '<path d="M9.5 9.4c1.1.8 1.8 2.2 2.3 3.7-2 .4-3.5.4-4.8-.3-1.2-.6-2.3-1.9-3-4.2 2.8-.5 4.4 0 5.5.8Z"/>'
            '<path d="M14.1 6a7 7 0 0 0-1.1 4c1.9-.1 3.3-.6 4.3-1.4 1-1 1.6-2.3 1.7-4.6-2.7.1-4 1-4.9 2Z"/></svg>'
        ),
        'target': (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/>'
            '<circle cx="12" cy="12" r="1.5" fill="currentColor"/></svg>'
        ),
        'area': (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M3 10h18"/><path d="M10 3v18"/></svg>'
        ),
        'fertilizer': (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M10 2v4"/><path d="M14 2v4"/><path d="M7 6h10l1 13a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L7 6Z"/>'
            '<path d="M9 13h6"/></svg>'
        ),
        'shield': (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/></svg>'
        ),
        'cloud': (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/></svg>'
        ),
        'note': (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/>'
            '<path d="M14 2v6h6"/><path d="M8 13h8"/><path d="M8 17h5"/></svg>'
        ),
        'model': (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="4" y="4" width="16" height="16" rx="3"/><rect x="9" y="9" width="6" height="6" rx="1"/>'
            '<path d="M9 1v3"/><path d="M15 1v3"/><path d="M9 20v3"/><path d="M15 20v3"/>'
            '<path d="M20 9h3"/><path d="M20 14h3"/><path d="M1 9h3"/><path d="M1 14h3"/></svg>'
        ),
    }
    return icons.get(name, '')


def format_id_num(val: float, decimals: int = 2) -> str:
    """Format float with Indonesian comma decimal separator and dot thousands separator."""
    formatted = f'{val:,.{decimals}f}'
    return formatted.replace(',', '_').replace('.', ',').replace('_', '.')


def build_prediction_interpretation(rec: dict, res: dict) -> list[str]:
    """Build concise, scientifically accurate Indonesian interpretation paragraphs from submitted prediction data."""
    desa = html.escape(str(rec['nama_desa']))
    tahun = int(rec['tahun'])
    musim_raw = str(rec['musim_tanam']).strip()
    if musim_raw == 'MT1':
        musim_label = 'Musim Tanam 1 (MT1)'
    elif musim_raw == 'MT2':
        musim_label = 'Musim Tanam 2 (MT2)'
    else:
        musim_label = html.escape(musim_raw)

    prod_str = format_id_num(float(res['produktivitas_ku_ha']), 4)
    total_str = format_id_num(float(res['produksi_ton']), 2)
    luas_tanam_str = format_id_num(float(rec['luas_tanam_ha']), 2)

    p1 = (
        f'Berdasarkan kondisi pertanian yang dimasukkan, '
        f'<strong style="color:#203D2D;">Desa {desa}</strong> pada '
        f'<strong style="color:#203D2D;">{musim_label}</strong> tahun '
        f'<strong style="color:#203D2D;">{tahun}</strong> diperkirakan memiliki '
        f'produktivitas padi sebesar <strong style="color:#203D2D;">{prod_str}</strong> '
        f'(skala asli data penelitian) dengan estimasi produksi sebesar '
        f'<strong style="color:#203D2D;">{total_str}</strong> (skala asli Excel) '
        f'khusus untuk tingkat desa tersebut.'
    )
    p2 = (
        f'Estimasi produksi tersebut dihitung dari hasil prediksi produktivitas menggunakan '
        f'<strong style="color:#203D2D;">Multiple Linear Regression</strong> '
        f'(berdasarkan 10 fitur model: wilayah, musim tanam, varietas dominan, teknik tanam, '
        f'luas tanam, tenaga kerja, luas serangan OPT, serta kondisi cuaca) yang dikombinasikan dengan '
        f'<strong style="color:#203D2D;">luas tanam sebesar {luas_tanam_str} ha</strong> '
        f'pada rumus perhitungan produksi (Luas Tanam × Estimasi Produktivitas ÷ 10). '
        f'Sementara itu, variabel pemupukan, jenis pengairan, indeks pertanaman, luas panen, luas puso, '
        f'jenis OPT dominan, dan keterangan dicatat sebagai informasi agronomi pelengkap serta pendukung '
        f'pemeriksaan kesesuaian lahan, bukan fitur langsung model produktivitas.'
    )
    p3 = (
        'Hasil prediksi ini dapat digunakan sebagai informasi awal dalam perencanaan produksi padi '
        'di tingkat desa. Nilai yang ditampilkan merupakan estimasi pada skala data penelitian '
        '(satuan produktivitas dan produksi belum dikonfirmasi secara resmi) sehingga hasil panen aktual '
        'di lapangan dapat berbeda apabila kondisi pertanian atau cuaca mengalami perubahan.'
    )
    return [p1, p2, p3]


def render_prediction_interpretation(rec: dict, res: dict, is_stale: bool = False) -> None:
    """Render dynamic Interpretasi Hasil Prediksi glassmorphism card directly below main prediction cards."""
    paragraphs = build_prediction_interpretation(rec, res)
    stale_note_html = ''
    if is_stale:
        desa = html.escape(str(rec['nama_desa']))
        musim_raw = html.escape(str(rec['musim_tanam']).strip())
        tahun = int(rec['tahun'])
        stale_note_html = (
            '<div style="margin:0 0 14px 0;padding:10px 14px;border-radius:10px;'
            'background:rgba(255,248,235,0.88);border:1px solid rgba(218,178,108,0.65);'
            'font-size:0.84rem;color:#7A5314;line-height:1.55;">'
            f'<strong>Catatan Pembaruan:</strong> Interpretasi di bawah ini masih merujuk pada hasil prediksi '
            f'terakhir yang disubmit (<strong>Desa {desa}</strong>, {musim_raw} {tahun}), bukan perubahan input '
            'formulir yang belum dihitung ulang.'
            '</div>'
        )

    para_html = ''.join(
        f'<p class="body-justify" style="margin:0 0 {"12px" if idx < len(paragraphs) - 1 else "0"} 0;'
        f'font-size:0.91rem;color:#405548;line-height:1.72;">{text}</p>'
        for idx, text in enumerate(paragraphs)
    )
    _render_html(
        f"""
        <div class="glass-card" id="interpretasi-hasil-prediksi" style="padding:24px 28px;margin:0 0 20px 0;">
            <div class="sec-head" style="padding-bottom:10px;margin-bottom:14px;">
                <span class="sec-icon">{svg_icon('note', 19, '#254D39')}</span>
                <h3 class="sec-title" style="font-size:1.08rem;font-weight:700;color:#203D2D;">Interpretasi Hasil Prediksi</h3>
            </div>
            {stale_note_html}
            {para_html}
        </div>
        """
    )


def scroll_to_anchor(anchor_id: str) -> None:
    """Smoothly scroll parent viewport to the requested element ID."""
    components.html(
        f"""
        <script>
        (function() {{
            try {{
                const target = window.parent.document.getElementById("{anchor_id}");
                if (target) {{
                    target.scrollIntoView({{ behavior: "smooth", block: "start" }});
                }}
            }} catch (e) {{}}
        }})();
        </script>
        """,
        height=0,
    )


def scroll_to_top(nonce: int) -> None:
    """Smoothly reset the active Streamlit scrollable container to the top after a page change."""
    components.html(
        f"""
        <script>
        (function() {{
            try {{
                const navNonce = {int(nonce)};
                const win = window.parent || window;
                const doc = win.document;
                if (!doc) return;

                const prefersReduced = Boolean(
                    win.matchMedia && win.matchMedia('(prefers-reduced-motion: reduce)').matches
                );
                const scrollBehavior = prefersReduced ? 'auto' : 'smooth';

                function collectScrollTargets() {{
                    const targets = [];
                    const seen = new Set();
                    function add(el) {{
                        if (el && !seen.has(el)) {{
                            seen.add(el);
                            targets.push(el);
                        }}
                    }}

                    // Primary Streamlit 1.45 vertical scroll viewport
                    add(doc.querySelector('section[data-testid="stMain"]'));
                    add(doc.querySelector('[data-testid="stAppViewContainer"]'));
                    add(doc.querySelector('section.main'));

                    // Catch any scrollable ancestor of the main content block
                    let node = doc.querySelector('[data-testid="stMainBlockContainer"]');
                    while (node && node !== doc.body && node !== doc.documentElement) {{
                        const style = win.getComputedStyle(node);
                        const oy = style ? style.overflowY : '';
                        if ((oy === 'auto' || oy === 'scroll' || oy === 'overlay') && node.scrollHeight > node.clientHeight) {{
                            add(node);
                        }}
                        node = node.parentElement;
                    }}

                    add(doc.scrollingElement);
                    add(doc.documentElement);
                    add(doc.body);
                    return targets;
                }}

                function getMaxScrollTop(targets) {{
                    let maxTop = win.scrollY || win.pageYOffset || 0;
                    for (const el of targets) {{
                        if (typeof el.scrollTop === 'number' && el.scrollTop > maxTop) {{
                            maxTop = el.scrollTop;
                        }}
                    }}
                    return maxTop;
                }}

                function resetScroll(targets) {{
                    for (const el of targets) {{
                        if (typeof el.scrollTop === 'number' && el.scrollTop > 0) {{
                            if (typeof el.scrollTo === 'function') {{
                                el.scrollTo({{ top: 0, left: 0, behavior: scrollBehavior }});
                            }} else {{
                                el.scrollTop = 0;
                            }}
                        }}
                    }}
                    if ((win.scrollY || win.pageYOffset || 0) > 0 && typeof win.scrollTo === 'function') {{
                        win.scrollTo({{ top: 0, left: 0, behavior: scrollBehavior }});
                    }}
                }}

                let userInteracted = false;
                const cancelEvents = ['wheel', 'touchstart', 'pointerdown', 'keydown'];
                const onUserScroll = () => {{
                    userInteracted = true;
                    cleanupListeners();
                }};
                function cleanupListeners() {{
                    for (const evt of cancelEvents) {{
                        win.removeEventListener(evt, onUserScroll);
                    }}
                }}
                for (const evt of cancelEvents) {{
                    win.addEventListener(evt, onUserScroll, {{ passive: true, once: true }});
                }}

                // Wait two animation frames so the destination page DOM finishes committing and laying out
                win.requestAnimationFrame(() => {{
                    win.requestAnimationFrame(() => {{
                        if (userInteracted) {{
                            cleanupListeners();
                            return;
                        }}
                        const targets = collectScrollTargets();
                        const startTop = getMaxScrollTop(targets);
                        if (startTop <= 1) {{
                            cleanupListeners();
                            return;
                        }}

                        resetScroll(targets);

                        // Single fallback retry only if delayed layout/focus prevented initial scroll start
                        win.setTimeout(() => {{
                            if (!userInteracted) {{
                                const freshTargets = collectScrollTargets();
                                const currentTop = getMaxScrollTop(freshTargets);
                                if (currentTop >= startTop && currentTop > 2) {{
                                    resetScroll(freshTargets);
                                }}
                            }}
                            cleanupListeners();
                        }}, 110);
                    }});
                }});
            }} catch (e) {{}}
        }})();
        </script>
        """,
        height=0,
    )


def save_form_store() -> None:
    """Persist current widget values into non-widget backup store across page switches."""
    store = st.session_state.setdefault('form_store', {})
    for key in FORM_KEYS:
        if key in st.session_state:
            store[key] = st.session_state[key]


def restore_form_store() -> None:
    """Restore form widget keys from backup store when returning to Prediksi Produksi."""
    store = st.session_state.get('form_store', {})
    for key, val in store.items():
        if key not in st.session_state:
            st.session_state[key] = val


def apply_record_to_state(rec: dict, keep_tahun: bool = False, mount_widgets: bool = True) -> None:
    """Populate form store (and active widget keys when on Prediksi Produksi) from a record."""
    store = st.session_state.setdefault('form_store', {})
    current_tahun = int(st.session_state.get('inp_tahun', store.get('inp_tahun', 2026)))
    target_tahun = current_tahun if keep_tahun else max(2026, int(rec['tahun']))
    mapping = {
        'inp_kode_desa': str(rec['kode_desa']),
        'inp_nama_desa': str(rec['nama_desa']),
        'inp_kecamatan': str(rec['kecamatan']),
        'inp_tahun': target_tahun,
        'inp_musim_tanam': str(rec['musim_tanam']),
        'inp_luas_tanam_ha': float(rec['luas_tanam_ha']),
        'inp_luas_panen_ha': float(rec['luas_panen_ha']),
        'inp_luas_puso_ha': float(rec['luas_puso_ha']),
        'inp_varietas_dominan': str(rec['varietas_dominan']),
        'inp_jenis_pengairan': str(rec['jenis_pengairan']),
        'inp_teknik_tanam': str(rec['teknik_tanam']),
        'inp_tenaga_kerja_hok_ha': float(rec['tenaga_kerja_hok_ha']),
        'inp_indeks_pertanaman': int(rec['indeks_pertanaman']),
        'inp_pupuk_urea_kg_ha': float(rec['pupuk_urea_kg_ha']),
        'inp_pupuk_sp36_kg_ha': float(rec['pupuk_sp36_kg_ha']),
        'inp_pupuk_kcl_kg_ha': float(rec['pupuk_kcl_kg_ha']),
        'inp_pupuk_npk_kg_ha': float(rec['pupuk_npk_kg_ha']),
        'inp_pupuk_organik_kg_ha': float(rec['pupuk_organik_kg_ha']),
        'inp_luas_serangan_opt_ha': float(rec['luas_serangan_opt_ha']),
        'inp_jenis_opt_dominan': str(rec['jenis_opt_dominan']),
        'inp_curah_hujan_musim_mm': float(rec['curah_hujan_musim_mm']),
        'inp_hari_hujan_musim': int(rec['hari_hujan_musim']),
        'inp_suhu_rata_c': float(rec['suhu_rata_c']),
        'inp_keterangan': str(rec.get('keterangan', '') or ''),
    }
    for key, val in mapping.items():
        store[key] = val
        if mount_widgets:
            st.session_state[key] = val


def current_input_signature() -> tuple:
    """Return immutable tuple of current form inputs to detect post-prediction edits."""
    return tuple(st.session_state.get(k) for k in FORM_KEYS)


def _on_desa_change(village_codes: dict[str, str], data: pd.DataFrame) -> None:
    """Sync Kode Desa and Kecamatan automatically when Nama Desa changes."""
    desa = st.session_state.get('inp_nama_desa')
    if desa in village_codes:
        st.session_state['inp_kode_desa'] = village_codes[desa]
    subset = data[data['nama_desa'] == desa]
    if not subset.empty:
        st.session_state['inp_kecamatan'] = str(subset['kecamatan'].iloc[0])
    save_form_store()


def _set_page(target_page: str) -> None:
    """Update active page before script body runs, snapshotting form state and queuing scroll-to-top on page change."""
    prev_page = st.session_state.get('page')
    if prev_page == 'Prediksi Produksi' and target_page != 'Prediksi Produksi':
        save_form_store()
    if target_page != prev_page:
        st.session_state['_scroll_to_top_pending'] = True
        st.session_state['_scroll_to_top_nonce'] = int(st.session_state.get('_scroll_to_top_nonce', 0)) + 1
        st.session_state.pop('scroll_target', None)
    st.session_state['page'] = target_page


def render_navbar(active_page: str) -> None:
    """Render preserved sticky horizontal navbar with four functional navigation items."""
    with st.container(key='sipadi_navbar'):
        c_brand, c_home, c_pred, c_data, c_eval = st.columns(
            [2.15, 0.68, 1.15, 0.76, 0.96],
            vertical_alignment='center',
            gap='small',
        )

        with c_brand:
            _render_html(
                f"""
                <div class="sipadi-brand">
                    <div class="sipadi-brand-icon">{svg_icon('rice', 22, '#FFFFFF')}</div>
                    <div class="sipadi-brand-text">
                        <p class="sipadi-brand-title">SIPADI Surade</p>
                    </div>
                </div>
                """
            )

        nav_items = [
            (c_home, 'Home', 'nav_home'),
            (c_pred, 'Prediksi Produksi', 'nav_predict'),
            (c_data, 'Dataset', 'nav_dataset'),
            (c_eval, 'Hasil Evaluasi', 'nav_eval'),
        ]
        for col, page_label, btn_key in nav_items:
            with col:
                st.button(
                    page_label,
                    key=btn_key,
                    use_container_width=True,
                    type='primary' if active_page == page_label else 'secondary',
                    on_click=_set_page,
                    args=(page_label,),
                )


def render_section_header(icon_name: str, title: str) -> None:
    """Render clean centered form section heading with minimal icon and no technical badges."""
    _render_html(
        f"""
        <div class="sec-head">
            <span class="sec-icon">{svg_icon(icon_name, 17, '#254D39')}</span>
            <h3 class="sec-title">{title}</h3>
        </div>
        """
    )


def render_footer() -> None:
    """Render minimalist research footer with readable contrast."""
    _render_html(
        f"""
        <footer class="sipadi-footer">
            <div style="display:flex;align-items:center;gap:12px;">
                <div style="width:40px;height:40px;border-radius:11px;background:#E8F0E5;display:flex;align-items:center;justify-content:center;border:1px solid #CFDDC9;">
                    {svg_icon('rice', 20, '#254D39')}
                </div>
                <div style="display:flex;flex-direction:column;gap:3px;">
                    <div style="font-weight:700;color:#203D2D;font-size:0.96rem;line-height:1.25;">SIPADI Surade</div>
                    <div style="font-size:0.84rem;font-weight:400;color:#526659;line-height:1.35;">Sistem Prediksi Produksi Padi Kecamatan Surade</div>
                </div>
            </div>
            <div style="text-align:right;font-size:0.84rem;color:#526659;line-height:1.55;">
                <strong style="color:#203D2D;font-weight:600;">Prototipe Penelitian</strong><br/>
                Universitas Muhammadiyah Sukabumi · 2026
            </div>
        </footer>
        """
    )


# ==============================================================================
# PAGE 1: HOME
# ==============================================================================
def render_home_page(
    train: pd.DataFrame,
    test: pd.DataFrame,
    data: pd.DataFrame,
    hero_image: Path,
) -> None:
    """Render Home page: Hero, Informasi Data Penelitian, Karakteristik Data, and Model Info."""
    # A. Hero Section
    hero_l, hero_r = st.columns([1.15, 1.0], gap='large', vertical_alignment='center')
    with hero_l:
        _render_html(f'<div class="hero-pill">{svg_icon("sprout", 15, "#254D39")} Smart Agriculture · Kecamatan Surade</div>')
        _render_html('<p class="hero-brand-tag">SIPADI Surade</p>')
        _render_html('<h1 class="hero-headline">Memprediksi Panen, Merencanakan Masa Depan.</h1>')
        _render_html('<p class="hero-subheadline">Sistem Prediksi Produksi Padi Kecamatan Surade</p>')
        _render_html(
            '<p class="hero-copy">'
            'SIPADI Surade merupakan aplikasi prediksi produksi padi sawah berbasis machine learning '
            'untuk membantu memperkirakan tingkat produktivitas dan estimasi produksi padi tiap desa di '
            'Kecamatan Surade berdasarkan kondisi wilayah, luas lahan, budidaya, pemupukan, serangan OPT, '
            'serta kondisi cuaca per musim tanam.'
            '</p>'
        )
        cta_col, _ = st.columns([0.85, 1.15])
        with cta_col:
            st.button(
                'Mulai Prediksi',
                type='primary',
                use_container_width=True,
                key='hero_cta_btn',
                on_click=_set_page,
                args=('Prediksi Produksi',),
            )

    with hero_r:
        with st.container(key='home_hero_media'):
            if hero_image.exists():
                st.image(str(hero_image), use_container_width=True)
            else:
                _render_html(
                    f'<div class="glass-card" style="padding:3rem;text-align:center;color:#203D2D;">{svg_icon("rice", 48, "#426B50")}<p>Pertanian Padi Kecamatan Surade</p></div>'
                )
        _render_html(
            f"""
            <div class="hero-caption-strip">
                <span class="hero-mini-tag">{svg_icon('map', 14, '#234635')} 12 Desa / Kelurahan · Surade</span>
                <span class="hero-mini-tag">{svg_icon('rice', 14, '#234635')} Musim Tanam MT1 &amp; MT2</span>
                <span class="hero-mini-tag hero-mini-tag-gold">{svg_icon('sprout', 14, '#234635')} Data 2020–2026</span>
            </div>
            """
        )

    # B. Informasi Data Penelitian (Bento-grid layout, verified from train.csv & test.csv)
    total_obs = len(data)
    n_desa = int(data['nama_desa'].nunique())
    n_musim = int(data['periode_id'].nunique())
    train_obs = len(train)
    test_obs = len(test)
    min_year = int(data['tahun'].min())
    max_year = int(data['tahun'].max())

    _render_html('<h2 class="sub-section-title" style="margin-bottom:14px;">Informasi Data Penelitian</h2>')
    _render_html(
        f"""
        <div class="bento-research">
            <div class="bento-featured">
                <div>
                    <span class="bento-wheat-pill">Dataset Surade</span>
                    <div class="stat-chip-label" style="color:rgba(255,255,255,0.82);margin-bottom:6px;">Total Observasi</div>
                    <div class="stat-chip-val" style="color:#FFFFFF;font-size:2.05rem;">{total_obs}</div>
                </div>
                <div class="stat-chip-note" style="color:rgba(248,247,241,0.88);">Catatan historis terverifikasi</div>
            </div>
            <div class="stat-chip">
                <div class="stat-chip-label">Desa Tercatat</div>
                <div class="stat-chip-val">{n_desa}</div>
                <div class="stat-chip-note">Kecamatan Surade</div>
            </div>
            <div class="stat-chip">
                <div class="stat-chip-label">Musim Tanam</div>
                <div class="stat-chip-val">{n_musim}</div>
                <div class="stat-chip-note">Periode historis</div>
            </div>
            <div class="stat-chip">
                <div class="stat-chip-label">Data Training</div>
                <div class="stat-chip-val">{train_obs}</div>
                <div class="stat-chip-note">Tahun 2020–2024</div>
            </div>
            <div class="stat-chip">
                <div class="stat-chip-label">Data Testing</div>
                <div class="stat-chip-val">{test_obs}</div>
                <div class="stat-chip-note">Tahun 2025–2026</div>
            </div>
            <div class="stat-chip" style="border-color:rgba(218,200,158,0.75);">
                <div class="stat-chip-label">Periode Dataset</div>
                <div class="stat-chip-val" style="font-size:1.38rem;">{min_year}–{max_year}</div>
                <div class="stat-chip-note">Rentang tahun data</div>
            </div>
        </div>
        """
    )

    # C. Karakteristik Data
    _render_html('<h2 class="sub-section-title" style="margin-bottom:12px;">Karakteristik Data</h2>')
    _render_html(
        f"""
        <div class="card-grid-3" style="margin-top:0;margin-bottom:14px;">
            <div class="glass-card">
                <div class="overview-icon-box">{svg_icon('map', 19, '#254D39')}</div>
                <div class="overview-title">Informasi Wilayah dan Periode</div>
                <p class="overview-desc">
                    Mencatat kode desa, nama desa, kecamatan, tahun, serta musim tanam MT1 (Oktober–Maret)
                    dan MT2 (April–September) pada 12 desa di Kecamatan Surade.
                </p>
            </div>
            <div class="glass-card">
                <div class="overview-icon-box">{svg_icon('area', 19, '#254D39')}</div>
                <div class="overview-title">Luas Lahan</div>
                <p class="overview-desc">
                    Mencakup luas tanam, luas panen, dan luas puso dalam satuan hektar untuk mendukung
                    estimasi produksi serta pemeriksaan kesesuaian luas lahan.
                </p>
            </div>
            <div class="glass-card">
                <div class="overview-icon-box">{svg_icon('sprout', 19, '#254D39')}</div>
                <div class="overview-title">Budidaya Pertanian</div>
                <p class="overview-desc">
                    Memuat varietas dominan, jenis pengairan, teknik tanam, kebutuhan tenaga kerja (HOK/ha),
                    serta indeks pertanaman pada setiap musim tanam.
                </p>
            </div>
            <div class="glass-card">
                <div class="overview-icon-box">{svg_icon('fertilizer', 19, '#254D39')}</div>
                <div class="overview-title">Pemupukan</div>
                <p class="overview-desc">
                    Mendokumentasikan dosis pupuk Urea, SP-36, KCl, NPK, dan Organik (kg/ha) sebagai
                    informasi agronomi pendukung pencatatan budidaya.
                </p>
            </div>
            <div class="glass-card">
                <div class="overview-icon-box">{svg_icon('shield', 19, '#254D39')}</div>
                <div class="overview-title">Organisme Pengganggu Tanaman</div>
                <p class="overview-desc">
                    Mencatat luas serangan OPT (ha) dan jenis OPT dominan selama musim tanam sebagai
                    indikator gangguan biologis pada pertanaman padi.
                </p>
            </div>
            <div class="glass-card">
                <div class="overview-icon-box">{svg_icon('cloud', 19, '#254D39')}</div>
                <div class="overview-title">Kondisi Cuaca &amp; Catatan</div>
                <p class="overview-desc">
                    Merekam curah hujan musim (mm), jumlah hari hujan, suhu rata-rata (°C), serta keterangan
                    tambahan lapangan yang relevan dengan musim tanam.
                </p>
            </div>
        </div>
        """
    )
    _render_html(
        '<div class="method-note">'
        'Dari seluruh variabel yang tercatat pada dataset, model produktivitas dilatih menggunakan 10 fitur inti '
        '(Nama Desa, Musim Tanam, Varietas Dominan, Teknik Tanam, Luas Tanam, Tenaga Kerja, Luas Serangan OPT, '
        'Curah Hujan Musim, Jumlah Hari Hujan, dan Suhu Rata-rata), sedangkan variabel lainnya berfungsi untuk '
        'perhitungan produksi, pemeriksaan kesesuaian lahan, atau informasi agronomi tambahan.'
        '</div>'
    )

    # D. Informasi Model Prediksi + 3 Action Buttons
    st.write('')
    with st.container(key='card_home_model'):
        _render_html(
            f"""
            <div style="display:flex;align-items:flex-start;gap:16px;margin-bottom:16px;">
                <div class="overview-icon-box" style="margin-bottom:0;">
                    {svg_icon('model', 21, '#254D39')}
                </div>
                <div>
                    <div class="overview-kicker" style="margin-bottom:4px;">Model Prediksi yang Digunakan</div>
                    <div style="font-size:1.1rem;font-weight:700;color:#203D2D;margin-bottom:8px;line-height:1.3;">
                        Multiple Linear Regression
                    </div>
                    <p class="body-justify" style="margin:0;font-size:0.9rem;line-height:1.7;color:#405548;">
                        Aplikasi ini menggunakan algoritma Multiple Linear Regression untuk mengestimasi produktivitas
                        padi pada skala asli data penelitian, yang selanjutnya digunakan bersama luas tanam untuk menghitung
                        estimasi produksi padi per desa.
                    </p>
                </div>
            </div>
            """
        )
        b1, b2, b3 = st.columns(3, gap='medium')
        with b1:
            st.button(
                'Mulai Prediksi',
                type='primary',
                use_container_width=True,
                key='home_btn_predict',
                on_click=_set_page,
                args=('Prediksi Produksi',),
            )
        with b2:
            st.button(
                'Lihat Dataset',
                type='secondary',
                use_container_width=True,
                key='home_btn_dataset',
                on_click=_set_page,
                args=('Dataset',),
            )
        with b3:
            st.button(
                'Lihat Hasil Evaluasi',
                type='secondary',
                use_container_width=True,
                key='home_btn_eval',
                on_click=_set_page,
                args=('Hasil Evaluasi',),
            )


# ==============================================================================
# PAGE 2: PREDIKSI PRODUKSI (Compact form-first desktop layout)
# ==============================================================================
def render_prediction_page(
    bundle: dict,
    train: pd.DataFrame,
    data: pd.DataFrame,
    villages: list[str],
    village_codes: dict[str, str],
) -> None:
    """Render compact Prediksi Produksi page immediately starting with the form."""
    pending_scroll = st.session_state.pop('scroll_target', None)

    # Compact Header + Form Controls (Muat Contoh Data & Reset Form) in one single row
    h_left, h_load, h_reset = st.columns([2.7, 0.95, 0.85], vertical_alignment='center', gap='small')
    with h_left:
        _render_html(
            '<div style="display:flex;flex-wrap:wrap;align-items:baseline;gap:12px;">'
            '<h1 style="font-size:1.45rem;font-weight:700;color:#203D2D;margin:0;line-height:1.2;">Prediksi Produksi Padi</h1>'
            '<span style="font-size:0.86rem;font-weight:500;color:#426B50;">Model Prediksi: Multiple Linear Regression</span>'
            '</div>'
        )
    with h_load:
        if st.button('Muat Contoh Data', use_container_width=True, key='btn_load_sample'):
            rec = get_default_record(
                data,
                st.session_state['inp_nama_desa'],
                st.session_state['inp_musim_tanam'],
            )
            apply_record_to_state(rec, keep_tahun=True)
            st.toast(f"Data referensi {rec['nama_desa']} ({rec['musim_tanam']}) dimuat.")
            st.rerun()
    with h_reset:
        if st.button('Reset Form', use_container_width=True, key='btn_reset_form'):
            default_desa = 'Surade' if 'Surade' in villages else villages[0]
            rec = get_default_record(data, default_desa, 'MT1')
            apply_record_to_state(rec, keep_tahun=False)
            st.session_state.pop('prediction_output', None)
            st.toast('Formulir dikembalikan ke nilai awal.')
            st.rerun()

    # ROW 1: Informasi Wilayah dan Periode (5 columns in 1 row)
    with st.container(key='sec_wilayah'):
        render_section_header('map', 'Informasi Wilayah dan Periode')
        w1, w2, w3, w4, w5 = st.columns([1.25, 1.0, 0.9, 0.75, 1.2], gap='small')
        with w1:
            st.selectbox(
                'Nama Desa',
                options=villages,
                key='inp_nama_desa',
                on_change=_on_desa_change,
                args=(village_codes, data),
                help='Memilih desa otomatis menyinkronkan Kode Desa dan Kecamatan.',
            )
        with w2:
            st.text_input('Kode Desa', key='inp_kode_desa', help='Kode wilayah administratif desa.')
        with w3:
            st.text_input('Kecamatan', key='inp_kecamatan', help='Kecamatan wilayah pengamatan.')
        with w4:
            st.number_input('Tahun', min_value=2020, max_value=2035, step=1, key='inp_tahun', help='Tahun periode panen.')
        with w5:
            st.selectbox(
                'Musim Tanam',
                options=['MT1', 'MT2'],
                format_func=lambda m: 'MT1 (Okt–Mar)' if m == 'MT1' else 'MT2 (Apr–Sep)',
                key='inp_musim_tanam',
                help='MT1: Oktober–Maret; MT2: April–September.',
            )

    # ROW 2: Luas Lahan (3 cols) + Organisme Pengganggu Tanaman (2 cols) side-by-side
    r2_left, r2_right = st.columns([1.48, 1.0], gap='small')
    with r2_left:
        with st.container(key='sec_lahan'):
            render_section_header('area', 'Luas Lahan')
            b1, b2, b3 = st.columns(3, gap='small')
            with b1:
                st.number_input(
                    'Luas Tanam (ha)',
                    min_value=0.01,
                    step=5.0,
                    format='%.2f',
                    key='inp_luas_tanam_ha',
                    help='Rentang historis data latih: 72,23–889,92 ha. Harus > 0.',
                )
            with b2:
                st.number_input(
                    'Luas Panen (ha)',
                    min_value=0.0,
                    step=5.0,
                    format='%.2f',
                    key='inp_luas_panen_ha',
                    help='Luas area yang dipanen.',
                )
            with b3:
                st.number_input(
                    'Luas Puso (ha)',
                    min_value=0.0,
                    step=0.5,
                    format='%.2f',
                    key='inp_luas_puso_ha',
                    help='Luas area gagal panen (puso).',
                )
            live_land = compute_land_status(
                float(st.session_state['inp_luas_tanam_ha']),
                float(st.session_state['inp_luas_panen_ha']),
                float(st.session_state['inp_luas_puso_ha']),
            )
            _render_html(
                f"<div style='font-size:0.79rem;color:#405548;margin-top:2px;'>"
                f"<strong style='color:#203D2D;'>Kesesuaian Lahan:</strong> "
                f"<span class='status-badge status-{live_land['tone']}' style='padding:2px 9px;font-size:0.75rem;margin-left:4px;'>{live_land['label']}</span>"
                f"</div>"
            )

    with r2_right:
        with st.container(key='sec_opt'):
            render_section_header('shield', 'Organisme Pengganggu Tanaman')
            opt_opts = ['Blas', 'Wereng Batang Cokelat', 'Penggerek Batang', 'Tikus', 'Hawar Daun Bakteri', 'Tidak Ada / Lainnya']
            for val in data['jenis_opt_dominan'].dropna().unique().tolist():
                if val not in opt_opts:
                    opt_opts.insert(0, val)
            e1, e2 = st.columns(2, gap='small')
            with e1:
                st.number_input(
                    'Luas Serangan OPT (ha)',
                    min_value=0.0,
                    step=0.5,
                    format='%.2f',
                    key='inp_luas_serangan_opt_ha',
                    help='Tidak boleh melebihi Luas Tanam. Rentang historis: 2–8 ha.',
                )
            with e2:
                st.selectbox(
                    'Jenis OPT Dominan',
                    options=opt_opts,
                    key='inp_jenis_opt_dominan',
                    help='Jenis hama/penyakit tanaman dominan.',
                )

    # ROW 3: Budidaya Pertanian (5 columns in 1 row)
    with st.container(key='sec_budidaya'):
        render_section_header('sprout', 'Budidaya Pertanian')
        varietas_opts = sorted(set(data['varietas_dominan'].dropna().unique().tolist()) | {'Ciherang', 'Inpari 32', 'Mekongga', 'Lainnya'})
        pengairan_opts = ['Setengah teknis', 'Teknis', 'Sederhana', 'Tadah hujan']
        for val in data['jenis_pengairan'].dropna().unique().tolist():
            if val not in pengairan_opts:
                pengairan_opts.append(val)
        teknik_opts = sorted(set(data['teknik_tanam'].dropna().unique().tolist()) | {'Campuran', 'Jajar legowo'})

        c1, c2, c3, c4, c5 = st.columns(5, gap='small')
        with c1:
            st.selectbox('Varietas Dominan', options=varietas_opts, key='inp_varietas_dominan', help='Varietas padi utama.')
        with c2:
            st.selectbox('Jenis Pengairan', options=pengairan_opts, key='inp_jenis_pengairan', help='Sistem pengairan sawah.')
        with c3:
            st.selectbox('Teknik Tanam', options=teknik_opts, key='inp_teknik_tanam', help='Pola penanaman padi.')
        with c4:
            st.number_input(
                'Tenaga Kerja (HOK/ha)',
                min_value=0.0,
                step=1.0,
                format='%.1f',
                key='inp_tenaga_kerja_hok_ha',
                help='Rentang historis data latih: 120–130 HOK/ha.',
            )
        with c5:
            st.number_input(
                'Indeks Pertanaman (%)',
                min_value=0,
                max_value=400,
                step=50,
                key='inp_indeks_pertanaman',
                help='Nilai historis umum: 100%.',
            )

    # ROW 4: Pemupukan (5 columns in 1 row)
    with st.container(key='sec_pupuk'):
        render_section_header('fertilizer', 'Pemupukan')
        d1, d2, d3, d4, d5 = st.columns(5, gap='small')
        with d1:
            st.number_input('Pupuk Urea (kg/ha)', min_value=0.0, step=10.0, format='%.1f', key='inp_pupuk_urea_kg_ha', help='Rentang historis: 250–275 kg/ha.')
        with d2:
            st.number_input('Pupuk SP-36 (kg/ha)', min_value=0.0, step=10.0, format='%.1f', key='inp_pupuk_sp36_kg_ha', help='Dosis pupuk SP-36.')
        with d3:
            st.number_input('Pupuk KCl (kg/ha)', min_value=0.0, step=10.0, format='%.1f', key='inp_pupuk_kcl_kg_ha', help='Dosis pupuk KCl.')
        with d4:
            st.number_input('Pupuk NPK (kg/ha)', min_value=0.0, step=10.0, format='%.1f', key='inp_pupuk_npk_kg_ha', help='Rentang historis: 250–300 kg/ha.')
        with d5:
            st.number_input('Pupuk Organik (kg/ha)', min_value=0.0, step=50.0, format='%.1f', key='inp_pupuk_organik_kg_ha', help='Nilai historis umum: 1.000 kg/ha.')

    # ROW 5: Kondisi Cuaca (3 cols) + Informasi Tambahan (1 compact input) side-by-side
    r5_left, r5_right = st.columns([1.48, 1.0], gap='small')
    with r5_left:
        with st.container(key='sec_cuaca'):
            render_section_header('cloud', 'Kondisi Cuaca')
            f1, f2, f3 = st.columns(3, gap='small')
            with f1:
                st.number_input(
                    'Curah Hujan (mm)',
                    min_value=0.0,
                    step=10.0,
                    format='%.1f',
                    key='inp_curah_hujan_musim_mm',
                    help='Curah hujan satu musim tanam. Rentang historis Surade: 1.240–1.290 mm.',
                )
            with f2:
                st.number_input(
                    'Hari Hujan (hari)',
                    min_value=0,
                    max_value=184,
                    step=1,
                    key='inp_hari_hujan_musim',
                    help='Maksimal 184 hari per musim. Rentang historis Surade: 47–58 hari.',
                )
            with f3:
                st.number_input(
                    'Suhu Rata-rata (°C)',
                    min_value=10.0,
                    max_value=45.0,
                    step=0.1,
                    format='%.1f',
                    key='inp_suhu_rata_c',
                    help='Suhu rata-rata musim tanam. Rentang historis Surade: 26,0–29,0 °C.',
                )

    with r5_right:
        with st.container(key='sec_catatan'):
            render_section_header('note', 'Informasi Tambahan')
            st.text_input(
                'Keterangan',
                key='inp_keterangan',
                placeholder='Catatan lapangan tambahan (opsional)...',
                help='Informasi pendukung yang tidak memengaruhi prediksi model secara langsung.',
            )

    # Compact Submit Action
    _, act_c, _ = st.columns([1.0, 1.35, 1.0])
    with act_c:
        predict_clicked = st.button(
            'Hitung Prediksi Produksi',
            type='primary',
            use_container_width=True,
            key='btn_submit_predict',
        )

    if predict_clicked:
        with st.spinner('Memvalidasi input dan menghitung estimasi produktivitas serta produksi padi...'):
            seq = int(st.session_state.get('pred_seq', 1))
            record = {
                'id_obs': f'SRD-{len(data) + seq:04d}',
                'kode_desa': str(st.session_state['inp_kode_desa']).strip(),
                'nama_desa': str(st.session_state['inp_nama_desa']).strip(),
                'kecamatan': str(st.session_state['inp_kecamatan']).strip(),
                'tahun': int(st.session_state['inp_tahun']),
                'musim_tanam': str(st.session_state['inp_musim_tanam']).strip(),
                'luas_tanam_ha': float(st.session_state['inp_luas_tanam_ha']),
                'luas_panen_ha': float(st.session_state['inp_luas_panen_ha']),
                'luas_puso_ha': float(st.session_state['inp_luas_puso_ha']),
                'varietas_dominan': str(st.session_state['inp_varietas_dominan']).strip(),
                'jenis_pengairan': str(st.session_state['inp_jenis_pengairan']).strip(),
                'teknik_tanam': str(st.session_state['inp_teknik_tanam']).strip(),
                'tenaga_kerja_hok_ha': float(st.session_state['inp_tenaga_kerja_hok_ha']),
                'indeks_pertanaman': int(st.session_state['inp_indeks_pertanaman']),
                'pupuk_urea_kg_ha': float(st.session_state['inp_pupuk_urea_kg_ha']),
                'pupuk_sp36_kg_ha': float(st.session_state['inp_pupuk_sp36_kg_ha']),
                'pupuk_kcl_kg_ha': float(st.session_state['inp_pupuk_kcl_kg_ha']),
                'pupuk_npk_kg_ha': float(st.session_state['inp_pupuk_npk_kg_ha']),
                'pupuk_organik_kg_ha': float(st.session_state['inp_pupuk_organik_kg_ha']),
                'luas_serangan_opt_ha': float(st.session_state['inp_luas_serangan_opt_ha']),
                'jenis_opt_dominan': str(st.session_state['inp_jenis_opt_dominan']).strip(),
                'curah_hujan_musim_mm': float(st.session_state['inp_curah_hujan_musim_mm']),
                'hari_hujan_musim': int(st.session_state['inp_hari_hujan_musim']),
                'suhu_rata_c': float(st.session_state['inp_suhu_rata_c']),
                'keterangan': str(st.session_state['inp_keterangan']).strip(),
            }
            if not record['kode_desa'] or not record['kecamatan']:
                st.error('Kode Desa dan Kecamatan wajib diisi.')
            else:
                try:
                    res = predict_single(bundle, record)
                    land_status = compute_land_status(
                        record['luas_tanam_ha'],
                        record['luas_panen_ha'],
                        record['luas_puso_ha'],
                    )
                    alerts = warnings_for(bundle, pd.DataFrame([record]), train)
                    st.session_state['prediction_output'] = {
                        'record': record,
                        'result': res,
                        'land_status': land_status,
                        'alerts': alerts,
                        'input_sig': current_input_signature(),
                    }
                    st.session_state['pred_seq'] = seq + 1
                    pending_scroll = 'hasil-prediksi'
                except Exception as exc:
                    st.error(f'Input belum valid: {exc}')

    # ------------------------------------------------------------------
    # PREDICTION RESULTS (Directly beneath form; NO Ringkasan Seluruh Input Pengguna)
    # ------------------------------------------------------------------
    output = st.session_state.get('prediction_output')
    if output:
        rec = output['record']
        res = output['result']
        land_status = output['land_status']
        alerts = output['alerts']
        is_stale = output.get('input_sig') != current_input_signature()

        _render_html('<div id="hasil-prediksi" style="scroll-margin-top:95px;"></div>')
        st.divider()
        _render_html('<h2 class="page-section-title centered" style="margin-bottom:18px;">Hasil Prediksi Produksi Padi</h2>')

        if is_stale:
            _render_html(
                """
                <div class="stale-banner">
                    <strong>Hasil Sebelumnya (Input Telah Diubah):</strong> Nilai pada formulir telah berubah setelah
                    perhitungan terakhir. Tekan <strong>Hitung Prediksi Produksi</strong> untuk memperbarui estimasi.
                </div>
                """
            )

        for msg in alerts:
            st.warning(msg)

        _render_html(
            f"""
            <div class="res-grid-3">
                <div class="res-card res-card-hero" style="justify-content:center;">
                    <div class="res-icon-row">
                        <div class="res-icon-badge" style="background:rgba(230,217,185,0.22);border:1px solid rgba(230,217,185,0.45);">
                            {svg_icon('sprout', 19, '#F8F7F1')}
                        </div>
                    </div>
                    <div class="res-label" style="color:#E8F1E8;">Estimasi Produktivitas Padi</div>
                    <div class="res-value" style="color:#FFFFFF;margin-bottom:0;">{format_id_num(res['produktivitas_ku_ha'], 4)}</div>
                </div>
                <div class="res-card res-card-cream" style="justify-content:center;">
                    <div class="res-icon-row">
                        <div class="res-icon-badge" style="background:rgba(230,217,185,0.58);border:1px solid rgba(206,186,142,0.65);">
                            {svg_icon('rice', 19, '#234635')}
                        </div>
                    </div>
                    <div class="res-label" style="color:#234635;">Estimasi Produksi Padi</div>
                    <div class="res-value" style="color:#203D2D;margin-bottom:0;">{format_id_num(res['produksi_ton'], 2)}</div>
                </div>
                <div class="res-card" style="justify-content:center;">
                    <div class="res-icon-row">
                        <div class="res-icon-badge" style="background:rgba(200,221,195,0.62);border:1px solid rgba(134,169,138,0.48);">
                            {svg_icon('shield', 19, '#234635')}
                        </div>
                    </div>
                    <div class="res-label" style="color:#234635;">Status Kesesuaian Luas Lahan</div>
                    <div style="text-align:center;margin-bottom:8px;">
                        <span class="status-badge status-{land_status['tone']}">{land_status['label']}</span>
                    </div>
                    <div style="text-align:center;font-size:0.84rem;color:#203D2D;font-weight:600;">
                        Desa {html.escape(rec['nama_desa'])} · {rec['tahun']} ({rec['musim_tanam']})
                    </div>
                </div>
            </div>
            """
        )

        # Dynamic Prediction Result Interpretation (directly below result cards, before charts)
        render_prediction_interpretation(rec=rec, res=res, is_stale=is_stale)

        # Compact Supporting Agricultural Charts
        ch_left, ch_right = st.columns(2, gap='medium')
        with ch_left:
            with st.container(key='card_chart_lahan'):
                _render_html('<div class="card-title-center">Luas Lahan dan Serangan OPT</div>')
                lahan_rows = [
                    ('Luas Tanam', float(rec['luas_tanam_ha'])),
                    ('Luas Panen', float(rec['luas_panen_ha'])),
                    ('Serangan OPT', float(rec['luas_serangan_opt_ha'])),
                    ('Luas Puso', float(rec['luas_puso_ha'])),
                ]
                lahan_df = pd.DataFrame([
                    {'Kategori': k, 'Luas': v, 'Label': f'{format_id_num(v, 2)} ha'}
                    for k, v in lahan_rows
                ])
                max_luas = max([v for _, v in lahan_rows] + [1.0])
                chart_lahan = (
                    alt.Chart(lahan_df)
                    .mark_bar(cornerRadiusEnd=8, height=26)
                    .encode(
                        x=alt.X('Luas:Q', title='Luas (ha)', scale=alt.Scale(domain=[0, max_luas * 1.28])),
                        y=alt.Y('Kategori:N', sort=None, title='', axis=alt.Axis(labelLimit=160, labelPadding=8)),
                        color=alt.Color(
                            'Kategori:N',
                            scale=alt.Scale(
                                domain=['Luas Tanam', 'Luas Panen', 'Serangan OPT', 'Luas Puso'],
                                range=['#254D39', '#426B50', '#B67F24', '#A84444'],
                            ),
                            legend=None,
                        ),
                        tooltip=[alt.Tooltip('Kategori:N', title='Komponen'), alt.Tooltip('Label:N', title='Luas')],
                    )
                )
                text_lahan = chart_lahan.mark_text(
                    align='left', dx=7, font='Poppins', fontSize=12, fontWeight=600, color='#203D2D'
                ).encode(text='Label:N')
                combined_lahan = (
                    (chart_lahan + text_lahan)
                    .properties(height=210, padding={'top': 6, 'right': 28, 'bottom': 6, 'left': 6})
                    .configure(font='Poppins', background='transparent')
                    .configure_view(strokeWidth=0, fill='transparent')
                    .configure_axis(
                        labelColor='#203D2D', titleColor='#203D2D',
                        labelFont='Poppins', titleFont='Poppins',
                        labelFontSize=12, titleFontSize=12,
                        gridColor='#E8EFE5', domainColor='#CBD7C6', tickColor='#CBD7C6',
                    )
                )
                st.altair_chart(combined_lahan, use_container_width=True)

        with ch_right:
            with st.container(key='card_chart_pupuk'):
                _render_html('<div class="card-title-center">Profil Penggunaan Pupuk</div>')
                pupuk_rows = [
                    ('Urea', float(rec['pupuk_urea_kg_ha'])),
                    ('SP-36', float(rec['pupuk_sp36_kg_ha'])),
                    ('KCl', float(rec['pupuk_kcl_kg_ha'])),
                    ('NPK', float(rec['pupuk_npk_kg_ha'])),
                    ('Organik', float(rec['pupuk_organik_kg_ha'])),
                ]
                pupuk_df = pd.DataFrame([
                    {'Jenis Pupuk': k, 'Dosis': v, 'Label': format_id_num(v, 0)}
                    for k, v in pupuk_rows
                ])
                max_pupuk = max([v for _, v in pupuk_rows] + [10.0])
                chart_pupuk = (
                    alt.Chart(pupuk_df)
                    .mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8, width=36)
                    .encode(
                        x=alt.X('Jenis Pupuk:N', sort=None, title='Jenis Pupuk', axis=alt.Axis(labelAngle=0, labelPadding=8)),
                        y=alt.Y('Dosis:Q', title='Dosis (kg/ha)', scale=alt.Scale(domain=[0, max_pupuk * 1.24])),
                        color=alt.Color(
                            'Jenis Pupuk:N',
                            scale=alt.Scale(
                                domain=['Urea', 'SP-36', 'KCl', 'NPK', 'Organik'],
                                range=['#254D39', '#426B50', '#5E856B', '#769B81', '#8FB097'],
                            ),
                            legend=None,
                        ),
                        tooltip=[alt.Tooltip('Jenis Pupuk:N', title='Jenis Pupuk'), alt.Tooltip('Label:N', title='Dosis (kg/ha)')],
                    )
                )
                text_pupuk = chart_pupuk.mark_text(
                    dy=-9, font='Poppins', fontSize=12, fontWeight=600, color='#203D2D'
                ).encode(text='Label:N')
                combined_pupuk = (
                    (chart_pupuk + text_pupuk)
                    .properties(height=210, padding={'top': 14, 'right': 12, 'bottom': 6, 'left': 6})
                    .configure(font='Poppins', background='transparent')
                    .configure_view(strokeWidth=0, fill='transparent')
                    .configure_axis(
                        labelColor='#203D2D', titleColor='#203D2D',
                        labelFont='Poppins', titleFont='Poppins',
                        labelFontSize=12, titleFontSize=12,
                        gridColor='#E8EFE5', domainColor='#CBD7C6', tickColor='#CBD7C6',
                    )
                )
                st.altair_chart(combined_pupuk, use_container_width=True)

    if pending_scroll:
        scroll_to_anchor(pending_scroll)


# ==============================================================================
# PAGE 3: DATASET
# ==============================================================================
DATASET_COLUMN_SPEC = [
    ('id_obs', 'ID Observasi', 'text', None),
    ('kelompok_data', 'Kelompok Data', 'badge', None),
    ('kode_desa', 'Kode Desa', 'text', None),
    ('nama_desa', 'Nama Desa', 'text', None),
    ('kecamatan', 'Kecamatan', 'text', None),
    ('tahun', 'Tahun', 'int', None),
    ('musim_tanam', 'Musim Tanam', 'text', None),
    ('periode_tanam', 'Periode Tanam', 'text', None),
    ('luas_tanam_ha', 'Luas Tanam (ha)', 'num', 2),
    ('luas_panen_ha', 'Luas Panen (ha)', 'num', 2),
    ('luas_puso_ha', 'Luas Puso (ha)', 'num', 2),
    ('varietas_dominan', 'Varietas Dominan', 'text', None),
    ('jenis_pengairan', 'Jenis Pengairan', 'text', None),
    ('teknik_tanam', 'Teknik Tanam', 'text', None),
    ('pupuk_urea_kg_ha', 'Pupuk Urea (kg/ha)', 'num', 1),
    ('pupuk_sp36_kg_ha', 'Pupuk SP-36 (kg/ha)', 'num', 1),
    ('pupuk_kcl_kg_ha', 'Pupuk KCl (kg/ha)', 'num', 1),
    ('pupuk_npk_kg_ha', 'Pupuk NPK (kg/ha)', 'num', 1),
    ('pupuk_organik_kg_ha', 'Pupuk Organik (kg/ha)', 'num', 1),
    ('tenaga_kerja_hok_ha', 'Tenaga Kerja (HOK/ha)', 'num', 1),
    ('luas_serangan_opt_ha', 'Luas Serangan OPT (ha)', 'num', 2),
    ('jenis_opt_dominan', 'Jenis OPT Dominan', 'text', None),
    ('curah_hujan_musim_mm', 'Curah Hujan Musim (mm)', 'num', 1),
    ('hari_hujan_musim', 'Jumlah Hari Hujan (hari)', 'int', None),
    ('suhu_rata_c', 'Suhu Rata-rata (°C)', 'num', 1),
    ('indeks_pertanaman', 'Indeks Pertanaman (%)', 'int', None),
    ('produktivitas_asli', 'Produktivitas (Skala Asli)', 'num', 4),
    ('produksi_ton_asli', 'Produksi (Skala Excel)', 'num', 2),
    ('cek_puso', 'Status Kesesuaian Lahan', 'text', None),
]


def _reset_dataset_filters() -> None:
    st.session_state['ds_search_desa'] = ''
    st.session_state['ds_filter_tahun'] = 'Semua'
    st.session_state['ds_filter_musim'] = 'Semua'
    st.session_state['ds_filter_split'] = 'Semua'
    st.session_state['ds_page_num'] = 1


def render_dataset_page(train: pd.DataFrame, test: pd.DataFrame, data: pd.DataFrame) -> None:
    """Render Dataset Penelitian page with verified combined train/test records and filters."""
    _render_html('<h1 class="page-section-title centered" style="font-size:1.85rem;margin-bottom:6px;">Dataset Penelitian</h1>')
    _render_html(
        '<p class="page-section-sub" style="margin-bottom:18px;">'
        'Dataset penelitian gabungan dari data training (2020–2024) dan data testing (2025–2026) untuk 12 desa '
        'di Kecamatan Surade. Seluruh nilai ditampilkan sesuai data bersih penelitian tanpa modifikasi.'
        '</p>'
    )

    # A. Dataset Statistics
    total_obs = len(data)
    n_desa = int(data['nama_desa'].nunique())
    n_musim = int(data['periode_id'].nunique())
    train_obs = len(train)
    test_obs = len(test)

    _render_html(
        f"""
        <div class="stat-grid-5" style="margin-bottom:20px;">
            <div class="stat-chip">
                <div class="stat-chip-label">Total Observasi</div>
                <div class="stat-chip-val">{total_obs}</div>
                <div class="stat-chip-note">Gabungan dataset</div>
            </div>
            <div class="stat-chip">
                <div class="stat-chip-label">Desa Tercatat</div>
                <div class="stat-chip-val">{n_desa}</div>
                <div class="stat-chip-note">Kecamatan Surade</div>
            </div>
            <div class="stat-chip">
                <div class="stat-chip-label">Periode Historis</div>
                <div class="stat-chip-val">{n_musim}</div>
                <div class="stat-chip-note">Musim tanam MT1 &amp; MT2</div>
            </div>
            <div class="stat-chip">
                <div class="stat-chip-label">Data Training</div>
                <div class="stat-chip-val">{train_obs}</div>
                <div class="stat-chip-note">Tahun 2020–2024</div>
            </div>
            <div class="stat-chip">
                <div class="stat-chip-label">Data Testing</div>
                <div class="stat-chip-val">{test_obs}</div>
                <div class="stat-chip-note">Tahun 2025–2026</div>
            </div>
        </div>
        """
    )

    combined = pd.concat(
        [train.assign(kelompok_data='Training'), test.assign(kelompok_data='Testing')],
        ignore_index=True,
    ).sort_values(['periode_id', 'id_obs']).reset_index(drop=True)

    # Initialize filter state cleanly
    st.session_state.setdefault('ds_search_desa', '')
    st.session_state.setdefault('ds_filter_tahun', 'Semua')
    st.session_state.setdefault('ds_filter_musim', 'Semua')
    st.session_state.setdefault('ds_filter_split', 'Semua')
    st.session_state.setdefault('ds_page_size', 12)
    st.session_state.setdefault('ds_page_num', 1)

    # B. Compact Filter Bar
    years_opts = ['Semua'] + [str(y) for y in sorted(combined['tahun'].unique().tolist())]
    with st.container(key='card_ds_filter'):
        fc1, fc2, fc3, fc4, fc5 = st.columns([1.45, 0.85, 0.9, 0.95, 0.85], vertical_alignment='bottom', gap='small')
        with fc1:
            st.text_input('Cari Nama Desa', key='ds_search_desa', placeholder='Ketik nama desa...')
        with fc2:
            st.selectbox('Tahun', options=years_opts, key='ds_filter_tahun')
        with fc3:
            st.selectbox('Musim Tanam', options=['Semua', 'MT1', 'MT2'], key='ds_filter_musim')
        with fc4:
            st.selectbox('Kelompok Data', options=['Semua', 'Training', 'Testing'], key='ds_filter_split')
        with fc5:
            st.button('Reset Filter', key='btn_ds_reset', use_container_width=True, on_click=_reset_dataset_filters)

    # Apply filters (display-only)
    filtered = combined
    q_desa = str(st.session_state['ds_search_desa']).strip().lower()
    if q_desa:
        filtered = filtered[filtered['nama_desa'].str.lower().str.contains(q_desa, na=False)]
    if st.session_state['ds_filter_tahun'] != 'Semua':
        filtered = filtered[filtered['tahun'] == int(st.session_state['ds_filter_tahun'])]
    if st.session_state['ds_filter_musim'] != 'Semua':
        filtered = filtered[filtered['musim_tanam'] == st.session_state['ds_filter_musim']]
    if st.session_state['ds_filter_split'] != 'Semua':
        filtered = filtered[filtered['kelompok_data'] == st.session_state['ds_filter_split']]

    # Pagination controls
    total_filtered = len(filtered)
    page_size = int(st.session_state['ds_page_size'])
    total_pages = max(1, math.ceil(total_filtered / page_size))
    if st.session_state['ds_page_num'] > total_pages:
        st.session_state['ds_page_num'] = total_pages
    if st.session_state['ds_page_num'] < 1:
        st.session_state['ds_page_num'] = 1

    st.write('')
    pg1, pg2, pg3, pg4 = st.columns([1.9, 0.9, 0.8, 0.9], vertical_alignment='center', gap='small')
    with pg1:
        _render_html(
            f"<div style='font-size:0.86rem;color:#405548;'>"
            f"Menampilkan <strong style='color:#203D2D;'>{total_filtered}</strong> dari "
            f"<strong style='color:#203D2D;'>{total_obs}</strong> observasi · "
            f"Halaman <strong style='color:#203D2D;'>{st.session_state['ds_page_num']}</strong> dari {total_pages}"
            f"</div>"
        )
    with pg2:
        st.selectbox(
            'Baris per halaman',
            options=[12, 24, 48, 168],
            key='ds_page_size',
            label_visibility='collapsed',
            format_func=lambda n: f'{n} baris / halaman',
        )
    with pg3:
        if st.button('← Sebelumnya', key='ds_prev', use_container_width=True, disabled=st.session_state['ds_page_num'] <= 1):
            st.session_state['ds_page_num'] -= 1
            st.rerun()
    with pg4:
        if st.button('Berikutnya →', key='ds_next', use_container_width=True, disabled=st.session_state['ds_page_num'] >= total_pages):
            st.session_state['ds_page_num'] += 1
            st.rerun()

    # C. Clean Horizontally Scrollable Poppins HTML Dataset Table
    if total_filtered == 0:
        st.info('Tidak ada data yang cocok dengan kriteria filter saat ini.')
    else:
        start_idx = (st.session_state['ds_page_num'] - 1) * int(st.session_state['ds_page_size'])
        end_idx = start_idx + int(st.session_state['ds_page_size'])
        page_df = filtered.iloc[start_idx:end_idx]

        headers_html = ''
        for _, label, kind, _ in DATASET_COLUMN_SPEC:
            cls = ' class="num-col"' if kind in ('num', 'int') else ''
            headers_html += f'<th{cls}>{html.escape(label)}</th>'

        body_rows = []
        for _, row in page_df.iterrows():
            cells = []
            for col_name, _, kind, dec in DATASET_COLUMN_SPEC:
                val = row[col_name]
                if kind == 'badge':
                    pill_cls = 'split-train' if val == 'Training' else 'split-test'
                    cells.append(f'<td><span class="split-pill {pill_cls}">{html.escape(str(val))}</span></td>')
                elif kind == 'num':
                    cells.append(f'<td class="num-col">{format_id_num(float(val), dec)}</td>')
                elif kind == 'int':
                    cells.append(f'<td class="num-col">{int(val)}</td>')
                else:
                    text_val = '—' if pd.isna(val) or str(val).strip() == '' else str(val)
                    cells.append(f'<td>{html.escape(text_val)}</td>')
            body_rows.append(f'<tr>{"".join(cells)}</tr>')

        _render_html(
            f'<div class="dataset-table-wrap">'
            f'<table class="dataset-table">'
            f'<thead><tr>{headers_html}</tr></thead>'
            f'<tbody>{"".join(body_rows)}</tbody>'
            f'</table>'
            f'</div>'
        )

        # Export authorized research dataset with clean human-readable headers
        export_cols = [c[0] for c in DATASET_COLUMN_SPEC]
        export_rename = {c[0]: c[1] for c in DATASET_COLUMN_SPEC}
        export_frame = filtered[export_cols].rename(columns=export_rename)
        st.write('')
        st.download_button(
            'Unduh Dataset (.csv)',
            data=export_frame.to_csv(index=False).encode('utf-8-sig'),
            file_name='dataset_sipadi_surade.csv',
            mime='text/csv',
            key='btn_download_dataset',
        )


# ==============================================================================
# PAGE 4: HASIL EVALUASI
# ==============================================================================
def render_evaluation_page(
    validation_df: pd.DataFrame,
    eval_test_df: pd.DataFrame,
) -> None:
    """Render Hasil Evaluasi page strictly from research files (no public Baseline row)."""
    # A. Model Information
    _render_html('<h1 class="page-section-title centered" style="font-size:1.9rem;margin-bottom:6px;">Hasil Evaluasi Model</h1>')
    _render_html('<p class="sub-section-tag" style="margin-bottom:20px;">Validasi Pemilihan Algoritma &amp; Pengujian Akhir Produktivitas Padi</p>')

    overview_items = [
        ('Model Terpilih', 'Multiple Linear Regression', 'Dipilih dari tahap validasi penelitian berdasarkan kesalahan terendah.'),
        ('Jenis Machine Learning', 'Supervised Learning', 'Dilatih menggunakan data historis berlabel produktivitas padi.'),
        ('Jenis Prediksi', 'Regresi', 'Memprediksi nilai numerik kontinu untuk produktivitas tiap desa.'),
        ('Target Prediksi', 'Produktivitas Padi', 'Digunakan bersama luas tanam untuk menghitung estimasi produksi.'),
    ]
    ov_cards = ''.join(
        f'<div class="glass-card" style="padding:20px 22px;">'
        f'<div class="overview-kicker">{lbl}</div>'
        f'<div class="overview-title" style="font-size:1rem;">{val}</div>'
        f'<p class="overview-desc" style="font-size:0.84rem;">{note}</p>'
        f'</div>'
        for lbl, val, note in overview_items
    )
    _render_html(f'<div class="card-grid-4">{ov_cards}</div>')

    # B. Tabel Perbandingan Model (3 candidate models only — NO public Baseline)
    _render_html('<h2 class="sub-section-title">Tabel Perbandingan Model</h2>')
    _render_html('<p class="sub-section-tag">Hasil Tahap Validasi · Data Training 2020–2024</p>')

    name_map = {
        'Linear Regression': 'Multiple Linear Regression',
        'Random Forest': 'Random Forest Regression',
        'SVR': 'Support Vector Regression',
    }
    desired_order = ['Linear Regression', 'Random Forest', 'SVR']
    val_lookup = validation_df.set_index('Model')
    lr_val_rmse = format_id_num(float(val_lookup.loc['Linear Regression', 'RMSE']), 4)

    rows_html = ''
    for raw_name in desired_order:
        row = val_lookup.loc[raw_name]
        display_name = name_map[raw_name]
        is_selected = raw_name == 'Linear Regression'
        row_cls = 'row-selected' if is_selected else ''
        tag = '<span class="model-tag">Model Terpilih</span>' if is_selected else ''
        rows_html += (
            f'<tr class="{row_cls}">'
            f'<td>{display_name}{tag}</td>'
            f'<td class="num-col">{format_id_num(float(row["MAE"]), 4)}</td>'
            f'<td class="num-col">{format_id_num(float(row["MSE"]), 4)}</td>'
            f'<td class="num-col">{format_id_num(float(row["RMSE"]), 4)}</td>'
            f'<td class="num-col">{format_id_num(float(row["R2"]), 4)}</td>'
            f'</tr>'
        )

    _render_html(
        f"""
        <div class="eval-table-wrap">
            <table class="eval-table">
                <thead>
                    <tr>
                        <th>Nama Model</th>
                        <th class="num-col">MAE</th>
                        <th class="num-col">MSE</th>
                        <th class="num-col">RMSE</th>
                        <th class="num-col">R² Score</th>
                    </tr>
                </thead>
                <tbody>
                    {rows_html}
                </tbody>
            </table>
        </div>
        """
    )

    st.write('')

    # C. Explanation of Model Selection
    _render_html(
        f"""
        <div class="glass-card" style="padding:24px 28px;">
            <h3 class="card-title-center" style="font-size:1.12rem;font-weight:700;margin-bottom:14px;">
                Mengapa Linear Regression Dipilih?
            </h3>
            <p class="body-justify" style="margin:0 0 12px 0;font-size:0.92rem;color:#405548;line-height:1.72;">
                Berdasarkan hasil perbandingan ketiga algoritma pada tahap validasi, Multiple Linear Regression dipilih
                karena menghasilkan nilai MAE, MSE, dan RMSE terendah serta nilai R² tertinggi.
            </p>
            <p class="body-justify" style="margin:0;font-size:0.92rem;color:#405548;line-height:1.72;">
                Linear Regression memperoleh nilai RMSE sebesar <strong style="color:#203D2D;">{lr_val_rmse}</strong>,
                yang menunjukkan kesalahan prediksi lebih rendah dibandingkan Random Forest Regression dan Support Vector Regression.
            </p>
        </div>
        """
    )

    # D. Final Testing Results (4 Metric Cards — separated from validation)
    _render_html('<h2 class="sub-section-title">Hasil Testing Model Terpilih</h2>')
    _render_html('<p class="sub-section-tag">Pengujian Akhir · Data Testing 2025–2026 (48 Observasi)</p>')

    test_row = eval_test_df.iloc[0]
    mae_val = format_id_num(float(test_row['MAE']), 4)
    mse_val = format_id_num(float(test_row['MSE']), 4)
    rmse_val = format_id_num(float(test_row['RMSE']), 4)
    r2_val = format_id_num(float(test_row['R2']), 4)

    _render_html(
        f"""
        <div class="metric-grid-4">
            <div class="stat-chip">
                <div class="stat-chip-label">MAE</div>
                <div class="stat-chip-val">{mae_val}</div>
                <div class="stat-chip-note">Data Testing · Skala Asli</div>
            </div>
            <div class="stat-chip">
                <div class="stat-chip-label">MSE</div>
                <div class="stat-chip-val">{mse_val}</div>
                <div class="stat-chip-note">Data Testing · Skala Asli</div>
            </div>
            <div class="stat-chip">
                <div class="stat-chip-label">RMSE</div>
                <div class="stat-chip-val">{rmse_val}</div>
                <div class="stat-chip-note">Data Testing · Skala Asli</div>
            </div>
            <div class="stat-chip" style="border-color:rgba(218,200,158,0.82);background:linear-gradient(135deg,rgba(255,255,255,0.78) 0%,rgba(230,217,185,0.34) 100%);">
                <div class="stat-chip-label">R² Score</div>
                <div class="stat-chip-val" style="color:#234635;">{r2_val}</div>
                <div class="stat-chip-note">Coefficient of Determination</div>
            </div>
        </div>
        """
    )

    # E. Interpretation
    _render_html('<h2 class="sub-section-title" style="margin-bottom:16px;">Interpretasi Metrik Evaluasi</h2>')
    _render_html(
        """
        <div class="card-grid-2">
            <div class="glass-card">
                <div class="overview-title">MAE — Mean Absolute Error</div>
                <p class="overview-desc">
                    Semakin mendekati nol, semakin kecil rata-rata kesalahan absolut prediksi terhadap nilai aktual produktivitas.
                </p>
            </div>
            <div class="glass-card">
                <div class="overview-title">MSE — Mean Squared Error</div>
                <p class="overview-desc">
                    Semakin mendekati nol, semakin kecil rata-rata kuadrat kesalahan prediksi pada data pengujian.
                </p>
            </div>
            <div class="glass-card">
                <div class="overview-title">RMSE — Root Mean Squared Error</div>
                <p class="overview-desc">
                    Semakin mendekati nol, semakin kecil kesalahan prediksi model berdasarkan metrik RMSE.
                </p>
            </div>
            <div class="glass-card">
                <div class="overview-title">R² Score — Coefficient of Determination</div>
                <p class="overview-desc">
                    Semakin mendekati satu, semakin baik kemampuan model dalam menjelaskan variasi data target.
                </p>
            </div>
        </div>
        """
    )

    _render_html(
        f"""
        <div class="glass-card" style="background:linear-gradient(135deg,rgba(255,255,255,0.78) 0%,rgba(230,217,185,0.32) 100%);padding:22px 28px;">
            <h3 class="card-title-center" style="font-size:1.08rem;font-weight:700;margin-bottom:12px;">Kesimpulan Evaluasi</h3>
            <p class="body-justify" style="margin:0 0 12px 0;font-size:0.92rem;color:#405548;line-height:1.72;">
                Semakin mendekati nol nilai MAE, MSE, dan RMSE, semakin kecil kesalahan prediksi model.
                Sementara itu, nilai R² yang semakin mendekati satu menunjukkan kemampuan model yang lebih baik
                dalam menjelaskan variasi data.
            </p>
            <ul style="margin:0;padding-left:20px;color:#405548;font-size:0.88rem;line-height:1.7;">
                <li style="text-align:justify;text-justify:inter-word;margin-bottom:6px;">Nilai R² sebesar <strong style="color:#203D2D;">{r2_val}</strong> bukan merupakan persentase akurasi, melainkan menunjukkan bahwa model mampu menjelaskan sekitar <strong style="color:#203D2D;">85,73%</strong> variasi produktivitas padi pada data pengujian.</li>
                <li style="text-align:justify;text-justify:inter-word;">Seluruh metrik di atas mengevaluasi prediksi <strong style="color:#203D2D;">produktivitas padi</strong> pada skala data asli penelitian, bukan evaluasi langsung terhadap total produksi padi.</li>
            </ul>
        </div>
        """
    )
