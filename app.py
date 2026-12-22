"""Sentify — URL-Only E-Commerce Product Sentiment & Rating Analyzer (Streamlit)."""

from __future__ import annotations

import os

import matplotlib.pyplot as plt
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

from src.analyzer import analyze_product
from src.aspects import CATEGORY_LABELS
from src.cache import SentifyCache
from src.fetchers.base import FetchError
from src.fetchers.demo_catalog import IndexedCatalogAdapter
from src.fetchers.live_api import LiveAPIAdapter
from src.gemini_insights import DEFAULT_GEMINI_MODEL, generate_gemini_insight
from src.url_parser import parse_product_url
from src.visuals import (
    make_driver_chart,
    make_mismatch_heatmap,
    make_rating_bar,
    make_sentiment_donut,
    make_wordcloud_figure,
)

load_dotenv()

st.set_page_config(
    page_title="Sentify — Product Sentiment & Rating Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CUSTOM_CSS = """
<style>
    .main { background-color: #F7F9FC; }
    [data-testid="stSidebar"], [data-testid="collapsedControl"], [data-testid="stSidebarCollapsedControl"] {
        display: none !important;
    }
    #MainMenu, footer, header[data-testid="stHeader"],
    [data-testid="stToolbar"], [data-testid="stDecoration"],
    [data-testid="manage-app-button"],
    [class*="viewerBadge_container"], [class*="viewerBadge_link"] {
        display: none !important;
        visibility: hidden !important;
    }
    .sentify-hero {
        background: linear-gradient(125deg, #0B2239 0%, #123B5D 65%, #14A098 100%);
        color: white;
        padding: 1.6rem 2rem;
        border-radius: 16px;
        margin-bottom: 1.2rem;
        box-shadow: 0 8px 24px rgba(11, 34, 57, 0.14);
    }
    .sentify-hero h1 {
        color: white !important;
        margin: 0;
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: -0.02em;
    }
    .sentify-hero p {
        color: #DCEAF4;
        margin: 0.45rem 0 0 0;
        font-size: 1rem;
    }
    .verdict-card {
        border-radius: 14px;
        padding: 1.35rem 1.6rem;
        color: white;
        box-shadow: 0 6px 18px rgba(15, 23, 42, 0.10);
        height: 100%;
    }
    .verdict-GOOD { background: linear-gradient(135deg, #1E9B55, #147A40); }
    .verdict-AVERAGE { background: linear-gradient(135deg, #E09F24, #C17F0E); }
    .verdict-WASTE { background: linear-gradient(135deg, #D64545, #A82828); }
    .verdict-label { font-size: 0.78rem; letter-spacing: 0.12em; text-transform: uppercase; opacity: 0.9; }
    .verdict-value { font-size: 2.3rem; font-weight: 900; margin: 0.15rem 0; }
    .kpi-card {
        background: white;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1rem 1.15rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        height: 100%;
    }
    .kpi-title { color: #64748B; font-size: 0.82rem; font-weight: 600; margin-bottom: 0.25rem; }
    .kpi-num { color: #0B2239; font-size: 1.65rem; font-weight: 800; line-height: 1.15; }
    .kpi-sub { color: #64748B; font-size: 0.78rem; margin-top: 0.2rem; }
    .pill {
        display: inline-block;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
        margin-right: 0.4rem;
        margin-bottom: 0.35rem;
    }
    .pill-navy { background: #E2E8F0; color: #0B2239; }
    .pill-teal { background: #D1F2EE; color: #0E6B65; }
    .pill-amber { background: #FEF3C7; color: #92400E; }
    .pill-green { background: #DCFCE7; color: #166534; }
    .insight-box {
        background: white;
        border: 1px solid #E2E8F0;
        border-left: 5px solid #14A098;
        border-radius: 12px;
        padding: 1.1rem 1.3rem;
        margin-top: 0.8rem;
        margin-bottom: 1rem;
    }
    .section-title {
        color: #0B2239;
        font-size: 1.18rem;
        font-weight: 800;
        margin: 1.1rem 0 0.5rem 0;
    }
    /* Center the Support Us modal vertically & horizontally with clean edge spacing */
    div[data-testid="stDialog"] > div[role="dialog"],
    div[data-baseweb="modal"] > div > div[role="dialog"] {
        margin: auto !important;
        width: min(440px, calc(100vw - 2.5rem)) !important;
        max-width: calc(100vw - 2.5rem) !important;
        border-radius: 18px !important;
        box-shadow: 0 20px 50px rgba(11, 34, 57, 0.25) !important;
    }
    div[data-testid="stDialog"],
    div[data-baseweb="modal"] > div {
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        padding: 1.25rem !important;
        box-sizing: border-box !important;
    }
    div[data-testid="stDialog"] [data-testid="stDialogContent"] {
        padding: 1.1rem 1.2rem 1.25rem 1.2rem !important;
    }
    /* --- Venom liquid-sheen & ripple animation for all buttons --- */
    @keyframes venomPulse {
        0% { transform: translate(-50%, -50%) scale(0); opacity: 0.65; }
        100% { transform: translate(-50%, -50%) scale(3.4); opacity: 0; }
    }
    @keyframes venomIdleSheen {
        0%, 65% { transform: translateX(-140%) skewX(-22deg); }
        100% { transform: translateX(220%) skewX(-22deg); }
    }
    .venom-btn,
    div.stButton > button {
        position: relative !important;
        overflow: hidden !important;
        isolation: isolate;
        cursor: pointer !important;
        -webkit-tap-highlight-color: transparent;
        transition:
            transform 0.14s cubic-bezier(0.22, 1, 0.36, 1),
            box-shadow 0.22s ease,
            background 0.22s ease,
            border-color 0.22s ease,
            color 0.18s ease !important;
    }
    .venom-btn::before,
    div.stButton > button::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        width: 48%;
        height: 100%;
        background: linear-gradient(
            90deg,
            rgba(255, 255, 255, 0) 0%,
            rgba(255, 255, 255, 0.28) 50%,
            rgba(255, 255, 255, 0) 100%
        );
        transform: translateX(-140%) skewX(-22deg);
        pointer-events: none;
        z-index: 1;
    }
    .venom-btn::after,
    div.stButton > button::after {
        content: "";
        position: absolute;
        top: 50%;
        left: 50%;
        width: 110px;
        height: 110px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(11, 34, 57, 0.42) 0%, rgba(20, 160, 152, 0.32) 55%, rgba(20, 160, 152, 0) 72%);
        transform: translate(-50%, -50%) scale(0);
        opacity: 0;
        pointer-events: none;
        z-index: 0;
    }
    .venom-btn:hover::before,
    div.stButton > button:hover::before {
        transform: translateX(240%) skewX(-22deg);
        transition: transform 0.55s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .venom-btn:active,
    div.stButton > button:active {
        transform: scale(0.95) !important;
        box-shadow: 0 0 0 7px rgba(20, 160, 152, 0.28), 0 8px 22px rgba(11, 34, 57, 0.36) !important;
    }
    .venom-btn:active::after,
    .venom-btn:focus-visible::after,
    div.stButton > button:active::after,
    div.stButton > button:focus-visible::after {
        animation: venomPulse 0.55s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .venom-btn {
        display: block;
        width: 100%;
        text-align: center;
        text-decoration: none !important;
        border-radius: 10px;
        box-sizing: border-box;
        margin-bottom: 0.55rem;
    }
    .venom-primary {
        background: linear-gradient(125deg, #0B2239 0%, #14A098 100%) !important;
        color: #FFFFFF !important;
        font-weight: 700;
        font-size: 0.95rem;
        padding: 0.74rem 1rem;
        border: none;
        box-shadow: 0 4px 14px rgba(20, 160, 152, 0.32);
    }
    .venom-primary::before {
        animation: venomIdleSheen 3.8s ease-in-out infinite;
    }
    .venom-primary:hover {
        transform: translateY(-1px);
        box-shadow: 0 8px 22px rgba(11, 34, 57, 0.28), 0 0 0 2px rgba(20, 160, 152, 0.35);
    }
    .venom-secondary {
        background: #F8FAFC;
        color: #0B2239 !important;
        border: 1px solid #CBD5E1;
        font-weight: 600;
        font-size: 0.92rem;
        padding: 0.66rem 1rem;
    }
    .venom-secondary:hover,
    .venom-secondary:active {
        background: linear-gradient(125deg, #0B2239 0%, #123B5D 55%, #14A098 100%) !important;
        color: #FFFFFF !important;
        border-color: #14A098 !important;
    }
    div.stButton > button:hover {
        transform: translateY(-1px);
        border-color: #14A098 !important;
        box-shadow: 0 5px 14px rgba(11, 34, 57, 0.14);
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(125deg, #0B2239 0%, #14A098 100%) !important;
        border: none !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 14px rgba(20, 160, 152, 0.28);
    }
    div.stButton > button[kind="primary"]::before {
        animation: venomIdleSheen 4.2s ease-in-out infinite;
    }
    @media (prefers-reduced-motion: reduce) {
        .venom-btn, div.stButton > button,
        .venom-btn::before, .venom-btn::after,
        div.stButton > button::before, div.stButton > button::after {
            animation: none !important;
            transition: none !important;
        }
    }
    @media (max-width: 768px) {
        .block-container {
            padding-left: 1.15rem !important;
            padding-right: 1.15rem !important;
            padding-top: 1.1rem !important;
        }
        div[data-testid="stDialog"] > div[role="dialog"],
        div[data-baseweb="modal"] > div > div[role="dialog"] {
            width: calc(100vw - 3rem) !important;
            max-width: calc(100vw - 3rem) !important;
            margin: auto !important;
        }
        div[data-testid="stDialog"],
        div[data-baseweb="modal"] > div {
            padding: 1.5rem !important;
        }
        .sentify-hero { padding: 1.15rem 1.2rem; border-radius: 12px; }
        .sentify-hero h1 { font-size: 1.45rem; }
        .sentify-hero p { font-size: 0.9rem; }
        .verdict-value { font-size: 1.85rem; }
        .kpi-num { font-size: 1.35rem; }
        .kpi-card { margin-bottom: 0.4rem; }
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Initialize shared resources
@st.cache_resource
def _get_catalog() -> IndexedCatalogAdapter:
    return IndexedCatalogAdapter()


@st.cache_resource
def _get_cache() -> SentifyCache:
    return SentifyCache()


catalog = _get_catalog()
cache = _get_cache()

def _get_config(key: str, default: str = "") -> str:
    """Read config from environment (.env) or Streamlit Cloud secrets."""
    val = os.getenv(key, "")
    if val:
        return val.strip()
    try:
        secret_val = st.secrets.get(key, default)
        return str(secret_val).strip() if secret_val is not None else default
    except Exception:  # noqa: BLE001 - secrets file may not exist locally
        return default


# Server-side configuration (.env locally or Streamlit Secrets in production).
# End users are never prompted to supply API keys.
active_serpapi_key = _get_config("SERPAPI_KEY", "")
active_gemini_key = _get_config("GEMINI_API_KEY", "")
selected_model = _get_config("GEMINI_MODEL", DEFAULT_GEMINI_MODEL) or DEFAULT_GEMINI_MODEL
force_refresh_ai = False
force_refresh_reviews = False

live_api = LiveAPIAdapter(api_key=active_serpapi_key)


LATEST_APK_DIRECT_URL = "https://github.com/satyamgonkar/Sentify/releases/download/v1.0.1/Sentify.apk"
LATEST_RELEASE_PAGE_URL = "https://github.com/satyamgonkar/Sentify/releases/tag/v1.0.1"


def _is_legacy_streamlit_host() -> bool:
    """Detect the old Streamlit Cloud host (used by pre-v1.0.1 installed APKs)."""
    try:
        headers = st.context.headers
        host_values = " ".join(
            str(headers.get(name, ""))
            for name in ("host", "x-forwarded-host", "origin", "referer", "Host", "X-Forwarded-Host", "Origin", "Referer")
        ).lower()
        return "streamlit.app" in host_values
    except Exception:  # noqa: BLE001 - headers unavailable in bare AppTest mode
        return False


@st.dialog("Update Available (v1.0.1)")
def show_update_dialog() -> None:
    """Prompt users on the old v1.0.0 APK / legacy host to install the new APK."""
    st.markdown(
        f"""
        <div style="text-align:center;margin-bottom:0.85rem;">
            <p style="font-size:1.05rem;color:#0B2239;margin:0 0 0.4rem 0;">
                <b>New Sentify APK is ready! 🚀</b>
            </p>
            <p style="font-size:0.9rem;color:#64748B;margin:0;">
                You're running an older version of Sentify. Update to <b>v1.0.1</b> for the latest, cleanest app experience.
                <br><span style="font-size:0.82rem;">(If Android asks, uninstall the old app once before installing the update.)</span>
            </p>
        </div>
        <a href="{LATEST_APK_DIRECT_URL}" target="_blank" rel="noopener noreferrer" class="venom-btn venom-primary">
            ⬇️&nbsp;&nbsp;Download Sentify APK (v1.0.1)
        </a>
        """,
        unsafe_allow_html=True,
    )
    copy_button_html = f"""
    <style>
      * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
      html, body {{ background: transparent; overflow: hidden; }}
      @keyframes venomPulse {{
        0% {{ transform: translate(-50%, -50%) scale(0); opacity: 0.65; }}
        100% {{ transform: translate(-50%, -50%) scale(3.4); opacity: 0; }}
      }}
      #copyWrap {{ width: 100%; padding: 2px 0; }}
      #copyBtn {{
        position: relative;
        overflow: hidden;
        width: 100%;
        padding: 0.68rem 1rem;
        border-radius: 10px;
        border: 1px solid #CBD5E1;
        background: #F8FAFC;
        color: #0B2239;
        font-weight: 600;
        font-size: 0.93rem;
        cursor: pointer;
        -webkit-tap-highlight-color: transparent;
        transition: transform 0.14s cubic-bezier(0.22, 1, 0.36, 1),
                    background 0.22s ease, color 0.18s ease, box-shadow 0.22s ease;
      }}
      #copyBtn::after {{
        content: "";
        position: absolute;
        top: 50%; left: 50%;
        width: 110px; height: 110px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(11,34,57,0.42) 0%, rgba(20,160,152,0.32) 55%, rgba(20,160,152,0) 72%);
        transform: translate(-50%, -50%) scale(0);
        opacity: 0;
        pointer-events: none;
      }}
      #copyBtn:hover {{
        background: linear-gradient(125deg, #0B2239 0%, #123B5D 55%, #14A098 100%);
        color: #FFFFFF;
        border-color: #14A098;
      }}
      #copyBtn:active {{
        transform: scale(0.95);
        box-shadow: 0 0 0 6px rgba(20, 160, 152, 0.28);
      }}
      #copyBtn:active::after {{
        animation: venomPulse 0.55s cubic-bezier(0.22, 1, 0.36, 1);
      }}
      #copiedMsg {{
        display: none;
        width: 100%;
        text-align: center;
        padding: 0.72rem 1rem;
        border-radius: 10px;
        background: #DCFCE7;
        border: 1px solid #86EFAC;
        color: #166534;
        font-weight: 700;
        font-size: 0.92rem;
      }}
      #errMsg {{
        display: none;
        width: 100%;
        text-align: center;
        padding: 0.62rem 1rem;
        border-radius: 10px;
        background: #FEF3C7;
        border: 1px solid #FCD34D;
        color: #92400E;
        font-weight: 600;
        font-size: 0.85rem;
      }}
    </style>
    <div id="copyWrap">
      <button id="copyBtn" type="button">📋&nbsp;&nbsp;Copy Link</button>
      <div id="copiedMsg">✅&nbsp;&nbsp;Copied! Paste it in your browser</div>
      <div id="errMsg">⚠️&nbsp;&nbsp;Could not copy — please try again</div>
    </div>
    <script>
      (function () {{
        const url = "{LATEST_APK_DIRECT_URL}";
        const btn = document.getElementById("copyBtn");
        const ok = document.getElementById("copiedMsg");
        const err = document.getElementById("errMsg");

        function showSuccess() {{
          btn.style.display = "none";
          err.style.display = "none";
          ok.style.display = "block";
        }}

        function fallbackCopy() {{
          try {{
            const ta = document.createElement("textarea");
            ta.value = url;
            ta.setAttribute("readonly", "");
            ta.style.position = "fixed";
            ta.style.opacity = "0";
            ta.style.left = "-9999px";
            document.body.appendChild(ta);
            ta.focus();
            ta.select();
            ta.setSelectionRange(0, url.length);
            const copied = document.execCommand("copy");
            document.body.removeChild(ta);
            if (copied) {{
              showSuccess();
            }} else {{
              err.style.display = "block";
            }}
          }} catch (e) {{
            err.style.display = "block";
          }}
        }}

        btn.addEventListener("click", function () {{
          err.style.display = "none";
          if (navigator.clipboard && window.isSecureContext) {{
            navigator.clipboard.writeText(url).then(showSuccess).catch(fallbackCopy);
          }} else {{
            fallbackCopy();
          }}
        }});
      }})();
    </script>
    """
    components.html(copy_button_html, height=58, scrolling=False)
    if st.button("Maybe Later", width="stretch"):
        st.rerun()


@st.dialog("Welcome to Sentify")
def show_support_dialog() -> None:
    """Welcome popup greeting arriving users and inviting them to support us."""
    st.markdown(
        """
        <div style="text-align:center;margin-bottom:0.8rem;">
            <p style="font-size:1.05rem;color:#0B2239;margin:0 0 0.35rem 0;">
                <b>Hey, welcome aboard! 👋</b>
            </p>
            <p style="font-size:0.9rem;color:#64748B;margin:0;">
                You're about to uncover the real story behind product ratings. Support us &amp; stay connected for updates:
            </p>
        </div>
        <a href="https://www.instagram.com/it.sattyam/" target="_blank" rel="noopener noreferrer" class="venom-btn venom-secondary">
            📸&nbsp;&nbsp;Instagram — @it.sattyam
        </a>
        <a href="https://github.com/satyamgonkar" target="_blank" rel="noopener noreferrer" class="venom-btn venom-secondary">
            💻&nbsp;&nbsp;GitHub — @satyamgonkar
        </a>
        <a href="https://www.linkedin.com/in/satyamgonkar/" target="_blank" rel="noopener noreferrer" class="venom-btn venom-secondary">
            🔗&nbsp;&nbsp;LinkedIn — Satyam Gonkar
        </a>
        <div style="height:0.35rem;"></div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Get Started →", type="primary", width="stretch"):
        st.rerun()


if "support_popup_shown" not in st.session_state:
    st.session_state["support_popup_shown"] = True
    if _is_legacy_streamlit_host():
        show_update_dialog()
    else:
        show_support_dialog()

# --- Hero Header ---
st.markdown(
    """
    <div class="sentify-hero">
        <h1>Sentify — Product Sentiment &amp; Rating Analyzer</h1>
        <p>Paste an Amazon, Flipkart, or Meesho product link → Detect platform → Score review sentiment → Spot mismatches &amp; complaints → Get a clear <b>GOOD / AVERAGE / WASTE</b> verdict.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- URL Input State ---
if "product_url" not in st.session_state:
    st.session_state["product_url"] = ""
if "run_analysis" not in st.session_state:
    st.session_state["run_analysis"] = False
if "last_scrolled_product" not in st.session_state:
    st.session_state["last_scrolled_product"] = ""
if "scroll_nonce" not in st.session_state:
    st.session_state["scroll_nonce"] = 0

input_col, btn_col = st.columns([5, 1.2], vertical_alignment="bottom")
with input_col:
    url_text = st.text_input(
        "Product Link (Amazon / Flipkart / Meesho)",
        value=st.session_state["product_url"],
        placeholder="https://www.flipkart.com/novapulse-pro-tws-wireless-earbuds/p/ITMEARBUDS77?pid=ITMEARBUDS77",
        key="url_widget",
    )
with btn_col:
    analyze_clicked = st.button("Analyze Product", type="primary", width="stretch")

if analyze_clicked:
    st.session_state["product_url"] = url_text
    st.session_state["run_analysis"] = bool((url_text or "").strip())
    st.session_state["last_scrolled_product"] = ""

# --- Hide Quick Demo Links once a link is entered ---
has_entered_link = bool((url_text or "").strip()) or bool(
    st.session_state["run_analysis"] and st.session_state["product_url"].strip()
)

if not has_entered_link:
    chip_hdr_col, support_btn_col = st.columns([4.8, 1.2], vertical_alignment="center")
    with chip_hdr_col:
        st.markdown("<div style='font-size:0.84rem;color:#475569;margin:0.35rem 0 0.25rem 0;'><b>Quick Demo Product Links</b> (Fashion • Electronics • Home &amp; Kitchen • Beauty):</div>", unsafe_allow_html=True)
    with support_btn_col:
        if st.button("💙 Support Us", key="open_support_btn", width="stretch"):
            show_support_dialog()
    demo_items = catalog.list_products()
    chip_cols = st.columns(3)
    verdict_emoji = {"GOOD": "🟢", "AVERAGE": "🟡", "WASTE": "🔴"}

    for idx, item in enumerate(demo_items):
        cat_label = CATEGORY_LABELS.get(item["category"], item["category"].title())
        badge = verdict_emoji.get(item["expected_verdict"], "⚪")
        short_title = item["title"] if len(item["title"]) <= 34 else item["title"][:31] + "..."
        label = f"{badge} {short_title}  •  {item['platform'].title()} ({cat_label})"
        with chip_cols[idx % 3]:
            if st.button(label, key=f"demo_{item['product_id']}", width="stretch"):
                st.session_state["product_url"] = item["sample_url"]
                st.session_state["run_analysis"] = True
                st.session_state["last_scrolled_product"] = ""
                st.rerun()
else:
    action_l, action_r = st.columns([4.8, 1.2], vertical_alignment="center")
    with action_l:
        if st.button("↩ Clear Link & Show Demo Products", key="reset_to_demos_btn"):
            st.session_state["product_url"] = ""
            st.session_state["run_analysis"] = False
            st.session_state["last_scrolled_product"] = ""
            st.rerun()
    with action_r:
        if st.button("💙 Support Us", key="open_support_btn", width="stretch"):
            show_support_dialog()

st.divider()

# --- Execution Flow ---
target_url = st.session_state["product_url"].strip()
if not st.session_state["run_analysis"] or not target_url:
    st.markdown(
        """
        <div class="insight-box">
            <b>Ready to analyze!</b> Paste a supported product link above or click any of the 6 sample products
            across <b>Fashion</b>, <b>Electronics</b>, <b>Home &amp; Kitchen</b>, and <b>Beauty</b> to run the full
            8-step sentiment &amp; rating pipeline.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

parsed = parse_product_url(target_url)

# Step 1 & 2: URL validation + platform detection
if not parsed.is_valid:
    st.error(parsed.error or "Invalid product link.")
    st.stop()

# Step 3: Fetch reviews (Cache -> Indexed Catalog -> SerpApi Live API)
bundle = None if force_refresh_reviews else cache.get_bundle(parsed.platform, parsed.product_id or "")
if bundle is None:
    try:
        if catalog.has_product(parsed):
            bundle = catalog.fetch(parsed)
            cache.set_bundle(bundle)
        else:
            with st.spinner(f"Fetching live reviews for {parsed.platform.title()} ({parsed.product_id})..."):
                bundle = live_api.fetch(parsed)
            cache.set_bundle(bundle)
    except FetchError as err:
        st.warning(f"**Platform Detected:** `{parsed.platform.title()}`  |  **Product ID:** `{parsed.product_id}`" + (f"  |  **Slug:** `{parsed.title_hint}`" if parsed.title_hint else ""))
        st.error(str(err))
        st.stop()

# Step 4–8: NLP, Mismatch, Drivers, Verdict
with st.spinner("Cleaning reviews, scoring sentiment, and building diagnostics..."):
    analysis = analyze_product(bundle)
    insight = generate_gemini_insight(
        analysis,
        cache=cache,
        api_key=active_gemini_key,
        model_name=selected_model,
        force_refresh=force_refresh_ai,
    )

# --- Product Header ---
source_label = "Cached" if bundle.data_source == "cache" else ("Live" if bundle.data_source == "live_api" else "Demo Catalog")
ai_pill_cls = "pill-green" if insight.source == "gemini_ai" else "pill-amber"
ai_pill_txt = "AI Summary" if insight.source == "gemini_ai" else "Instant Summary"

st.markdown(
    f"""
    <div id="sentify-results" style="scroll-margin-top:14px;margin-bottom:0.8rem;">
        <span class="pill pill-navy">{bundle.platform.upper()}</span>
        <span class="pill pill-teal">{analysis.category_label}</span>
        <span class="pill pill-navy">ID: {bundle.product_id}</span>
        <span class="pill pill-navy">Source: {source_label}</span>
        <span class="pill {ai_pill_cls}">{ai_pill_txt}</span>
        <h2 style="margin:0.3rem 0 0.15rem 0;color:#0B2239;">{bundle.title}</h2>
        <div style="color:#64748B;font-size:0.88rem;">
            {f"Listed Price: <b>{bundle.price_display}</b> &nbsp;•&nbsp; " if bundle.price_display else ""}
            Listed Rating: <b>{bundle.listed_rating:.1f}★</b> &nbsp;•&nbsp;
            Analyzed Reviews: <b>{analysis.total_reviews}</b>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Verdict Banner + KPIs ---

v_col, k1, k2, k3, k4 = st.columns([1.8, 1, 1, 1, 1])
with v_col:
    st.markdown(
        f"""
        <div class="verdict-card verdict-{analysis.verdict}">
            <div class="verdict-label">Product Verdict</div>
            <div class="verdict-value">{analysis.verdict}</div>
            <div style="font-size:0.86rem;line-height:1.35;">{analysis.verdict_reason}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with k1:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-title">Trust Score</div>
            <div class="kpi-num">{analysis.trust_score:.0f}/100</div>
            <div class="kpi-sub">60% text + 40% stars</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k2:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-title">Sentiment Index</div>
            <div class="kpi-num">{analysis.sentiment_index:.0f}/100</div>
            <div class="kpi-sub">Avg {analysis.avg_rating:.2f}★ vs {analysis.mean_compound:+.2f} VADER</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k3:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-title">Negative Share</div>
            <div class="kpi-num" style="color:#D64545;">{analysis.negative_pct:.0f}%</div>
            <div class="kpi-sub">{analysis.positive_pct:.0f}% pos • {analysis.neutral_pct:.0f}% neu</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k4:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-title">Rating Mismatches</div>
            <div class="kpi-num" style="color:#E09F24;">{len(analysis.mismatch_df)}</div>
            <div class="kpi-sub">{analysis.mismatch_rate:.1f}% of reviews flagged</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- AI / Executive Summary ---
st.markdown("<div class='section-title'>AI Analyst Summary &amp; Buying Advice</div>", unsafe_allow_html=True)
if insight.status_message:
    st.caption(insight.status_message)

st.markdown(
    f"""
    <div class="insight-box">
        <div style="font-size:1.05rem;font-weight:800;color:#0B2239;margin-bottom:0.25rem;">{insight.headline}</div>
        <div style="color:#334155;font-size:0.93rem;">{insight.verdict_reason}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

s_col, c_col, b_col = st.columns(3)
with s_col:
    st.markdown("**Top Praises**")
    for item in insight.strengths:
        st.markdown(f"- ✅ {item}")
with c_col:
    st.markdown("**Top Complaints**")
    for item in insight.concerns:
        st.markdown(f"- ⚠️ {item}")
with b_col:
    st.markdown("**Quick Guidance**")
    st.markdown(f"- **Buy if:** {insight.who_should_buy}")
    st.markdown(f"- **Skip if:** {insight.who_should_avoid}")
    st.markdown(f"- **Mismatch check:** {insight.mismatch_note}")

# --- Charts Row 1 (Slide 6) ---
st.markdown("<div class='section-title'>Sentiment &amp; Rating Distribution</div>", unsafe_allow_html=True)
r1c1, r1c2 = st.columns(2)
with r1c1:
    fig_donut = make_sentiment_donut(analysis)
    st.pyplot(fig_donut, width="stretch")
    plt.close(fig_donut)
with r1c2:
    fig_bar = make_rating_bar(analysis)
    st.pyplot(fig_bar, width="stretch")
    plt.close(fig_bar)

# --- Charts Row 2 (Slide 4 & Slide 7) ---
st.markdown("<div class='section-title'>Mismatch Heatmap &amp; Dissatisfaction Drivers</div>", unsafe_allow_html=True)
r2c1, r2c2 = st.columns(2)
with r2c1:
    fig_hm = make_mismatch_heatmap(analysis)
    st.pyplot(fig_hm, width="stretch")
    plt.close(fig_hm)
with r2c2:
    fig_drv = make_driver_chart(analysis)
    st.pyplot(fig_drv, width="stretch")
    plt.close(fig_drv)

# --- Row 3: Word Clouds ---
st.markdown("<div class='section-title'>Word Clouds — Positive vs. Negative Reviews</div>", unsafe_allow_html=True)
wc1, wc2 = st.columns(2)
pos_texts = analysis.df[analysis.df["sentiment"] == "Positive"]["kw_text"].tolist()
neg_texts = analysis.df[analysis.df["sentiment"] == "Negative"]["kw_text"].tolist()
with wc1:
    fig_wc_pos = make_wordcloud_figure(pos_texts, "Frequent Words in Positive Reviews", colormap="Greens")
    st.pyplot(fig_wc_pos, width="stretch")
    plt.close(fig_wc_pos)
with wc2:
    fig_wc_neg = make_wordcloud_figure(neg_texts, "Frequent Words in Negative Reviews", colormap="Reds")
    st.pyplot(fig_wc_neg, width="stretch")
    plt.close(fig_wc_neg)

# --- Mismatch Explorer & Review Table ---
with st.expander(f"Flagged Rating-vs-Text Mismatches ({len(analysis.mismatch_df)})", expanded=len(analysis.mismatch_df) > 0):
    if analysis.mismatch_df.empty:
        st.write("No strong mismatches detected.")
    else:
        st.dataframe(
            analysis.mismatch_df[["rating", "sentiment", "compound", "mismatch_type", "title", "text"]],
            width="stretch",
            hide_index=True,
        )

with st.expander("Explore All Analyzed Reviews"):
    filter_sent = st.multiselect(
        "Filter by sentiment",
        options=["Positive", "Neutral", "Negative"],
        default=["Positive", "Neutral", "Negative"],
    )
    filtered = analysis.df[analysis.df["sentiment"].isin(filter_sent)].copy()
    filtered["aspects"] = filtered["aspects"].apply(lambda lst: ", ".join(lst))
    st.dataframe(
        filtered[["date", "rating", "sentiment", "compound", "aspects", "title", "text"]],
        width="stretch",
        hide_index=True,
    )

if bundle.note:
    st.caption(f"Data transparency note: {bundle.note}")

# Trigger smooth auto-scroll AFTER all charts & tables have mounted.
result_key = f"{bundle.platform}:{bundle.product_id}"
if st.session_state.get("last_scrolled_product") != result_key:
    st.session_state["last_scrolled_product"] = result_key
    st.session_state["scroll_nonce"] += 1
    nonce = st.session_state["scroll_nonce"]
    components.html(
        f"""
        <script>
          /* scroll-nonce-{nonce} */
          (function () {{
            var attempts = 0;
            var timer = setInterval(function () {{
              attempts += 1;
              try {{
                var doc = window.parent.document;
                var el = doc.getElementById("sentify-results");
                if (el && el.getBoundingClientRect().height > 0) {{
                  el.scrollIntoView({{ behavior: "smooth", block: "start" }});
                  var containers = doc.querySelectorAll(
                    'section[data-testid="stMain"], section.main, [data-testid="stAppViewContainer"]'
                  );
                  for (var i = 0; i < containers.length; i++) {{
                    var c = containers[i];
                    if (c.scrollHeight > c.clientHeight + 20) {{
                      var topOffset = el.getBoundingClientRect().top - c.getBoundingClientRect().top + c.scrollTop - 12;
                      c.scrollTo({{ top: Math.max(0, topOffset), behavior: "smooth" }});
                    }}
                  }}
                  clearInterval(timer);
                }}
              }} catch (e) {{
                clearInterval(timer);
              }}
              if (attempts >= 20) {{
                clearInterval(timer);
              }}
            }}, 150);
          }})();
        </script>
        """,
        height=0,
    )
