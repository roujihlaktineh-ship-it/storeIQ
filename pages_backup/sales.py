"""pages/sales.py — تحليل المبيعات"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from utils.translations import t


def show():
    if not st.session_state.get("data_loaded"):
        st.warning("⚠️ الرجاء تحميل البيانات من الصفحة الرئيسية أولاً.")
        return

    orders = st.session_state.orders
    items  = st.session_state.order_items
    completed = orders[orders["status"].str.contains("مكتمل|completed|fulfilled", case=False, na=False)].copy()

    st.markdown(f'<div class="section-title">{t("sales_title")}</div>', unsafe_allow_html=True)

    # ── KPIs ────────────────────────────────────────
    total_rev   = completed["total_amount"].sum()
    total_ord   = len(completed)
    avg_order   = completed["total_amount"].mean()
    cancel_rate = (orders["status"].str.contains("ملغي|cancel", case=False, na=False)).mean() * 100
    return_rate = (orders["status"].str.contains("مرتجع|refund", case=False, na=False)).mean() * 100
    unique_cust = completed["customer_id"].nunique()

    c1,c2,c3,c4,c5,c6 = st.columns(6)
    c1.metric(t("sales_total_rev"),  f"{total_rev:,.0f}")
    c2.metric(t("sales_completed"),   f"{total_ord:,}")
    c3.metric(t("sales_avg_order"),  f"{avg_order:,.1f}")
    c4.metric(t("sales_cancel_rate"),       f"{cancel_rate:.1f}%")
    c5.metric(t("sales_return_rate"),       f"{return_rate:.1f}%")
    c6.metric(t("sales_active_cust"),    f"{unique_cust:,}")

    st.markdown("---")

    # ── فلتر الفترة الزمنية ─────────────────────────
    completed["order_date"] = pd.to_datetime(completed["order_date"])
    min_date = completed["order_date"].min().date()
    max_date = completed["order_date"].max().date()
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        date_from = st.date_input("من تاريخ", min_date, min_value=min_date, max_value=max_date)
    with col_f2:
        date_to   = st.date_input("إلى تاريخ", max_date, min_value=min_date, max_value=max_date)

    mask = (completed["order_date"].dt.date >= date_from) & (completed["order_date"].dt.date <= date_to)
    filtered = completed[mask]

    # ── المبيعات الشهرية ────────────────────────────
    st.markdown('<div class="section-title">📈 المبيعات الشهرية</div>', unsafe_allow_html=True)
    monthly = filtered.copy()
    monthly["month"] = monthly["order_date"].dt.to_period("M").astype(str)
    monthly_agg = monthly.groupby("month").agg(
        revenue=("total_amount","sum"),
        orders=("order_id","count"),
    ).reset_index().sort_values("month")

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=monthly_agg["month"], y=monthly_agg["revenue"],
                         name="الإيرادات", marker_color="#667eea"), secondary_y=False)
    fig.add_trace(go.Scatter(x=monthly_agg["month"], y=monthly_agg["orders"],
                             name="عدد الطلبات", line=dict(color="#f093fb", width=3),
                             mode="lines+markers"), secondary_y=True)
    fig.update_layout(title=t("sales_monthly_chart"), height=380,
                      legend=dict(orientation="h", y=1.1))
    fig.update_yaxes(title_text="الإيرادات", secondary_y=False)
    fig.update_yaxes(title_text="عدد الطلبات", secondary_y=True)
    st.plotly_chart(fig, use_container_width=True)

    # ── 4 مخططات ───────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f'<div class="section-title">{t("sales_by_city")}</div>', unsafe_allow_html=True)
        city_data = filtered.groupby("city")["total_amount"].sum().sort_values(ascending=False).head(10).reset_index()
        fig2 = px.bar(city_data, x="total_amount", y="city", orientation="h",
                      color="total_amount", color_continuous_scale="Purples",
                      labels={"total_amount":"الإيرادات","city":"المدينة"})
        fig2.update_layout(height=350, showlegend=False, coloraxis_showscale=False)
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        st.markdown(f'<div class="section-title">{t("sales_payment")}</div>', unsafe_allow_html=True)
        pay_data = filtered["payment_method"].value_counts().reset_index()
        pay_data.columns = ["method","count"]
        fig3 = px.pie(pay_data, values="count", names="method",
                      color_discrete_sequence=px.colors.qualitative.Set3, hole=0.4)
        fig3.update_layout(height=350)
        st.plotly_chart(fig3, use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:
        st.markdown(f'<div class="section-title">{t("sales_by_dow")}</div>', unsafe_allow_html=True)
        filtered["dow"] = filtered["order_date"].dt.day_name()
        order_days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
        day_ar = {"Monday":"الاثنين","Tuesday":"الثلاثاء","Wednesday":"الأربعاء",
                  "Thursday":"الخميس","Friday":"الجمعة","Saturday":"السبت","Sunday":"الأحد"}
        dow_data = filtered.groupby("dow")["total_amount"].sum().reindex(order_days).fillna(0).reset_index()
        dow_data["dow_ar"] = dow_data["dow"].map(day_ar)
        fig4 = px.bar(dow_data, x="dow_ar", y="total_amount",
                      color="total_amount", color_continuous_scale="Blues",
                      labels={"dow_ar":"اليوم","total_amount":"الإيرادات"})
        fig4.update_layout(height=320, showlegend=False, coloraxis_showscale=False)
        st.plotly_chart(fig4, use_container_width=True)

    with col4:
        st.markdown(f'<div class="section-title">{t("sales_dist")}</div>', unsafe_allow_html=True)
        fig5 = px.histogram(filtered, x="total_amount", nbins=40,
                            color_discrete_sequence=["#667eea"],
                            labels={"total_amount":"قيمة الطلب","count":"العدد"})
        fig5.update_layout(height=320)
        st.plotly_chart(fig5, use_container_width=True)

    # ── تحليل الفئات ─────────────────────────────────
    if items is not None and len(items) > 0:
        st.markdown(f'<div class="section-title">{t("sales_by_cat")}</div>', unsafe_allow_html=True)
        comp_ids = filtered["order_id"].tolist()
        cat_items = items[items["order_id"].isin(comp_ids)]
        if "category" in cat_items.columns:
            cat_data = cat_items.groupby("category").agg(
                revenue=("total_price","sum"),
                units=("quantity","sum"),
            ).reset_index().sort_values("revenue", ascending=False)
            fig6 = px.bar(cat_data, x="category", y="revenue",
                          color="units", color_continuous_scale="Teal",
                          labels={"category":"الفئة","revenue":"الإيرادات","units":"الوحدات"})
            fig6.update_layout(height=350)
            st.plotly_chart(fig6, use_container_width=True)

    # ── جدول أعلى أيام ────────────────────────────────
    st.markdown(f'<div class="section-title">{t("sales_top_days")}</div>', unsafe_allow_html=True)
    top_days = filtered.groupby(filtered["order_date"].dt.date)["total_amount"].sum()\
        .sort_values(ascending=False).head(10).reset_index()
    top_days.columns = ["التاريخ","الإيرادات"]
    top_days["الإيرادات"] = top_days["الإيرادات"].map("{:,.0f}".format)
    st.dataframe(top_days, use_container_width=True, hide_index=True)
