"""Shared CSS styling, modal helpers, and scroll/clipboard JS for Sentify's Streamlit UI."""

from __future__ import annotations

import streamlit as st
import streamlit.components.v1 as components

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
    @keyframes heroFlow {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    @keyframes sentifyFadeUp {
        0% { opacity: 0; transform: translateY(14px); }
        100% { opacity: 1; transform: translateY(0); }
    }
    .sentify-hero {
        background: linear-gradient(125deg, #0B2239 0%, #123B5D 48%, #14A098 100%);
        background-size: 200% 200%;
        animation: sentifyFadeUp 0.55s cubic-bezier(0.22, 1, 0.36, 1), heroFlow 9s ease-in-out infinite;
        color: white;
        padding: 1.6rem 2rem;
        border-radius: 16px;
        margin-bottom: 1.2rem;
        box-shadow: 0 8px 24px rgba(11, 34, 57, 0.16);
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
        animation: sentifyFadeUp 0.45s cubic-bezier(0.22, 1, 0.36, 1);
        transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.22s ease;
    }
    .verdict-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 26px rgba(11, 34, 57, 0.18);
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
        animation: sentifyFadeUp 0.55s cubic-bezier(0.22, 1, 0.36, 1);
        transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.2s ease, box-shadow 0.22s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        border-color: #14A098;
        box-shadow: 0 8px 20px rgba(20, 160, 152, 0.14);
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
        animation: sentifyFadeUp 0.5s cubic-bezier(0.22, 1, 0.36, 1);
        transition: box-shadow 0.22s ease;
    }
    .insight-box:hover {
        box-shadow: 0 6px 18px rgba(11, 34, 57, 0.08);
    }
    .section-title {
        color: #0B2239;
        font-size: 1.18rem;
        font-weight: 800;
        margin: 1.1rem 0 0.5rem 0;
    }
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
    div.stButton > button > div,
    div.stButton > button p,
    div.stButton > button span {
        position: relative;
        z-index: 2;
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
        .sentify-hero, .verdict-card, .kpi-card, .insight-box,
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


def inject_custom_css() -> None:
    """Inject Sentify's responsive styles and venom animations."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def is_legacy_streamlit_host() -> bool:
    """Detect the legacy Streamlit Cloud host used by pre-v1.0.1 installed APKs."""
    try:
        headers = st.context.headers
        host_values = " ".join(
            str(headers.get(name, ""))
            for name in (
                "host",
                "x-forwarded-host",
                "origin",
                "referer",
                "Host",
                "X-Forwarded-Host",
                "Origin",
                "Referer",
            )
        ).lower()
        return "streamlit.app" in host_values
    except Exception:  # noqa: BLE001 - headers unavailable in bare AppTest mode
        return False


def render_copy_link_button(url: str) -> None:
    """Render a hidden-URL Copy Link button that confirms once copied."""
    html = f"""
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
        const url = "{url}";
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
    components.html(html, height=58, scrolling=False)


def scroll_to_element(element_id: str, nonce: int) -> None:
    """Smoothly scroll Streamlit's active scroll container to an HTML anchor."""
    components.html(
        f"""
        <script>
          /* scroll-{element_id}-{nonce} */
          (function () {{
            var attempts = 0;
            var timer = setInterval(function () {{
              attempts += 1;
              try {{
                var doc = window.parent.document;
                var el = doc.getElementById("{element_id}");
                if (el) {{
                  el.scrollIntoView({{ behavior: "smooth", block: "start" }});
                  var winTop = el.getBoundingClientRect().top + (window.parent.scrollY || 0) - 12;
                  window.parent.scrollTo({{ top: Math.max(0, winTop), behavior: "smooth" }});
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
            }}, 100);
          }})();
        </script>
        """,
        height=0,
    )
