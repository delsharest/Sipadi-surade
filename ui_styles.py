"""Phase 04.1 CSS — Active Motion Design, Animated Agricultural Elements & Organic Glassmorphism."""

from urllib.parse import quote
import streamlit as st

from engine import ROOT


def _load_svg_data_uri(filename: str) -> str:
    """Load a local SVG file from assets/ as a CSS data URI (zero inline SVG in Markdown)."""
    svg_path = ROOT / 'assets' / filename
    if not svg_path.exists():
        return ''
    svg_text = svg_path.read_text(encoding='utf-8').strip()
    return f'data:image/svg+xml,{quote(svg_text)}'


MOTION_STAGE_HTML = (
    '<div class="sipadi-motion-stage" aria-hidden="true">'
    '<div class="sipadi-blob sipadi-blob-1"></div>'
    '<div class="sipadi-blob sipadi-blob-2"></div>'
    '<div class="sipadi-blob sipadi-blob-3"></div>'
    '<div class="sipadi-blob sipadi-blob-4"></div>'
    '<div class="sipadi-contour-layer"></div>'
    '<div class="sipadi-botanical sipadi-stalk-left"></div>'
    '<div class="sipadi-botanical sipadi-stalk-right"></div>'
    '<div class="sipadi-botanical sipadi-leaf-1"></div>'
    '<div class="sipadi-botanical sipadi-leaf-2"></div>'
    '<div class="sipadi-botanical sipadi-leaf-3"></div>'
    '</div>'
)


def _build_phase04_1_css() -> str:
    contour_uri = _load_svg_data_uri('contour_waves.svg')
    stalk_uri = _load_svg_data_uri('rice_stalk.svg')
    leaf_uri = _load_svg_data_uri('rice_leaf.svg')

    contour_bg = f'background-image: url("{contour_uri}");' if contour_uri else ''
    stalk_bg = f'background-image: url("{stalk_uri}");' if stalk_uri else ''
    leaf_bg = f'background-image: url("{leaf_uri}");' if leaf_uri else ''

    return f"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Poppins:wght@400;500;600;700&display=swap');

:root {{
    --forest-deep: #234635;
    --primary-green: #426B50;
    --sage-green: #86A98A;
    --soft-mint: #C8DDC3;
    --wheat-gold: #E6D9B9;
    --warm-ivory: #F8F7F1;
    --primary-text: #203D2D;
    --body-text: #405548;
    --secondary-text: #526659;
    --glass-solid-fallback: #FFFFFF;
    --glass-surface: rgba(255, 255, 255, 0.62);
    --glass-surface-strong: rgba(255, 255, 255, 0.84);
    --glass-surface-table: rgba(255, 255, 255, 0.90);
    --glass-border: rgba(255, 255, 255, 0.78);
    --glass-border-subtle: rgba(134, 169, 138, 0.30);
    --glass-shadow: 0 8px 28px rgba(35, 70, 53, 0.06), 0 1px 3px rgba(35, 70, 53, 0.04);
    --glass-shadow-hover: 0 16px 36px rgba(35, 70, 53, 0.11), 0 3px 8px rgba(35, 70, 53, 0.05);
}}

/* ==========================================================================
   1. CONTINUOUSLY MOVING GRADIENT BACKGROUND (!important beats Emotion bg)
   - isolation: isolate puts .sipadi-motion-stage (z-index: -1) strictly ABOVE
     .stApp's moving gradient and strictly BELOW all interactive page content.
   - Never override position or overflow on [data-testid="stAppViewContainer"]
   ========================================================================== */
[data-testid="stApp"].stApp {{
    font-family: 'Poppins', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: var(--primary-text);
    isolation: isolate;
    background-color: #F4F5EC !important;
    background-image: linear-gradient(
        125deg,
        #F8F7F1 0%,
        #D9E9D4 24%,
        #EFE3C5 48%,
        #C8DDC3 72%,
        #F6F2E4 100%
    ) !important;
    background-size: 300% 300% !important;
    animation: sipadiGradientFlow 22s ease-in-out infinite !important;
}}

@keyframes sipadiGradientFlow {{
    0% {{ background-position: 0% 45%; }}
    50% {{ background-position: 100% 55%; }}
    100% {{ background-position: 0% 45%; }}
}}

/* Preserve native Streamlit scrolling with transparent viewport layers */
[data-testid="stAppViewContainer"] {{
    background: transparent !important;
}}

section[data-testid="stMain"] {{
    overflow-y: auto !important;
    overflow-x: hidden !important;
    scrollbar-gutter: stable;
    scroll-behavior: smooth;
    -webkit-overflow-scrolling: touch;
    background: transparent !important;
}}

/* ==========================================================================
   2. ACTIVE MOTION STAGE (Fixed, non-blocking, zero vertical flow footprint)
   ========================================================================== */
[data-testid="stElementContainer"]:has(.sipadi-motion-stage) {{
    position: fixed !important;
    inset: 0 !important;
    width: 100vw !important;
    height: 100vh !important;
    z-index: -1 !important;
    pointer-events: none !important;
    overflow: hidden !important;
    margin: 0 !important;
    padding: 0 !important;
}}

.sipadi-motion-stage {{
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100vh;
    z-index: -1;
    pointer-events: none;
    overflow: hidden;
}}

/* 4 Animated Organic Blobs (drift + rotate + scale + organic border-radius morph) */
.sipadi-blob {{
    position: absolute;
    pointer-events: none;
    filter: blur(44px);
    will-change: transform, border-radius;
}}

.sipadi-blob-1 {{
    width: 440px;
    height: 400px;
    top: -80px;
    left: -70px;
    background: radial-gradient(circle at 40% 40%, rgba(134, 169, 138, 0.50) 0%, rgba(200, 221, 195, 0.34) 55%, rgba(200, 221, 195, 0) 76%);
    border-radius: 44% 56% 62% 38% / 48% 38% 62% 52%;
    animation: sipadiBlobOne 21s ease-in-out infinite;
    animation-delay: -3s;
}}

.sipadi-blob-2 {{
    width: 480px;
    height: 440px;
    top: 12%;
    right: -110px;
    background: radial-gradient(circle at 50% 45%, rgba(230, 217, 185, 0.72) 0%, rgba(230, 217, 185, 0.34) 52%, rgba(230, 217, 185, 0) 76%);
    border-radius: 58% 42% 38% 62% / 44% 58% 42% 56%;
    animation: sipadiBlobTwo 25s ease-in-out infinite;
    animation-delay: -9s;
}}

.sipadi-blob-3 {{
    width: 430px;
    height: 390px;
    bottom: -100px;
    left: 22%;
    background: radial-gradient(circle at 50% 50%, rgba(200, 221, 195, 0.62) 0%, rgba(134, 169, 138, 0.28) 56%, rgba(200, 221, 195, 0) 78%);
    border-radius: 52% 48% 44% 56% / 58% 42% 58% 42%;
    animation: sipadiBlobThree 28s ease-in-out infinite;
    animation-delay: -14s;
}}

.sipadi-blob-4 {{
    width: 370px;
    height: 360px;
    bottom: 10%;
    right: 12%;
    background: radial-gradient(circle at 45% 45%, rgba(164, 194, 158, 0.44) 0%, rgba(230, 217, 185, 0.36) 54%, rgba(230, 217, 185, 0) 78%);
    border-radius: 40% 60% 54% 46% / 52% 46% 54% 48%;
    animation: sipadiBlobFour 24s ease-in-out infinite;
    animation-delay: -7s;
}}

@keyframes sipadiBlobOne {{
    0%, 100% {{
        transform: translate3d(0px, 0px, 0) rotate(0deg) scale(1);
        border-radius: 44% 56% 62% 38% / 48% 38% 62% 52%;
    }}
    33% {{
        transform: translate3d(115px, 68px, 0) rotate(14deg) scale(1.08);
        border-radius: 60% 40% 44% 56% / 38% 62% 38% 62%;
    }}
    66% {{
        transform: translate3d(48px, 130px, 0) rotate(-10deg) scale(0.95);
        border-radius: 48% 52% 58% 42% / 58% 44% 56% 42%;
    }}
}}

@keyframes sipadiBlobTwo {{
    0%, 100% {{
        transform: translate3d(0px, 0px, 0) rotate(0deg) scale(1);
        border-radius: 58% 42% 38% 62% / 44% 58% 42% 56%;
    }}
    40% {{
        transform: translate3d(-125px, 85px, 0) rotate(-16deg) scale(1.07);
        border-radius: 42% 58% 56% 44% / 56% 40% 60% 44%;
    }}
    75% {{
        transform: translate3d(-60px, -45px, 0) rotate(12deg) scale(0.96);
        border-radius: 52% 48% 42% 58% / 48% 54% 46% 52%;
    }}
}}

@keyframes sipadiBlobThree {{
    0%, 100% {{
        transform: translate3d(0px, 0px, 0) rotate(0deg) scale(1);
        border-radius: 52% 48% 44% 56% / 58% 42% 58% 42%;
    }}
    50% {{
        transform: translate3d(135px, -85px, 0) rotate(18deg) scale(1.09);
        border-radius: 38% 62% 56% 44% / 42% 58% 42% 58%;
    }}
}}

@keyframes sipadiBlobFour {{
    0%, 100% {{
        transform: translate3d(0px, 0px, 0) rotate(0deg) scale(1);
        border-radius: 40% 60% 54% 46% / 52% 46% 54% 48%;
    }}
    50% {{
        transform: translate3d(-110px, -95px, 0) rotate(-18deg) scale(1.08);
        border-radius: 58% 42% 46% 54% / 40% 60% 40% 60%;
    }}
}}

/* Moving Agricultural Terraced Contour Lines */
.sipadi-contour-layer {{
    position: absolute;
    inset: -24px 0;
    pointer-events: none;
    {contour_bg}
    background-repeat: repeat-x;
    background-size: 1440px 420px;
    background-position: 0 58%;
    opacity: 0.42;
    will-change: background-position, transform;
    animation: sipadiContourGlide 28s linear infinite, sipadiContourFloat 14s ease-in-out infinite;
}}

@keyframes sipadiContourGlide {{
    0% {{ background-position: 0px 58%; }}
    100% {{ background-position: 1440px 58%; }}
}}

@keyframes sipadiContourFloat {{
    0%, 100% {{ transform: translate3d(0, 0px, 0); }}
    50% {{ transform: translate3d(0, 14px, 0); }}
}}

/* Floating Agricultural Botanical Elements (outer edges, staggered motion) */
.sipadi-botanical {{
    position: absolute;
    pointer-events: none;
    background-repeat: no-repeat;
    background-size: contain;
    background-position: center;
    will-change: transform;
}}

.sipadi-stalk-left {{
    width: 175px;
    height: 270px;
    bottom: -14px;
    left: -8px;
    {stalk_bg}
    opacity: 0.28;
    transform-origin: bottom left;
    animation: sipadiStalkSwayLeft 12s ease-in-out infinite;
    animation-delay: -2s;
}}

.sipadi-stalk-right {{
    width: 165px;
    height: 255px;
    top: 115px;
    right: -12px;
    {stalk_bg}
    opacity: 0.24;
    transform-origin: bottom right;
    animation: sipadiStalkSwayRight 15s ease-in-out infinite;
    animation-delay: -6s;
}}

.sipadi-leaf-1 {{
    width: 78px;
    height: 78px;
    top: 22%;
    left: 1.5%;
    {leaf_bg}
    opacity: 0.30;
    animation: sipadiLeafDriftA 14s ease-in-out infinite;
    animation-delay: -4s;
}}

.sipadi-leaf-2 {{
    width: 86px;
    height: 86px;
    bottom: 14%;
    right: 2%;
    {leaf_bg}
    opacity: 0.28;
    animation: sipadiLeafDriftB 17s ease-in-out infinite;
    animation-delay: -9s;
}}

.sipadi-leaf-3 {{
    width: 62px;
    height: 62px;
    top: 56%;
    left: 2.2%;
    {leaf_bg}
    opacity: 0.24;
    animation: sipadiLeafDriftC 16s ease-in-out infinite;
    animation-delay: -11s;
}}

@keyframes sipadiStalkSwayLeft {{
    0%, 100% {{ transform: translate3d(0px, 0px, 0) rotate(0deg); }}
    50% {{ transform: translate3d(8px, -10px, 0) rotate(4.5deg); }}
}}

@keyframes sipadiStalkSwayRight {{
    0%, 100% {{ transform: scaleX(-1) translate3d(0px, 0px, 0) rotate(0deg); }}
    50% {{ transform: scaleX(-1) translate3d(10px, -12px, 0) rotate(5deg); }}
}}

@keyframes sipadiLeafDriftA {{
    0%, 100% {{ transform: translate3d(0px, 0px, 0) rotate(-6deg); }}
    35% {{ transform: translate3d(18px, -22px, 0) rotate(8deg); }}
    70% {{ transform: translate3d(-10px, -10px, 0) rotate(-2deg); }}
}}

@keyframes sipadiLeafDriftB {{
    0%, 100% {{ transform: translate3d(0px, 0px, 0) rotate(12deg); }}
    40% {{ transform: translate3d(-22px, -26px, 0) rotate(-6deg); }}
    75% {{ transform: translate3d(8px, -12px, 0) rotate(6deg); }}
}}

@keyframes sipadiLeafDriftC {{
    0%, 100% {{ transform: translate3d(0px, 0px, 0) rotate(4deg); }}
    50% {{ transform: translate3d(20px, 18px, 0) rotate(-12deg); }}
}}

/* ==========================================================================
   3. CONSISTENT WIDTH, TYPOGRAPHY & CHROME
   ========================================================================== */
[data-testid="stMainBlockContainer"] {{
    width: 100% !important;
    max-width: 1280px !important;
    margin-left: auto !important;
    margin-right: auto !important;
    box-sizing: border-box !important;
    padding-top: 2rem !important;
    padding-bottom: 3.5rem !important;
    padding-left: clamp(1rem, 3vw, 2.5rem) !important;
    padding-right: clamp(1rem, 3vw, 2.5rem) !important;
}}

[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlockBorderWrapper"] {{
    width: 100% !important;
}}

.stApp p,
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stApp li,
.stApp label,
.stApp input,
.stApp textarea,
.stApp button,
.stApp td,
.stApp th,
.stApp caption,
[data-baseweb="select"],
[data-baseweb="popover"],
[data-baseweb="menu"],
[data-baseweb="menu"] li,
[role="listbox"],
[role="option"],
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p,
[data-testid="stAlert"] p,
[data-testid="stToast"] {{
    font-family: 'Poppins', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
}}

section[data-testid="stSidebar"],
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="stDecoration"] {{
    display: none !important;
}}

header[data-testid="stHeader"] {{
    background: transparent !important;
    pointer-events: none;
}}

[data-testid="stToolbar"] {{
    pointer-events: auto;
    opacity: 0.6;
}}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {{
    color: var(--secondary-text) !important;
    opacity: 1 !important;
    font-size: 0.85rem !important;
    line-height: 1.62 !important;
}}

/* ==========================================================================
   4. HORIZONTAL GLASSMORPHISM NAVBAR (Preserved layout & contrast)
   ========================================================================== */
[data-testid="stVerticalBlockBorderWrapper"]:has(> .st-key-sipadi_navbar) {{
    position: sticky;
    top: 0.5rem;
    z-index: 99;
    width: 100%;
    margin-bottom: 1.5rem;
}}

.st-key-sipadi_navbar {{
    width: 100%;
    background: rgba(255, 255, 255, 0.86);
    border: 1px solid var(--glass-border-subtle);
    border-radius: 18px;
    box-shadow: 0 8px 28px rgba(35, 70, 53, 0.08), inset 0 1px 0 rgba(255, 255, 255, 0.9);
    padding: 16px 24px;
    box-sizing: border-box;
    transition: box-shadow 220ms ease, background-color 220ms ease;
}}

@supports ((backdrop-filter: blur(16px)) or (-webkit-backdrop-filter: blur(16px))) {{
    .st-key-sipadi_navbar {{
        background: rgba(255, 255, 255, 0.68);
        backdrop-filter: blur(18px) saturate(150%);
        -webkit-backdrop-filter: blur(18px) saturate(150%);
        border: 1px solid rgba(255, 255, 255, 0.82);
    }}
}}

.st-key-sipadi_navbar [data-testid="stHorizontalBlock"] {{
    align-items: center;
}}

.st-key-sipadi_navbar [data-testid="stMarkdownContainer"] {{
    margin: 0 !important;
}}

.sipadi-brand {{
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 2px 0;
}}

.sipadi-brand-icon {{
    width: 42px;
    height: 42px;
    border-radius: 12px;
    background: linear-gradient(135deg, #234635 0%, #426B50 100%);
    box-shadow: 0 4px 12px rgba(35, 70, 53, 0.22);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    transition: transform 220ms ease;
}}

.sipadi-brand:hover .sipadi-brand-icon {{
    transform: translateY(-2px) rotate(-4deg);
}}

.sipadi-brand-text {{
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 5px;
}}

.sipadi-brand-title {{
    font-size: 18px;
    font-weight: 700;
    color: var(--primary-text);
    line-height: 1.2;
    letter-spacing: -0.01em;
    margin: 0 !important;
}}

.sipadi-brand-sub {{
    font-size: 13px;
    font-weight: 500;
    color: var(--secondary-text);
    line-height: 1.25;
    margin: 0 !important;
}}

.st-key-sipadi_navbar .stButton > button {{
    font-family: 'Poppins', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    background-image: none !important;
    border-radius: 11px !important;
    height: 40px !important;
    min-height: 40px !important;
    padding: 0.42rem 0.72rem !important;
    font-size: 0.86rem !important;
    line-height: 1.2 !important;
    white-space: nowrap !important;
    transition: background-color 200ms ease, color 200ms ease, border-color 200ms ease, box-shadow 200ms ease, transform 200ms ease !important;
}}

.st-key-sipadi_navbar .stButton > button[kind="secondary"],
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-secondary"] {{
    background: transparent !important;
    color: #254D39 !important;
    border: 1px solid transparent !important;
    font-weight: 500 !important;
    box-shadow: none !important;
}}

.st-key-sipadi_navbar .stButton > button[kind="secondary"] p,
.st-key-sipadi_navbar .stButton > button[kind="secondary"] span,
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-secondary"] p,
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-secondary"] span {{
    color: #254D39 !important;
    font-weight: 500 !important;
}}

.st-key-sipadi_navbar .stButton > button[kind="secondary"]:hover,
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-secondary"]:hover {{
    background: #E3EBDD !important;
    color: #254D39 !important;
    border-color: transparent !important;
    transform: translateY(-1px);
}}

.st-key-sipadi_navbar .stButton > button[kind="secondary"]:hover p,
.st-key-sipadi_navbar .stButton > button[kind="secondary"]:hover span,
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-secondary"]:hover p,
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-secondary"]:hover span {{
    color: #254D39 !important;
}}

.st-key-sipadi_navbar .stButton > button[kind="secondary"]:focus,
.st-key-sipadi_navbar .stButton > button[kind="secondary"]:focus-visible,
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-secondary"]:focus,
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-secondary"]:focus-visible {{
    background: #E3EBDD !important;
    color: #254D39 !important;
    box-shadow: 0 0 0 3px rgba(37, 77, 57, 0.22) !important;
    outline: none !important;
}}

.st-key-sipadi_navbar .stButton > button[kind="primary"],
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-primary"] {{
    background: #254D39 !important;
    color: #FFFFFF !important;
    border: 1px solid #254D39 !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 14px rgba(37, 77, 57, 0.24) !important;
}}

.st-key-sipadi_navbar .stButton > button[kind="primary"] p,
.st-key-sipadi_navbar .stButton > button[kind="primary"] span,
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-primary"] p,
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-primary"] span {{
    color: #FFFFFF !important;
    font-weight: 600 !important;
}}

.st-key-sipadi_navbar .stButton > button[kind="primary"]:hover,
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-primary"]:hover {{
    background: #426B50 !important;
    border-color: #426B50 !important;
    color: #FFFFFF !important;
    box-shadow: 0 6px 16px rgba(37, 77, 57, 0.28) !important;
    transform: translateY(-1px);
}}

.st-key-sipadi_navbar .stButton > button[kind="primary"]:hover p,
.st-key-sipadi_navbar .stButton > button[kind="primary"]:hover span,
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-primary"]:hover p,
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-primary"]:hover span {{
    color: #FFFFFF !important;
}}

.st-key-sipadi_navbar .stButton > button[kind="primary"]:focus,
.st-key-sipadi_navbar .stButton > button[kind="primary"]:focus-visible,
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-primary"]:focus,
.st-key-sipadi_navbar .stButton > button[data-testid="stBaseButton-primary"]:focus-visible {{
    background: #254D39 !important;
    border-color: #254D39 !important;
    color: #FFFFFF !important;
    box-shadow: 0 0 0 3px rgba(66, 107, 80, 0.35) !important;
    outline: none !important;
}}

/* ==========================================================================
   5. GLASSMORPHISM CARDS & INTERACTIVE MICROANIMATIONS
   ========================================================================== */
[class*="st-key-card_"] {{
    background: var(--glass-solid-fallback);
    border: 1px solid var(--glass-border-subtle);
    border-radius: 18px;
    box-shadow: var(--glass-shadow);
    padding: 20px 24px;
    box-sizing: border-box;
    transition: box-shadow 220ms ease, border-color 220ms ease;
}}

[class*="st-key-sec_"] {{
    background: rgba(255, 255, 255, 0.88);
    border: 1px solid var(--glass-border-subtle);
    border-radius: 16px;
    box-shadow: var(--glass-shadow);
    padding: 12px 16px 14px 16px;
    box-sizing: border-box;
    transition: border-color 200ms ease, box-shadow 200ms ease;
}}

.glass-card {{
    background: var(--glass-solid-fallback);
    border: 1px solid var(--glass-border-subtle);
    border-radius: 18px;
    padding: 22px 24px;
    box-shadow: var(--glass-shadow);
    display: flex;
    flex-direction: column;
    box-sizing: border-box;
    height: 100%;
    transition: transform 220ms ease, box-shadow 220ms ease, border-color 220ms ease;
}}

.glass-card:hover {{
    transform: translateY(-3px);
    box-shadow: var(--glass-shadow-hover);
    border-color: rgba(134, 169, 138, 0.58);
}}

.glass-card:hover .overview-icon-box {{
    transform: translateY(-2px) rotate(-3deg);
}}

.stat-chip {{
    background: var(--glass-solid-fallback);
    border: 1px solid var(--glass-border-subtle);
    border-radius: 18px;
    padding: 20px 22px;
    box-shadow: var(--glass-shadow);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-sizing: border-box;
    transition: transform 220ms ease, box-shadow 220ms ease, border-color 220ms ease;
}}

.stat-chip:hover {{
    transform: translateY(-3px);
    box-shadow: var(--glass-shadow-hover);
    border-color: rgba(134, 169, 138, 0.56);
}}

@supports ((backdrop-filter: blur(16px)) or (-webkit-backdrop-filter: blur(16px))) {{
    [class*="st-key-card_"],
    .glass-card,
    .stat-chip {{
        background: var(--glass-surface);
        backdrop-filter: blur(16px) saturate(145%);
        -webkit-backdrop-filter: blur(16px) saturate(145%);
        border: 1px solid var(--glass-border);
        box-shadow: 0 8px 28px rgba(35, 70, 53, 0.06), 0 1px 3px rgba(35, 70, 53, 0.04), inset 0 1px 0 rgba(255, 255, 255, 0.85);
    }}

    [class*="st-key-sec_"] {{
        background: var(--glass-surface-strong);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.84);
        box-shadow: 0 6px 20px rgba(35, 70, 53, 0.05), inset 0 1px 0 rgba(255, 255, 255, 0.88);
    }}
}}

/* Compact form density rules */
[class*="st-key-sec_"] [data-testid="stVerticalBlock"] {{
    gap: 0.45rem !important;
}}

[class*="st-key-sec_"] [data-testid="stWidgetLabel"] label,
[class*="st-key-sec_"] [data-testid="stWidgetLabel"] p {{
    font-size: 0.81rem !important;
    margin-bottom: 2px !important;
}}

[class*="st-key-sec_"] [data-baseweb="input"] > div,
[class*="st-key-sec_"] [data-baseweb="base-input"] > div,
[class*="st-key-sec_"] [data-baseweb="select"] > div {{
    min-height: 36px !important;
}}

[class*="st-key-sec_"] [data-baseweb="input"] input {{
    padding-top: 5px !important;
    padding-bottom: 5px !important;
    font-size: 0.86rem !important;
}}

/* ==========================================================================
   6. HOME HERO FLOATING ANIMATION & BENTO GRIDS
   ========================================================================== */
.st-key-home_hero_media [data-testid="stImage"] img {{
    animation: sipadiHeroFloat 7.5s ease-in-out infinite;
    will-change: transform;
}}

@keyframes sipadiHeroFloat {{
    0%, 100% {{ transform: translate3d(0px, 0px, 0); }}
    50% {{ transform: translate3d(0px, -6px, 0); }}
}}

.bento-research {{
    display: grid;
    grid-template-columns: 1.45fr repeat(5, minmax(0, 1fr));
    gap: 16px;
    align-items: stretch;
}}

.bento-featured {{
    background: linear-gradient(135deg, rgba(35, 70, 53, 0.90) 0%, rgba(66, 107, 80, 0.86) 100%);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(230, 217, 185, 0.48);
    border-radius: 18px;
    padding: 20px 22px;
    box-shadow: 0 10px 28px rgba(35, 70, 53, 0.16);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    color: #FFFFFF;
    transition: transform 220ms ease, box-shadow 220ms ease;
}}

.bento-featured:hover {{
    transform: translateY(-3px);
    box-shadow: 0 16px 36px rgba(35, 70, 53, 0.24);
}}

.bento-wheat-pill {{
    display: inline-block;
    align-self: flex-start;
    padding: 3px 10px;
    border-radius: 999px;
    background: rgba(230, 217, 185, 0.24);
    border: 1px solid rgba(230, 217, 185, 0.55);
    color: #F8F4E8;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.03em;
    margin-bottom: 8px;
}}

.card-grid-3 {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 16px;
    align-items: stretch;
    margin-top: 16px;
    margin-bottom: 16px;
}}

.card-grid-4 {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 16px;
    align-items: stretch;
    margin-top: 16px;
    margin-bottom: 24px;
}}

.card-grid-2 {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 16px;
    align-items: stretch;
    margin-top: 12px;
    margin-bottom: 20px;
}}

.stat-grid-5 {{
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 16px;
    align-items: stretch;
}}

.metric-grid-4 {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 16px;
    align-items: stretch;
}}

/* Typography & Hero Copy */
.body-justify {{
    text-align: justify;
    text-justify: inter-word;
    line-height: 1.7;
    color: var(--body-text);
    font-weight: 400;
}}

.hero-pill {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 14px;
    border-radius: 999px;
    background: rgba(230, 217, 185, 0.48);
    border: 1px solid rgba(200, 182, 138, 0.55);
    color: var(--forest-deep);
    font-size: 0.8rem;
    font-weight: 600;
    margin-bottom: 14px;
}}

.hero-brand-tag {{
    font-size: 0.88rem;
    font-weight: 600;
    color: var(--primary-green);
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin: 0 0 6px 0;
}}

.hero-headline {{
    font-size: clamp(2rem, 3.1vw, 2.68rem);
    font-weight: 700;
    line-height: 1.18;
    letter-spacing: -0.025em;
    color: var(--forest-deep);
    margin: 0 0 10px 0;
}}

.hero-subheadline {{
    font-size: 1.06rem;
    font-weight: 600;
    color: var(--primary-green);
    margin: 0 0 12px 0;
    line-height: 1.45;
}}

.hero-copy {{
    font-size: 0.94rem;
    font-weight: 400;
    line-height: 1.72;
    color: var(--body-text);
    text-align: justify;
    text-justify: inter-word;
    margin: 0 0 22px 0;
    max-width: 56ch;
}}

[data-testid="stImage"] img {{
    border-radius: 20px !important;
    border: 2px solid rgba(255, 255, 255, 0.88);
    box-shadow: 0 16px 38px rgba(35, 70, 53, 0.14), 0 4px 12px rgba(35, 70, 53, 0.06);
    object-fit: cover;
    max-height: 336px;
    width: 100%;
}}

.hero-caption-strip {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 12px;
}}

.hero-mini-tag {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.68);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 255, 255, 0.85);
    box-shadow: 0 4px 12px rgba(35, 70, 53, 0.06);
    font-size: 0.79rem;
    font-weight: 500;
    color: var(--forest-deep);
    transition: transform 200ms ease;
}}

.hero-mini-tag:hover {{
    transform: translateY(-2px);
}}

.hero-mini-tag-gold {{
    background: rgba(230, 217, 185, 0.50);
    border-color: rgba(215, 197, 154, 0.72);
}}

.overview-icon-box {{
    width: 40px;
    height: 40px;
    border-radius: 12px;
    background: linear-gradient(135deg, rgba(200, 221, 195, 0.72) 0%, rgba(230, 217, 185, 0.42) 100%);
    border: 1px solid rgba(255, 255, 255, 0.85);
    color: var(--forest-deep);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 12px;
    flex-shrink: 0;
    transition: transform 220ms ease;
}}

.overview-kicker {{
    font-size: 0.74rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--primary-green);
    margin-bottom: 6px;
}}

.overview-title {{
    font-size: 1.02rem;
    font-weight: 600;
    color: var(--primary-text);
    margin: 0 0 8px 0;
    line-height: 1.35;
}}

.overview-desc {{
    font-size: 0.86rem;
    font-weight: 400;
    color: var(--body-text);
    line-height: 1.66;
    text-align: justify;
    text-justify: inter-word;
    margin: 0;
}}

.page-section-title {{
    font-size: 1.55rem;
    font-weight: 700;
    color: var(--primary-text);
    letter-spacing: -0.015em;
    margin: 0 0 8px 0;
    line-height: 1.28;
}}

.page-section-title.centered {{
    text-align: center;
}}

.page-section-sub {{
    font-size: 0.92rem;
    font-weight: 400;
    color: var(--body-text);
    line-height: 1.68;
    text-align: justify;
    text-justify: inter-word;
    margin: 0 0 18px 0;
}}

.sub-section-title {{
    font-size: 1.24rem;
    font-weight: 700;
    color: var(--primary-text);
    text-align: center;
    margin: 32px 0 8px 0;
    line-height: 1.3;
}}

.sub-section-tag {{
    text-align: center;
    font-size: 0.84rem;
    font-weight: 500;
    color: var(--secondary-text);
    margin: 0 0 16px 0;
}}

.sec-head {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    text-align: center;
    padding-bottom: 7px;
    margin-bottom: 10px;
    border-bottom: 1px solid rgba(134, 169, 138, 0.24);
}}

.sec-icon {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    color: var(--forest-deep);
    flex-shrink: 0;
}}

.sec-title {{
    font-size: 0.94rem;
    font-weight: 600;
    color: var(--forest-deep);
    margin: 0;
    line-height: 1.25;
}}

.card-title-center {{
    font-size: 1.02rem;
    font-weight: 600;
    color: var(--primary-text);
    text-align: center;
    margin: 0 0 12px 0;
    line-height: 1.35;
}}

.method-note {{
    margin-top: 10px;
    margin-bottom: 4px;
    padding: 12px 16px;
    background: rgba(248, 247, 241, 0.72);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.8);
    border-radius: 14px;
    font-size: 0.82rem;
    color: var(--secondary-text);
    line-height: 1.62;
    text-align: justify;
    text-justify: inter-word;
}}

.st-key-sec_lahan,
.st-key-sec_opt {{
    min-height: 142px;
}}

.st-key-sec_cuaca,
.st-key-sec_catatan {{
    min-height: 122px;
}}

.st-key-card_chart_lahan,
.st-key-card_chart_pupuk {{
    min-height: 295px;
}}

/* ==========================================================================
   7. WIDGET INPUTS & BUTTONS
   ========================================================================== */
[data-testid="stWidgetLabel"] label,
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] [data-testid="stMarkdownContainer"] p {{
    color: var(--primary-text) !important;
    font-weight: 500 !important;
    font-size: 0.86rem !important;
    line-height: 1.38 !important;
}}

[data-baseweb="input"] > div,
[data-baseweb="base-input"] > div,
[data-baseweb="textarea"] > div,
[data-baseweb="select"] > div {{
    background-color: rgba(255, 255, 255, 0.94) !important;
    border: 1px solid rgba(134, 169, 138, 0.45) !important;
    border-radius: 10px !important;
    color: var(--primary-text) !important;
    transition: border-color 180ms ease, box-shadow 180ms ease, background-color 180ms ease;
}}

[data-baseweb="input"] > div:focus-within,
[data-baseweb="base-input"] > div:focus-within,
[data-baseweb="textarea"] > div:focus-within,
[data-baseweb="select"] > div:focus-within {{
    background-color: #FFFFFF !important;
    border-color: var(--primary-green) !important;
    box-shadow: 0 0 0 3px rgba(66, 107, 80, 0.18) !important;
}}

[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea,
[data-baseweb="select"] span,
[data-baseweb="select"] div {{
    color: var(--primary-text) !important;
    -webkit-text-fill-color: var(--primary-text) !important;
    font-weight: 400 !important;
}}

[data-baseweb="menu"] li,
[role="option"] {{
    color: var(--primary-text) !important;
    font-size: 0.88rem !important;
}}

[data-testid="stNumberInputStepUp"],
[data-testid="stNumberInputStepDown"] {{
    color: var(--forest-deep) !important;
}}

.stButton > button[kind="primary"] {{
    background: linear-gradient(135deg, #234635 0%, #426B50 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.62rem 1.35rem !important;
    font-weight: 600 !important;
    font-size: 0.92rem !important;
    box-shadow: 0 6px 18px rgba(35, 70, 53, 0.20) !important;
    transition: transform 200ms ease, box-shadow 200ms ease, filter 200ms ease !important;
}}

.stButton > button[kind="primary"] p,
.stButton > button[kind="primary"] span {{
    color: #FFFFFF !important;
    font-weight: 600 !important;
}}

.stButton > button[kind="primary"]:hover {{
    transform: translateY(-2px);
    box-shadow: 0 10px 24px rgba(35, 70, 53, 0.28) !important;
    filter: brightness(1.05);
}}

.stButton > button[kind="primary"]:focus-visible {{
    box-shadow: 0 0 0 3px rgba(66, 107, 80, 0.34) !important;
    outline: none !important;
}}

.stButton > button[kind="secondary"],
.stDownloadButton > button {{
    background: rgba(255, 255, 255, 0.74) !important;
    color: var(--forest-deep) !important;
    border: 1px solid rgba(134, 169, 138, 0.52) !important;
    border-radius: 12px !important;
    padding: 0.54rem 1.1rem !important;
    font-weight: 600 !important;
    font-size: 0.87rem !important;
    box-shadow: 0 2px 8px rgba(35, 70, 53, 0.05) !important;
    transition: background-color 200ms ease, border-color 200ms ease, transform 200ms ease, box-shadow 200ms ease !important;
}}

.stButton > button[kind="secondary"] p,
.stButton > button[kind="secondary"] span,
.stDownloadButton > button p,
.stDownloadButton > button span {{
    color: var(--forest-deep) !important;
    font-weight: 600 !important;
}}

.stButton > button[kind="secondary"]:hover,
.stDownloadButton > button:hover {{
    background: rgba(200, 221, 195, 0.50) !important;
    border-color: var(--primary-green) !important;
    transform: translateY(-2px);
    box-shadow: 0 6px 14px rgba(35, 70, 53, 0.11) !important;
}}

/* ==========================================================================
   8. PREDICTION RESULTS, TABLES & FOOTER
   ========================================================================== */
.res-grid-3 {{
    display: grid;
    grid-template-columns: 1fr 1.08fr 1.1fr;
    gap: 16px;
    align-items: stretch;
    margin-bottom: 20px;
}}

.res-card {{
    background: var(--glass-solid-fallback);
    border: 1px solid var(--glass-border-subtle);
    border-radius: 18px;
    padding: 22px 24px;
    box-shadow: var(--glass-shadow);
    display: flex;
    flex-direction: column;
    box-sizing: border-box;
    height: 100%;
    transition: transform 220ms ease, box-shadow 220ms ease;
}}

.res-card:hover {{
    transform: translateY(-3px);
    box-shadow: var(--glass-shadow-hover);
}}

.res-card:hover .res-icon-badge {{
    transform: translateY(-2px) rotate(-3deg);
}}

@supports ((backdrop-filter: blur(16px)) or (-webkit-backdrop-filter: blur(16px))) {{
    .res-card {{
        background: rgba(255, 255, 255, 0.66);
        backdrop-filter: blur(16px) saturate(145%);
        -webkit-backdrop-filter: blur(16px) saturate(145%);
        border: 1px solid rgba(255, 255, 255, 0.80);
    }}
}}

.res-card-hero {{
    background: linear-gradient(135deg, rgba(35, 70, 53, 0.92) 0%, rgba(66, 107, 80, 0.88) 100%) !important;
    border: 1px solid rgba(230, 217, 185, 0.44) !important;
    color: #FFFFFF;
}}

.res-card-cream {{
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.78) 0%, rgba(230, 217, 185, 0.46) 100%) !important;
    border: 1px solid rgba(218, 200, 158, 0.68) !important;
}}

.res-icon-row {{
    display: flex;
    justify-content: center;
    margin-bottom: 8px;
}}

.res-icon-badge {{
    width: 38px;
    height: 38px;
    border-radius: 11px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: transform 220ms ease;
}}

.res-label {{
    font-size: 0.8rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    text-align: center;
    margin-bottom: 8px;
}}

.res-value {{
    font-size: 2.05rem;
    font-weight: 700;
    line-height: 1.15;
    text-align: center;
    margin-bottom: 10px;
    font-variant-numeric: tabular-nums;
}}

.res-sub {{
    font-size: 0.83rem;
    line-height: 1.64;
    text-align: justify;
    text-justify: inter-word;
}}

.status-badge {{
    display: inline-flex;
    align-items: center;
    padding: 5px 13px;
    border-radius: 999px;
    font-size: 0.81rem;
    font-weight: 600;
}}
.status-success {{
    background: rgba(200, 221, 195, 0.72);
    color: #203D2D;
    border: 1px solid rgba(134, 169, 138, 0.55);
}}
.status-warning {{
    background: #FBF1DA;
    color: #6B4506;
    border: 1px solid #E5C88B;
}}
.status-danger {{
    background: #FAE6E6;
    color: #7D1F1F;
    border: 1px solid #E4ACAC;
}}

.stale-banner {{
    background: rgba(251, 244, 225, 0.90);
    border: 1px solid #E2C383;
    border-radius: 14px;
    padding: 14px 18px;
    color: #664206;
    font-size: 0.88rem;
    line-height: 1.65;
    text-align: justify;
    text-justify: inter-word;
    margin-bottom: 16px;
}}

.eval-table-wrap,
.dataset-table-wrap {{
    background: var(--glass-surface-table);
    border: 1px solid rgba(255, 255, 255, 0.86);
    border-radius: 18px;
    padding: 8px;
    box-shadow: var(--glass-shadow);
    width: 100%;
    max-width: 100%;
    overflow-x: auto;
    box-sizing: border-box;
}}

@supports ((backdrop-filter: blur(12px)) or (-webkit-backdrop-filter: blur(12px))) {{
    .eval-table-wrap,
    .dataset-table-wrap {{
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
    }}
}}

table.eval-table {{
    width: 100%;
    border-collapse: collapse;
    font-family: 'Poppins', 'Inter', sans-serif !important;
    font-size: 0.9rem;
}}

table.eval-table th {{
    text-align: left;
    padding: 13px 16px;
    color: var(--primary-text);
    font-weight: 600;
    font-size: 0.81rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    border-bottom: 1.5px solid rgba(134, 169, 138, 0.35);
    background: rgba(200, 221, 195, 0.36);
}}

table.eval-table th:first-child {{ border-top-left-radius: 12px; }}
table.eval-table th:last-child {{ border-top-right-radius: 12px; }}

table.eval-table td {{
    padding: 13px 16px;
    color: var(--primary-text);
    font-weight: 400;
    line-height: 1.45;
    border-bottom: 1px solid rgba(134, 169, 138, 0.18);
    vertical-align: middle;
}}

table.eval-table th.num-col,
table.eval-table td.num-col {{
    text-align: right;
    font-variant-numeric: tabular-nums;
}}

table.eval-table tr:last-child td {{
    border-bottom: none;
}}

table.eval-table tr.row-selected {{
    background: rgba(200, 221, 195, 0.45);
}}

table.eval-table tr.row-selected td {{
    color: var(--forest-deep);
    font-weight: 600;
}}

.model-tag {{
    display: inline-block;
    font-size: 0.71rem;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 999px;
    background: var(--forest-deep);
    color: #FFFFFF;
    margin-left: 8px;
}}

table.dataset-table {{
    width: max-content;
    min-width: 100%;
    border-collapse: collapse;
    font-family: 'Poppins', 'Inter', sans-serif !important;
    font-size: 0.82rem;
}}

table.dataset-table th {{
    text-align: left;
    padding: 11px 12px;
    color: var(--primary-text);
    font-weight: 600;
    font-size: 0.76rem;
    white-space: nowrap;
    border-bottom: 1.5px solid rgba(134, 169, 138, 0.35);
    background: rgba(200, 221, 195, 0.34);
}}

table.dataset-table td {{
    padding: 9px 12px;
    color: var(--primary-text);
    font-weight: 400;
    white-space: nowrap;
    border-bottom: 1px solid rgba(134, 169, 138, 0.16);
}}

table.dataset-table tbody tr:nth-child(even) {{
    background: rgba(248, 247, 241, 0.65);
}}

table.dataset-table th.num-col,
table.dataset-table td.num-col {{
    text-align: right;
    font-variant-numeric: tabular-nums;
}}

.split-pill {{
    display: inline-block;
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
}}
.split-train {{
    background: rgba(200, 221, 195, 0.65);
    color: #203D2D;
}}
.split-test {{
    background: rgba(230, 217, 185, 0.68);
    color: #5C4312;
}}

.stat-chip-label {{
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--secondary-text);
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 8px;
}}

.stat-chip-val {{
    font-size: 1.68rem;
    font-weight: 700;
    color: var(--forest-deep);
    line-height: 1.15;
    font-variant-numeric: tabular-nums;
    margin-bottom: 6px;
}}

.stat-chip-note {{
    font-size: 0.79rem;
    font-weight: 400;
    color: var(--secondary-text);
    line-height: 1.45;
}}

.sipadi-footer {{
    margin-top: 40px;
    padding: 20px 26px;
    background: rgba(255, 255, 255, 0.68);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(255, 255, 255, 0.82);
    border-radius: 18px;
    box-shadow: var(--glass-shadow);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
}}

/* ==========================================================================
   9. RESPONSIVE & ACCESSIBILITY (prefers-reduced-motion)
   ========================================================================== */
@media (max-width: 1120px) {{
    .bento-research {{
        grid-template-columns: repeat(3, minmax(0, 1fr));
    }}
    .sipadi-botanical {{
        opacity: 0.14;
    }}
}}

@media (max-width: 1024px) {{
    .card-grid-4,
    .stat-grid-5,
    .metric-grid-4 {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
    .res-grid-3 {{
        grid-template-columns: 1fr;
    }}
}}

@media (max-width: 768px) {{
    .card-grid-3,
    .card-grid-2,
    .bento-research {{
        grid-template-columns: 1fr;
    }}
    .sipadi-botanical {{
        opacity: 0.08;
    }}
    .st-key-sec_lahan,
    .st-key-sec_opt,
    .st-key-sec_cuaca,
    .st-key-sec_catatan,
    .st-key-card_chart_lahan,
    .st-key-card_chart_pupuk {{
        min-height: auto;
    }}
    .hero-copy,
    .overview-desc,
    .page-section-sub,
    .res-sub,
    .body-justify,
    .stale-banner,
    .method-note {{
        text-align: left;
    }}
}}

@media (max-width: 640px) {{
    .card-grid-4,
    .stat-grid-5,
    .metric-grid-4 {{
        grid-template-columns: 1fr;
    }}
    .st-key-sipadi_navbar {{
        padding: 14px 16px;
    }}
    .hero-headline {{
        font-size: 1.72rem;
    }}
    .res-value {{
        font-size: 1.68rem;
    }}
}}

@media (prefers-reduced-motion: reduce) {{
    section[data-testid="stMain"] {{ scroll-behavior: auto; }}
    [data-testid="stApp"].stApp,
    .sipadi-blob,
    .sipadi-contour-layer,
    .sipadi-botanical,
    .st-key-home_hero_media [data-testid="stImage"] img,
    .glass-card,
    .stat-chip,
    .res-card,
    .bento-featured,
    .stButton > button {{
        animation: none !important;
        transition: none !important;
        transform: none !important;
    }}
}}
"""


def inject_design_system() -> None:
    """Inject Phase 04.1 active motion CSS and stable fixed motion stage via st.html."""
    st.html(f'<style>{_build_phase04_1_css()}</style>')
    st.html(MOTION_STAGE_HTML)
