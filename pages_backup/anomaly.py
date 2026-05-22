"""pages/anomaly.py — كشف الشذوذ"""

import streamlit as st
import pandas as pd
import numpy as np
from utils.translations import t
import plotly.express as px
import plotly.graph_objects as go
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


def show():
    if not st.session_state.get("data_loaded"):
        st.warning(t("chat_warn_no_data"))
        return

    orders = st.session_state.orders.copy()
    orders["order_date"] = pd.to_datetime(orders["order_date"])
    completed = orders[orders["status"].str.contains("مكتمل|completed|fulfilled", case=False, na=False)].copy()

    st.markdown('<div class="section-title">🔍 كشف الشذوذ — Anomaly Detection</div>', unsafe_allow_html=True)

    st.info("""
    **Isolation Forest** يكتشف الطلبات الشاذة (غير الطبيعية) مثل:
    - 💰 طلبات بقيم مرتفعة جداً أو منخفضة جداً
    - 🔁 زبائن بعدد طلبات غير طبيعي
    - 📅 ارتفاع مفاجئ في المبيعات (spike)
    """)

    # ── إعدادات ──────────────────────────────────────
    col1, col2 = st.columns(2)
    with col1:
        contamination = st.slider("نسبة الشذوذ المتوقعة:", 0.01, 0.15, 0.05, 0.01,
                                  help="النسبة المئوية للطلبات المتوقع أنها شاذة")
    with col2:
        features = st.multiselect("المتغيرات للكشف:", ["total_amount"], default=["total_amount"])

    # إضافة features إضافية
    completed["month"] = completed["order_date"].dt.month
    completed["dow"]   = completed["order_date"].dt.dayofweek

    extra_feats = st.multiselect("متغيرات إضافية:", ["month","dow"], default=[])
    all_feats = features + extra_feats
    all_feats = [f for f in all_feats if f in completed.columns]

    if not all_feats:
        st.error("❌ اختر متغيراً واحداً على الأقل.")
        return

    # ── تدريب Isolation Forest ───────────────────────
    X = completed[all_feats].dropna()
    scaler = StandardScaler()
    X_sc = scaler.fit_transform(X)

    iso = IsolationForest(contamination=contamination, random_state=42)
    preds = iso.fit_predict(X_sc)
    scores = iso.decision_function(X_sc)

    completed_clean = completed.loc[X.index].copy()
    completed_clean["anomaly"]       = preds          # -1 = شاذ, 1 = طبيعي
    completed_clean["anomaly_score"] = scores
    completed_clean["نوع"]           = completed_clean["anomaly"].map({1:"طبيعي ✅", -1:"شاذ ⚠️"})

    normal    = completed_clean[completed_clean["anomaly"] == 1]
    anomalies = completed_clean[completed_clean["anomaly"] == -1]

    # ── KPIs ─────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🔍 طلبات شاذة",      f"{len(anomalies):,}")
    c2.metric("✅ طلبات طبيعية",     f"{len(normal):,}")
    c3.metric("📊 نسبة الشذوذ",      f"{len(anomalies)/len(completed_clean)*100:.1f}%")
    c4.metric("💰 متوسط قيمة الشاذة",f"{anomalies['total_amount'].mean():,.0f}")

    st.markdown("---")

    # ── مخطط التشتت ─────────────────────────────────
    st.markdown('<div class="section-title">📍 توزيع الطلبات الشاذة عبر الزمن</div>', unsafe_allow_html=True)
    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(
        x=normal["order_date"], y=normal["total_amount"],
        mode="markers", name="طبيعي ✅",
        marker=dict(color="#667eea", size=4, opacity=0.4),
    ))
    fig1.add_trace(go.Scatter(
        x=anomalies["order_date"], y=anomalies["total_amount"],
        mode="markers", name="شاذ ⚠️",
        marker=dict(color="#fc8181", size=10, symbol="x", opacity=0.9),
    ))
    fig1.update_layout(
        title="الطلبات الشاذة عبر الزمن",
        xaxis_title="التاريخ", yaxis_title="قيمة الطلب",
        height=400, hovermode="closest",
    )
    st.plotly_chart(fig1, use_container_width=True)

    # ── توزيع Anomaly Score ──────────────────────────
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-title">📊 توزيع Anomaly Score</div>', unsafe_allow_html=True)
        fig2 = go.Figure()
        fig2.add_trace(go.Histogram(
            x=normal["anomaly_score"], name="طبيعي", marker_color="#667eea",
            opacity=0.7, nbinsx=30,
        ))
        fig2.add_trace(go.Histogram(
            x=anomalies["anomaly_score"], name="شاذ", marker_color="#fc8181",
            opacity=0.7, nbinsx=10,
        ))
        fig2.update_layout(barmode="overlay", height=320,
                           xaxis_title="Anomaly Score",
                           legend=dict(orientation="h"))
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">🏙️ توزيع الشذوذ حسب المدينة</div>', unsafe_allow_html=True)
        if "city" in completed_clean.columns:
            city_anom = completed_clean.groupby(["city","نوع"]).size().reset_index(name="count")
            fig3 = px.bar(city_anom, x="city", y="count", color="نوع",
                          color_discrete_map={"طبيعي ✅":"#667eea","شاذ ⚠️":"#fc8181"},
                          barmode="group", labels={"city":"المدينة","count":"العدد"})
            fig3.update_layout(height=320, legend=dict(orientation="h", y=1.1))
            st.plotly_chart(fig3, use_container_width=True)

    # ── Box Plot ─────────────────────────────────────
    st.markdown('<div class="section-title">📦 مقارنة قيم الطلبات</div>', unsafe_allow_html=True)
    fig4 = px.box(completed_clean, x="نوع", y="total_amount", color="نوع",
                  color_discrete_map={"طبيعي ✅":"#667eea","شاذ ⚠️":"#fc8181"},
                  labels={"total_amount":"قيمة الطلب"},
                  points="outliers")
    fig4.update_layout(height=350, showlegend=False)
    st.plotly_chart(fig4, use_container_width=True)

    # ── جدول الطلبات الشاذة ──────────────────────────
    st.markdown('<div class="section-title">⚠️ تفاصيل الطلبات الشاذة</div>', unsafe_allow_html=True)
    show_cols = ["order_id","customer_id","order_date","total_amount","status","city","anomaly_score"]
    show_cols = [c for c in show_cols if c in anomalies.columns]
    anom_display = anomalies[show_cols].copy()
    anom_display["anomaly_score"] = anom_display["anomaly_score"].round(4)
    anom_display = anom_display.sort_values("anomaly_score").rename(columns={
        "order_id":"رقم الطلب","customer_id":"معرف الزبون",
        "order_date":"التاريخ","total_amount":"القيمة",
        "status":"الحالة","city":"المدينة","anomaly_score":"درجة الشذوذ",
    })
    st.dataframe(anom_display, use_container_width=True, hide_index=True)

    # تنزيل
    csv = anom_display.to_csv(index=False, encoding="utf-8-sig")
    st.download_button("⬇️ تنزيل الطلبات الشاذة (CSV)", csv,
                       "anomalies.csv", "text/csv")

