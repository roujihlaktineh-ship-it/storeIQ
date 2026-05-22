"""pages/clustering.py — K-Means تقسيم الزبائن"""

import streamlit as st
import pandas as pd
import numpy as np
from utils.translations import t
import plotly.express as px
import plotly.graph_objects as go
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score


def show():
    if not st.session_state.get("data_loaded"):
        st.warning(t("chat_warn_no_data"))
        return

    orders = st.session_state.orders
    completed = orders[orders["status"].str.contains("مكتمل|completed|fulfilled", case=False, na=False)].copy()
    completed["order_date"] = pd.to_datetime(completed["order_date"])

    st.markdown('<div class="section-title">🤖 تقسيم الزبائن — K-Means Clustering</div>', unsafe_allow_html=True)

    st.info("""
    **K-Means** يقسّم الزبائن إلى مجموعات متشابهة بناءً على سلوكهم الشرائي.  
    النظام يحسب تلقائياً أفضل عدد كلاسترات باستخدام **Elbow Method** و **Silhouette Score**.
    """)

    # ── حساب RFM ────────────────────────────────────
    snapshot = completed["order_date"].max() + pd.Timedelta(days=1)
    rfm = completed.groupby("customer_id").agg(
        Recency   = ("order_date",   lambda x: (snapshot - x.max()).days),
        Frequency = ("order_id",     "count"),
        Monetary  = ("total_amount", "sum"),
    ).reset_index()

    # إعداد البيانات
    X = rfm[["Recency","Frequency","Monetary"]].copy()
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # ── اختيار K ────────────────────────────────────
    st.markdown('<div class="section-title">📐 تحديد عدد الكلاسترات</div>', unsafe_allow_html=True)
    k_choice = st.slider("اختر عدد الكلاسترات (K):", 2, 8, 4)

    col1, col2 = st.columns(2)

    # Elbow
    inertias, silhouettes = [], []
    k_range = range(2, 9)
    for k in k_range:
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = km.fit_predict(X_scaled)
        inertias.append(km.inertia_)
        silhouettes.append(silhouette_score(X_scaled, labels))

    with col1:
        fig_elbow = go.Figure()
        fig_elbow.add_trace(go.Scatter(
            x=list(k_range), y=inertias,
            mode="lines+markers", name="Inertia",
            line=dict(color="#667eea", width=3),
            marker=dict(size=10),
        ))
        fig_elbow.add_vline(x=k_choice, line_dash="dash", line_color="#f093fb",
                            annotation_text=f"K={k_choice}")
        fig_elbow.update_layout(title="Elbow Method", xaxis_title="K",
                                yaxis_title="Inertia", height=320)
        st.plotly_chart(fig_elbow, use_container_width=True)

    with col2:
        fig_sil = go.Figure()
        fig_sil.add_trace(go.Bar(
            x=list(k_range), y=silhouettes,
            marker_color=["#667eea" if k != k_choice else "#f093fb" for k in k_range],
        ))
        fig_sil.update_layout(title="Silhouette Score (أعلى = أفضل)",
                              xaxis_title="K", yaxis_title="Score", height=320)
        st.plotly_chart(fig_sil, use_container_width=True)

    best_k_sil = list(k_range)[silhouettes.index(max(silhouettes))]
    st.success(f"✅ أفضل K حسب Silhouette Score: **{best_k_sil}**  |  K المختار: **{k_choice}**")

    # ── تدريب النموذج ────────────────────────────────
    kmeans = KMeans(n_clusters=k_choice, random_state=42, n_init=10)
    rfm["Cluster"] = kmeans.fit_predict(X_scaled)

    cluster_colors = px.colors.qualitative.Set2[:k_choice]

    # ── PCA للتصور ──────────────────────────────────
    st.markdown('<div class="section-title">🗺️ تصور الكلاسترات (PCA)</div>', unsafe_allow_html=True)
    pca = PCA(n_components=2)
    X_pca = pca.fit_transform(X_scaled)
    rfm["PC1"] = X_pca[:, 0]
    rfm["PC2"] = X_pca[:, 1]

    fig_pca = px.scatter(
        rfm, x="PC1", y="PC2",
        color=rfm["Cluster"].astype(str),
        hover_data=["customer_id","Recency","Frequency","Monetary"],
        color_discrete_sequence=cluster_colors,
        labels={"color":"الكلاستر"},
        title="توزيع الزبائن (PCA 2D)",
    )
    fig_pca.update_layout(height=420)
    st.plotly_chart(fig_pca, use_container_width=True)

    # ── ملخص الكلاسترات ──────────────────────────────
    st.markdown('<div class="section-title">📊 ملخص الكلاسترات</div>', unsafe_allow_html=True)
    summary = rfm.groupby("Cluster").agg(
        عدد_الزبائن=("customer_id","count"),
        متوسط_Recency=("Recency","mean"),
        متوسط_Frequency=("Frequency","mean"),
        متوسط_Monetary=("Monetary","mean"),
    ).round(1).reset_index()
    summary.columns = ["الكلاستر","عدد الزبائن","متوسط آخر شراء (أيام)","متوسط عدد الطلبات","متوسط الإنفاق"]
    st.dataframe(summary, use_container_width=True, hide_index=True)

    # ── Radar Chart ──────────────────────────────────
    st.markdown('<div class="section-title">🕸️ مقارنة الكلاسترات</div>', unsafe_allow_html=True)
    categories = ["Recency","Frequency","Monetary"]
    fig_radar = go.Figure()
    for cl in sorted(rfm["Cluster"].unique()):
        sub = rfm[rfm["Cluster"] == cl]
        vals = [sub["Recency"].mean(), sub["Frequency"].mean(), sub["Monetary"].mean()]
        # تطبيع للعرض
        norm = [v / rfm[c].max() for v, c in zip(vals, categories)]
        norm.append(norm[0])
        fig_radar.add_trace(go.Scatterpolar(
            r=norm, theta=categories + [categories[0]],
            fill="toself", name=f"Cluster {cl}",
            line_color=cluster_colors[cl % len(cluster_colors)],
        ))
    fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0,1])),
                            height=400, title="مقارنة خصائص الكلاسترات (normalized)")
    st.plotly_chart(fig_radar, use_container_width=True)

    # ── Box Plots ────────────────────────────────────
    col1, col2, col3 = st.columns(3)
    for col, metric, label in zip(
        [col1, col2, col3],
        ["Recency","Frequency","Monetary"],
        ["Recency (أيام)","Frequency (طلبات)","Monetary (إنفاق)"]
    ):
        fig_box = px.box(rfm, x=rfm["Cluster"].astype(str), y=metric,
                         color=rfm["Cluster"].astype(str),
                         color_discrete_sequence=cluster_colors,
                         labels={"x":"الكلاستر","y":label,"color":""},
                         title=label)
        fig_box.update_layout(height=300, showlegend=False)
        col.plotly_chart(fig_box, use_container_width=True)

