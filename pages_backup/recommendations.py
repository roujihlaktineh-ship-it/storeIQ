"""pages/recommendations.py — توصية المنتجات"""

import streamlit as st
import pandas as pd
import numpy as np
from utils.translations import t
import plotly.express as px
import plotly.graph_objects as go
from itertools import combinations
from collections import Counter


def show():
    if not st.session_state.get("data_loaded"):
        st.warning(t("chat_warn_no_data"))
        return

    items  = st.session_state.order_items
    orders = st.session_state.orders

    st.markdown('<div class="section-title">🎯 توصية المنتجات</div>', unsafe_allow_html=True)

    if items is None or len(items) == 0:
        st.error("❌ لا توجد بيانات عناصر الطلبات (order_items).")
        return

    # التحقق من وجود الأعمدة المطلوبة
    required_columns = ["product_name", "total_price", "quantity", "category", "order_id"]
    missing_columns = [col for col in required_columns if col not in items.columns]
    if missing_columns:
        st.error(f"❌ أعمدة مفقودة في البيانات: {', '.join(missing_columns)}")
        st.info(f"الأعمدة المتاحة: {', '.join(items.columns.tolist())}")
        return

    st.info("""
    **يشمل هذا القسم:**
    - 📦 أفضل المنتجات مبيعاً
    - 🛒 Market Basket Analysis — المنتجات التي تُشترى معاً
    - 🔁 توصية المنتجات لكل زبون
    - 📈 تحليل فئات المنتجات
    """)

    # ── أفضل المنتجات ────────────────────────────────
    st.markdown('<div class="section-title">🏆 أفضل المنتجات مبيعاً</div>', unsafe_allow_html=True)

    top_n = st.slider("عدد المنتجات:", 5, 30, 10)

    col1, col2 = st.columns(2)

    with col1:
        top_rev = items.groupby("product_name")["total_price"].sum()\
                       .sort_values(ascending=False).head(top_n).reset_index()
        fig1 = px.bar(top_rev, x="total_price", y="product_name", orientation="h",
                      color="total_price", color_continuous_scale="Blues",
                      labels={"total_price":"الإيرادات","product_name":"المنتج"},
                      title=f"Top {top_n} — الإيرادات")
        fig1.update_layout(height=400, showlegend=False, coloraxis_showscale=False,
                           yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        top_qty = items.groupby("product_name")["quantity"].sum()\
                       .sort_values(ascending=False).head(top_n).reset_index()
        fig2 = px.bar(top_qty, x="quantity", y="product_name", orientation="h",
                      color="quantity", color_continuous_scale="Greens",
                      labels={"quantity":"الوحدات المباعة","product_name":"المنتج"},
                      title=f"Top {top_n} — الوحدات")
        fig2.update_layout(height=400, showlegend=False, coloraxis_showscale=False,
                           yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig2, use_container_width=True)

    # ── تحليل الفئات ─────────────────────────────────
    if "category" in items.columns:
        st.markdown('<div class="section-title">📂 تحليل الفئات</div>', unsafe_allow_html=True)
        cat = items.groupby("category").agg(
            revenue=("total_price","sum"),
            units=("quantity","sum"),
            products=("product_name","nunique"),
        ).reset_index().sort_values("revenue", ascending=False)

        col1, col2 = st.columns(2)
        with col1:
            fig_cat = px.treemap(cat, path=["category"], values="revenue",
                                 color="units", color_continuous_scale="Teal",
                                 title="خريطة الفئات حسب الإيرادات")
            fig_cat.update_layout(height=350)
            st.plotly_chart(fig_cat, use_container_width=True)

        with col2:
            fig_cat2 = px.scatter(cat, x="units", y="revenue", size="products",
                                  color="category", text="category",
                                  labels={"units":"الوحدات","revenue":"الإيرادات"},
                                  title="الفئات: وحدات vs إيرادات")
            fig_cat2.update_traces(textposition="top center")
            fig_cat2.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig_cat2, use_container_width=True)

    # ══════════════════════════════════════════════
    #  Market Basket Analysis
    # ══════════════════════════════════════════════
    st.markdown('<div class="section-title">🛒 Market Basket Analysis — المنتجات تُشترى سوياً</div>', unsafe_allow_html=True)

    min_support = st.slider("الحد الأدنى للتكرار (المعاملات):", 2, 20, 3)

    # بناء سلال التسوق
    basket = items.groupby("order_id")["product_name"].apply(list).reset_index()
    basket.columns = ["order_id","products"]

    # حساب pairs
    pair_counts = Counter()
    single_counts = Counter()
    for _, row in basket.iterrows():
        prods = list(set(row["products"]))  # unique per order
        for p in prods:
            single_counts[p] += 1
        for pair in combinations(sorted(prods), 2):
            pair_counts[pair] += 1

    # فلترة بـ min_support
    total_orders = len(basket)
    rules = []
    for (p1, p2), cnt in pair_counts.items():
        if cnt >= min_support:
            sup  = cnt / total_orders
            conf = cnt / single_counts[p1] if single_counts[p1] > 0 else 0
            lift = conf / (single_counts[p2]/total_orders) if single_counts[p2] > 0 else 0
            rules.append({"المنتج A": p1, "المنتج B": p2,
                          "التكرار": cnt, "Support": round(sup,4),
                          "Confidence": round(conf,4), "Lift": round(lift,4)})

    if not rules:
        st.warning(f"⚠️ لا توجد أزواج بتكرار ≥ {min_support}. حاول تخفيض الحد الأدنى.")
    else:
        rules_df = pd.DataFrame(rules).sort_values("Lift", ascending=False)

        st.markdown("""
        **شرح المقاييس:**
        - **Support**: نسبة الطلبات اللي فيها المنتجان سوياً
        - **Confidence**: إذا اشتروا A, احتمال يشتروا B
        - **Lift > 1**: علاقة إيجابية قوية ✅
        """)

        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown(f"**{len(rules_df)} قاعدة مكتشفة** (Lift مرتّبة تنازلياً):")
            st.dataframe(rules_df.head(20), use_container_width=True, hide_index=True)

        with col2:
            # Scatter: Confidence vs Lift
            fig_rules = px.scatter(rules_df.head(50), x="Confidence", y="Lift",
                                   size="التكرار", color="Support",
                                   hover_data=["المنتج A","المنتج B"],
                                   color_continuous_scale="Viridis",
                                   title="Confidence vs Lift")
            fig_rules.add_hline(y=1, line_dash="dash", line_color="red",
                                annotation_text="Lift=1 (لا علاقة)")
            fig_rules.update_layout(height=380)
            st.plotly_chart(fig_rules, use_container_width=True)

        # ── Network-style heatmap ──────────────────────
        st.markdown('<div class="section-title">🗺️ خريطة العلاقات بين المنتجات</div>', unsafe_allow_html=True)
        top_rules = rules_df.head(15)
        all_prods = list(set(top_rules["المنتج A"].tolist() + top_rules["المنتج B"].tolist()))
        matrix = pd.DataFrame(0.0, index=all_prods, columns=all_prods)
        for _, row in top_rules.iterrows():
            matrix.loc[row["المنتج A"], row["المنتج B"]] = row["Lift"]
            matrix.loc[row["المنتج B"], row["المنتج A"]] = row["Lift"]

        fig_heat = px.imshow(matrix, color_continuous_scale="RdBu_r",
                             title="خريطة Lift بين المنتجات (أحمر = علاقة أقوى)")
        fig_heat.update_layout(height=450)
        st.plotly_chart(fig_heat, use_container_width=True)

    # ══════════════════════════════════════════════
    #  توصية لزبون محدد
    # ══════════════════════════════════════════════
    st.markdown('<div class="section-title">👤 توصية منتجات لزبون محدد</div>', unsafe_allow_html=True)

    all_customers = sorted(orders["customer_id"].unique().tolist())
    selected_cust = st.selectbox("اختر الزبون:", all_customers)

    cust_orders   = orders[orders["customer_id"] == selected_cust]["order_id"].tolist()
    cust_products = items[items["order_id"].isin(cust_orders)]["product_name"].unique().tolist()

    st.write(f"**المنتجات التي اشتراها زبون {selected_cust}:** {len(cust_products)} منتج")
    if cust_products:
        st.write(", ".join(cust_products[:10]) + ("..." if len(cust_products)>10 else ""))

    # توصيات بناءً على Association Rules
    if rules:
        recommendations = {}
        for _, row in rules_df.iterrows():
            if row["المنتج A"] in cust_products and row["المنتج B"] not in cust_products:
                recommendations[row["المنتج B"]] = max(
                    recommendations.get(row["المنتج B"], 0), row["Lift"]
                )
            if row["المنتج B"] in cust_products and row["المنتج A"] not in cust_products:
                recommendations[row["المنتج A"]] = max(
                    recommendations.get(row["المنتج A"], 0), row["Lift"]
                )

        if recommendations:
            rec_df = pd.DataFrame(recommendations.items(), columns=["المنتج الموصى به","Lift Score"])\
                       .sort_values("Lift Score", ascending=False).head(10)
            rec_df["Lift Score"] = rec_df["Lift Score"].round(3)
            st.success(f"✅ {len(rec_df)} توصية لهذا الزبون:")
            st.dataframe(rec_df, use_container_width=True, hide_index=True)
        else:
            # توصية عامة بالأكثر مبيعاً
            st.info("💡 لا توجد توصيات مخصصة — نعرض الأكثر مبيعاً:")
            top_general = items[~items["product_name"].isin(cust_products)]\
                .groupby("product_name")["quantity"].sum()\
                .sort_values(ascending=False).head(5).reset_index()
            top_general.columns = ["المنتج","الوحدات المباعة"]
            st.dataframe(top_general, use_container_width=True, hide_index=True)
    else:
        st.info("💡 الأكثر مبيعاً (توصية عامة):")
        top_general = items[~items["product_name"].isin(cust_products)]\
            .groupby("product_name")["quantity"].sum()\
            .sort_values(ascending=False).head(5).reset_index()
        top_general.columns = ["المنتج","الوحدات المباعة"]
        st.dataframe(top_general, use_container_width=True, hide_index=True)

