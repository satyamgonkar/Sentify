"""Sentify — URL-Only E-Commerce Product Sentiment & Rating Analyzer (Streamlit)."""

from __future__ import annotations

import os

import matplotlib.pyplot as plt
import streamlit as st
from dotenv import load_dotenv

from src.analyzer import analyze_product
from src.cache import SentifyCache
from src.fetchers.base import FetchError
from src.fetchers.live_api import LiveAPIAdapter
from src.gemini_insights import DEFAULT_GEMINI_MODEL, generate_gemini_insight
from src.ui import (
    inject_custom_css,
    is_legacy_streamlit_host,
    render_copy_link_button,
    scroll_to_element,
)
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

inject_custom_css()

# Initialize shared resources
@st.cache_resource
def _get_cache() -> SentifyCache:
    return SentifyCache()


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

live_api = LiveAPIAdapter(api_key=active_serpapi_key)


LATEST_APK_DIRECT_URL = "https://github.com/satyamgonkar/Sentify/releases/download/v1.0.4/Sentify.apk"


@st.dialog("Update Available (v1.0.4)")
def show_update_dialog() -> None:
    """Prompt users on the old v1.0.0 APK / legacy host to install the new APK."""
    st.markdown(
        f"""
        <div style="text-align:center;margin-bottom:0.85rem;">
            <p style="font-size:1.05rem;color:#0B2239;margin:0 0 0.4rem 0;">
                <b>New Sentify APK is ready! 🚀</b>
            </p>
            <p style="font-size:0.9rem;color:#64748B;margin:0;">
                You're running an older version of Sentify. Update to <b>v1.0.4</b> for the latest, cleanest app experience.
                <br><span style="font-size:0.82rem;">(If Android asks, uninstall the old app once before installing the update.)</span>
            </p>
        </div>
        <a href="{LATEST_APK_DIRECT_URL}" target="_blank" rel="noopener noreferrer" class="venom-btn venom-primary">
            ⬇️&nbsp;&nbsp;Download Sentify APK (v1.0.4)
        </a>
        """,
        unsafe_allow_html=True,
    )
    render_copy_link_button(LATEST_APK_DIRECT_URL)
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
    if is_legacy_streamlit_host():
        show_update_dialog()
    else:
        show_support_dialog()

# --- Hero Header ---
st.markdown(
    """
    <div class="sentify-hero">
        <h1>Sentify — Product Sentiment &amp; Rating Analyzer</h1>
        <p>Paste an Amazon or Flipkart product link → Detect platform → Score review sentiment → Spot mismatches &amp; complaints → Get a clear <b>GOOD / AVERAGE / WASTE</b> verdict.</p>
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
        "Product Link (Amazon / Flipkart)",
        value=st.session_state["product_url"],
        placeholder="ENTER THE LINK",
        key="url_widget",
    )
with btn_col:
    analyze_clicked = st.button("Analyze Product", type="primary", width="stretch")

if analyze_clicked:
    st.session_state["product_url"] = url_text
    st.session_state["run_analysis"] = bool((url_text or "").strip())
    st.session_state["last_scrolled_product"] = ""

action_l, action_r = st.columns([4.8, 1.2], vertical_alignment="center")
with action_l:
    if bool((url_text or "").strip()) or bool(st.session_state["run_analysis"] and st.session_state["product_url"].strip()):
        if st.button("↩ Clear Link", key="reset_to_demos_btn"):
            st.session_state["product_url"] = ""
            st.session_state["run_analysis"] = False
            st.session_state["last_scrolled_product"] = ""
            st.rerun()
with action_r:
    if st.button("💙 Support Us", key="open_support_btn", width="stretch"):
        show_support_dialog()

st.divider()

# --- Execution Flow ---
st.markdown('<div id="sentify-searching" style="scroll-margin-top:14px;height:1px;"></div>', unsafe_allow_html=True)

if analyze_clicked and bool((url_text or "").strip()):
    st.session_state["scroll_nonce"] += 1
    scroll_to_element("sentify-searching", st.session_state["scroll_nonce"])

target_url = st.session_state["product_url"].strip()
if not st.session_state["run_analysis"] or not target_url:
    st.markdown(
        """
        <div class="insight-box">
            <b>Ready to analyze!</b> Paste an Amazon or Flipkart product link above and tap
            <b>Analyze Product</b> to run the full sentiment &amp; rating pipeline.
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

# Step 3: Fetch reviews (Live SQLite Cache -> Live API)
bundle = cache.get_bundle(parsed.platform, parsed.product_id or "")
if bundle is None:
    try:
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
        force_refresh=False,
    )

# --- Product Header ---
source_label = "Cached" if bundle.data_source == "cache" else "Live"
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
    scroll_to_element("sentify-results", st.session_state["scroll_nonce"])
