"""
╔══════════════════════════════════════════════════════╗
║   🛒 Smart Store Analytics — مشروع تخرج             ║
║   يدعم: WooCommerce | Shopify | CSV Upload           ║
║   اللغات: العربية | English | Deutsch                ║
╚══════════════════════════════════════════════════════╝
تشغيل: streamlit run app.py
"""

# Load environment variables from .env file
import os
from dotenv import load_dotenv
load_dotenv()

import streamlit as st

st.set_page_config(
    page_title="Smart Store Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session State ──────────────────────────────────────
for key, default in {
    "data_loaded": False,
    "orders": None,
    "order_items": None,
    "customers": None,
    "products": None,
    "rfm": None,
    "chat_history": [],
    "lang": "ar",
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ── CSS ────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem; border-radius: 12px; text-align: center;
        color: white; margin-bottom: 2rem;
    }
    .metric-card {
        background: white; border-radius: 10px; padding: 1.2rem;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
        border-left: 4px solid #667eea;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white; border: none; border-radius: 8px;
        padding: 0.5rem 2rem; font-weight: bold;
    }
    .stButton > button:hover { opacity: 0.85; }
    .section-title {
        font-size: 1.3rem; font-weight: 700; color: #2d3748;
        border-bottom: 3px solid #667eea; padding-bottom: 0.4rem;
        margin: 1.5rem 0 1rem 0;
    }
    .sidebar-logo {
        text-align: center; padding: 1rem;
        background: linear-gradient(135deg, #667eea, #764ba2);
        border-radius: 10px; color: white; margin-bottom: 1rem;
    }
    [data-testid="stMetricValue"] { font-size: 1.4rem; font-weight: 700; }
    /* RTL support for Arabic */
    .rtl { direction: rtl; text-align: right; }
</style>
""", unsafe_allow_html=True)

# ── Translations ───────────────────────────────────────
from utils.translations import t, lang_selector

# ── Sidebar ────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <h2 style="margin:0;">🛒 Smart Store</h2>
        <p style="margin:0; font-size:0.85rem; opacity:0.9;">Analytics Platform</p>
    </div>
    """, unsafe_allow_html=True)

    # 🌍 اختيار اللغة
    st.markdown(f"### {t('language')}")
    lang_selector()

    st.markdown("---")

    # مصدر البيانات
    st.markdown(f"### {t('data_source')}")
    source = st.radio(t("choose_source"), [
        t("csv_upload"),
        t("woo_api"),
        t("shopify_api"),
    ], index=0)

    st.markdown("---")

    # التنقل
    st.markdown(f"### {t('navigation')}")
    pages_list = [
        t("page_home"),
        t("page_sales"),
        t("page_rfm"),
        t("page_cluster"),
        t("page_forecast"),
        t("page_anomaly"),
        t("page_recommend"),
        t("page_chatbot"),
    ]
    page = st.selectbox(t("go_to"), pages_list)

    # ملخص البيانات
    if st.session_state.data_loaded:
        st.markdown("---")
        st.success(t("data_loaded"))
        orders = st.session_state.orders
        completed = orders[orders["status"].str.contains(
            "مكتمل|completed|fulfilled", case=False, na=False
        )]
        st.markdown(f"""
        <small>
        🧾 {t('orders')}: <b>{len(orders):,}</b><br>
        💰 {t('revenue')}: <b>{completed['total_amount'].sum():,.0f}</b><br>
        👥 {t('customers')}: <b>{orders['customer_id'].nunique():,}</b>
        </small>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.caption(t("footer"))

# ── Router ─────────────────────────────────────────────
from pages_backup import home, sales, customers_rfm, clustering, forecasting, anomaly, recommendations, chatbot

if page == t("page_home"):
    # ── Main Content (Home Page) ───────────────────────────────────────
    st.markdown(f"""
    <div class="main-header">
        <h1>🛒 {t('app_title')}</h1>
        <p style="font-size:1.1rem; margin:0;">{t('app_subtitle')}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    ### {t('navigation')}
    **{t('welcome_message')}**

    Select a page from the sidebar to get started.
    """)

    st.markdown("---")
    c1,c2,c3,c4 = st.columns(4)
    feats = [
        ("📊", t("feat_sales"),     t("feat_sales_desc")),
        ("👥", t("feat_customers"), t("feat_customers_desc")),
        ("📈", t("feat_forecast"),  t("feat_forecast_desc")),
        ("🔍", t("feat_anomaly"),   t("feat_anomaly_desc")),
    ]
    for col,(icon,title,desc) in zip([c1,c2,c3,c4], feats):
        col.markdown(f"""
        <div class="metric-card" style="text-align:center;">
            <div style="font-size:2rem;">{icon}</div>
            <b>{title}</b><br>
            <small style="color:#718096;">{desc}</small>
        </div>
        """, unsafe_allow_html=True)

    # Show home page content (file uploads)
    home.show(source)

elif page == t("page_sales"):    sales.show()
elif page == t("page_rfm"):      customers_rfm.show()
elif page == t("page_cluster"):  clustering.show()
elif page == t("page_forecast"): forecasting.show()
elif page == t("page_anomaly"):  anomaly.show()
elif page == t("page_recommend"):recommendations.show()
elif page == t("page_chatbot"):  chatbot.show()