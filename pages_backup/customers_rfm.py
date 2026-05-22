"""pages/customers_rfm.py — تحليل RFM"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def show():
    if not st.session_state.get("data_loaded"):
        st.warning("⚠️ الرجاء تحميل البيانات من الصفحة الرئيسية أولاً.")
        return

    orders = st.session_state.orders
    completed = orders[orders["status"].str.contains("مكتمل|completed|fulfilled", case=False, na=False)].copy()
    completed["order_date"] = pd.to_datetime(completed["order_date"])

    st.markdown('<div class="section-title">👥 تحليل RFM للزبائن</div>', unsafe_allow_html=True)

    st.info("""
    **RFM = Recency × Frequency × Monetary**  
    - 🕐 **Recency**: كم يوم منذ آخر شراء  
    - 🔁 **Frequency**: عدد مرات الشراء  
    - 💰 **Monetary**: إجمالي الإنفاق
    """)

    # ── حساب RFM ────────────────────────────────────
    snapshot = completed["order_date"].max() + pd.Timedelta(days=1)
    rfm = completed.groupby("customer_id").agg(
        Recency   = ("order_date",    lambda x: (snapshot - x.max()).days),
        Frequency = ("order_id",      "count"),
        Monetary  = ("total_amount",  "sum"),
    ).reset_index()

    rfm["R"] = pd.qcut(rfm["Recency"],   5, labels=[5,4,3,2,1]).astype(int)
    rfm["F"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1,2,3,4,5]).astype(int)
    rfm["M"] = pd.qcut(rfm["Monetary"],  5, labels=[1,2,3,4,5]).astype(int)
    rfm["RFM_Score"] = rfm["R"] + rfm["F"] + rfm["M"]

    def segment(s):
        if s >= 13: return "VIP 🥇"
        elif s >= 10: return "مخلص 💚"
        elif s >= 7:  return "عادي 🔵"
        elif s >= 4:  return "خامل 🟡"
        else:         return "مفقود 🔴"

    rfm["الشريحة"] = rfm["RFM_Score"].apply(segment)

    # ── KPIs ─────────────────────────────────────────
    seg_counts = rfm["الشريحة"].value_counts()
    cols = st.columns(len(seg_counts))
    colors = {"VIP 🥇":"🥇","مخلص 💚":"💚","عادي 🔵":"🔵","خامل 🟡":"🟡","مفقود 🔴":"🔴"}
    for i, (seg, cnt) in enumerate(seg_counts.items()):
        pct = cnt / len(rfm) * 100
        cols[i].metric(seg, f"{cnt:,}", f"{pct:.1f}%")

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-title">🥧 توزيع الشرائح</div>', unsafe_allow_html=True)
        fig1 = px.pie(
            seg_counts.reset_index(), values="count", names="الشريحة",
            color_discrete_sequence=["#FFD700","#4CAF50","#2196F3","#FF9800","#F44336"],
            hole=0.45,
        )
        fig1.update_traces(textposition="outside", textinfo="percent+label")
        fig1.update_layout(height=380, showlegend=False)
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">💰 متوسط الإنفاق لكل شريحة</div>', unsafe_allow_html=True)
        seg_monetary = rfm.groupby("الشريحة")["Monetary"].mean().sort_values(ascending=False).reset_index()
        fig2 = px.bar(seg_monetary, x="الشريحة", y="Monetary",
                      color="الشريحة",
                      color_discrete_sequence=["#FFD700","#4CAF50","#2196F3","#FF9800","#F44336"],
                      labels={"Monetary":"متوسط الإنفاق"})
        fig2.update_layout(height=380, showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

    # ── Scatter RFM ─────────────────────────────────
    st.markdown('<div class="section-title">🔬 تحليل Frequency × Monetary</div>', unsafe_allow_html=True)
    fig3 = px.scatter(
        rfm, x="Frequency", y="Monetary", color="الشريحة", size="RFM_Score",
        hover_data=["customer_id","Recency"],
        color_discrete_sequence=["#FFD700","#4CAF50","#2196F3","#FF9800","#F44336"],
        labels={"Frequency":"تكرار الشراء","Monetary":"إجمالي الإنفاق"},
    )
    fig3.update_layout(height=400)
    st.plotly_chart(fig3, use_container_width=True)

    # ── Heatmap R vs F ───────────────────────────────
    st.markdown('<div class="section-title">🗺️ خريطة R × F</div>', unsafe_allow_html=True)
    heat = rfm.groupby(["R","F"])["Monetary"].mean().reset_index()
    heat_pivot = heat.pivot(index="R", columns="F", values="Monetary").fillna(0)
    fig4 = px.imshow(heat_pivot, color_continuous_scale="Purples",
                     labels={"x":"Frequency Score","y":"Recency Score","color":"Avg Monetary"},
                     title="متوسط الإنفاق حسب درجة R و F")
    fig4.update_layout(height=350)
    st.plotly_chart(fig4, use_container_width=True)

    # ── جدول الزبائن ─────────────────────────────────
    st.markdown('<div class="section-title">📋 جدول تفصيلي للزبائن</div>', unsafe_allow_html=True)

    seg_filter = st.multiselect("فلتر الشريحة:", rfm["الشريحة"].unique().tolist(),
                                default=rfm["الشريحة"].unique().tolist())
    filtered_rfm = rfm[rfm["الشريحة"].isin(seg_filter)].copy()
    filtered_rfm["Monetary"] = filtered_rfm["Monetary"].map("{:,.0f}".format)
    filtered_rfm = filtered_rfm[["customer_id","Recency","Frequency","Monetary","RFM_Score","الشريحة"]]
    filtered_rfm.columns = ["معرف الزبون","آخر شراء (أيام)","عدد الطلبات","إجمالي الإنفاق","RFM Score","الشريحة"]
    st.dataframe(filtered_rfm, use_container_width=True, hide_index=True)

    # تخزين rfm في session للاستخدام في صفحة الكلاسترات
    st.session_state.rfm = rfm

