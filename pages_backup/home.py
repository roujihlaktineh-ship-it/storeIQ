"""pages/home.py — الصفحة الرئيسية + تحميل البيانات"""

import streamlit as st
import pandas as pd
from utils.data_loader import load_from_csv, load_from_woocommerce, load_from_shopify, generate_sample_data
from utils.translations import t


def show(source):
    st.markdown(f"""
    <div class="main-header">
        <h1>🛒 {t('app_title')}</h1>
        <p style="font-size:1.1rem; margin:0;">{t('app_subtitle')}</p>
        <p style="font-size:0.9rem; opacity:0.85; margin:0;">{t('app_supports')}</p>
    </div>
    """, unsafe_allow_html=True)

    # مميزات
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

    st.markdown("---")

    csv_label  = t("csv_upload")
    woo_label  = t("woo_api")
    shop_label = t("shopify_api")

    # ── CSV ─────────────────────────────────────────────
    if source == csv_label:
        st.markdown(f'<div class="section-title">{t("home_upload_title")}</div>', unsafe_allow_html=True)
        st.info(f"""
**{t('home_mandatory_file')}**  
{t('home_optional_files')}  
{t('home_auto_generate')}
        """)

        with st.expander(t("home_show_columns"), expanded=False):
            st.markdown("""
            **orders.csv:**
            ```
            order_id | customer_id | order_date | status | total_amount | payment_method | city
            ```
            **order_items.csv:**
            ```
            order_id | product_id | product_name | category | quantity | unit_price | total_price
            ```
            """)

        col1,col2 = st.columns(2)
        with col1:
            orders_file = st.file_uploader(t("home_upload_orders"),    type=["csv","xlsx"], key="ord")
            items_file  = st.file_uploader(t("home_upload_items"),     type=["csv","xlsx"], key="itm")
        with col2:
            cust_file   = st.file_uploader(t("home_upload_customers"), type=["csv","xlsx"], key="cst")
            prod_file   = st.file_uploader(t("home_upload_products"),  type=["csv","xlsx"], key="prd")

        col_b1,col_b2 = st.columns(2)
        with col_b1:
            if st.button(t("home_analyze_btn"), use_container_width=True):
                if orders_file is None:
                    st.error(t("home_missing_orders"))
                else:
                    with st.spinner(t("loading")):
                        o,i,c,p,err = load_from_csv(orders_file,items_file,cust_file,prod_file)
                    if err: st.error(f"{t('error')}: {err}")
                    else:   _save(o,i,c,p)

        with col_b2:
            if st.button(t("home_demo_btn"), use_container_width=True):
                with st.spinner(t("loading")):
                    o,i,c,p = generate_sample_data()
                _save(o,i,c,p)
                st.success(t("home_demo_loaded"))

    # ── WooCommerce ────────────────────────────────────
    elif source == woo_label:
        st.markdown(f'<div class="section-title">{t("woo_api")}</div>', unsafe_allow_html=True)
        store_url = st.text_input("🌐 Store URL", placeholder="https://mystore.com")
        col1,col2 = st.columns(2)
        with col1: ck = st.text_input("🔑 Consumer Key",    type="password", placeholder="ck_xxx")
        with col2: cs = st.text_input("🔐 Consumer Secret", type="password", placeholder="cs_xxx")
        max_ord = st.slider("Max orders", 100, 5000, 500, 100)
        if st.button("🔗 Connect & Analyze", use_container_width=True):
            if not all([store_url,ck,cs]): st.error(t("error"))
            else:
                o,i,c,p,err = load_from_woocommerce(store_url,ck,cs,max_ord)
                if err: st.error(err)
                else:   _save(o,i,c,p)

    # ── Shopify ────────────────────────────────────────
    elif source == shop_label:
        st.markdown(f'<div class="section-title">{t("shopify_api")}</div>', unsafe_allow_html=True)
        shop_url = st.text_input("🌐 Store URL", placeholder="mystore.myshopify.com")
        token    = st.text_input("🔑 Access Token", type="password", placeholder="shpat_xxx")
        max_ord  = st.slider("Max orders", 100, 5000, 500, 100)
        if st.button("🔗 Connect & Analyze", use_container_width=True):
            if not all([shop_url,token]): st.error(t("error"))
            else:
                o,i,c,p,err = load_from_shopify(shop_url,token,max_ord)
                if err: st.error(err)
                else:   _save(o,i,c,p)

    # ── ملخص البيانات ─────────────────────────────────
    if st.session_state.get("data_loaded"):
        _show_summary()


def _save(orders,items,customers,products):
    st.session_state.orders      = orders
    st.session_state.order_items = items
    st.session_state.customers   = customers
    st.session_state.products    = products
    st.session_state.data_loaded = True
    st.success(t("home_data_success"))


def _show_summary():
    orders    = st.session_state.orders
    completed = orders[orders["status"].str.contains("مكتمل|completed|fulfilled",case=False,na=False)]
    st.markdown("---")
    st.markdown(f'<div class="section-title">{t("home_data_summary")}</div>', unsafe_allow_html=True)

    c1,c2,c3,c4,c5 = st.columns(5)
    c1.metric(t("home_total_orders"),     f"{len(orders):,}")
    c2.metric(t("home_completed_orders"), f"{len(completed):,}")
    c3.metric(t("home_total_revenue"),    f"{completed['total_amount'].sum():,.0f}")
    c4.metric(t("home_total_customers"),  f"{orders['customer_id'].nunique():,}")
    c5.metric(t("home_period"), f"{orders['order_date'].min().year} - {orders['order_date'].max().year}")

    with st.expander(t("preview_data"), expanded=False):
        st.dataframe(orders.head(10), use_container_width=True)
