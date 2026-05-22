"""pages/forecasting.py — توقع المبيعات"""

import streamlit as st
import pandas as pd
import numpy as np
from utils.translations import t
import plotly.graph_objects as go
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import MinMaxScaler, PolynomialFeatures
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def show():
    if not st.session_state.get("data_loaded"):
        st.warning(t("chat_warn_no_data"))
        return

    orders = st.session_state.orders
    completed = orders[orders["status"].str.contains("مكتمل|completed|fulfilled", case=False, na=False)].copy()
    completed["order_date"] = pd.to_datetime(completed["order_date"])

    st.markdown('<div class="section-title">📈 توقع المبيعات المستقبلية</div>', unsafe_allow_html=True)

    # ── إعدادات ──────────────────────────────────────
    col_s1, col_s2, col_s3 = st.columns(3)
    with col_s1:
        granularity = st.selectbox("مستوى التجميع:", ["شهري","أسبوعي","يومي"], index=0)
    with col_s2:
        forecast_periods = st.slider("أشهر التوقع المستقبلية:", 1, 12, 6)
    with col_s3:
        model_choice = st.selectbox("نموذج التوقع:", ["Linear Regression","Polynomial (درجة 2)","Moving Average"])

    # ── تجميع السلسلة الزمنية ───────────────────────
    freq_map = {"شهري":"ME","أسبوعي":"W","يومي":"D"}
    freq = freq_map[granularity]
    ts = completed.set_index("order_date")["total_amount"].resample(freq).sum().reset_index()
    ts.columns = ["date","revenue"]
    ts = ts[ts["revenue"] > 0].reset_index(drop=True)
    ts["t"] = range(len(ts))

    if len(ts) < 4:
        st.error("❌ البيانات قليلة جداً للتوقع. تحتاج على الأقل 4 نقاط زمنية.")
        return

    # ── تقسيم Train/Test ─────────────────────────────
    split = max(1, int(len(ts) * 0.8))
    train, test = ts.iloc[:split], ts.iloc[split:]

    # ── تدريب النموذج ────────────────────────────────
    if model_choice == "Linear Regression":
        model = LinearRegression()
        model.fit(train[["t"]], train["revenue"])
        test_pred   = model.predict(test[["t"]])
        future_t    = np.array(range(ts["t"].max()+1, ts["t"].max()+1+forecast_periods)).reshape(-1,1)
        future_pred = model.predict(future_t)

    elif model_choice == "Polynomial (درجة 2)":
        poly = PolynomialFeatures(degree=2)
        X_poly_train = poly.fit_transform(train[["t"]])
        X_poly_test  = poly.transform(test[["t"]])
        model = LinearRegression()
        model.fit(X_poly_train, train["revenue"])
        test_pred    = model.predict(X_poly_test)
        future_t     = np.array(range(ts["t"].max()+1, ts["t"].max()+1+forecast_periods)).reshape(-1,1)
        future_pred  = model.predict(poly.transform(future_t))

    else:  # Moving Average
        window = min(3, len(train))
        test_pred   = np.full(len(test), train["revenue"].tail(window).mean())
        last_vals   = ts["revenue"].tail(window).tolist()
        future_pred = []
        for _ in range(forecast_periods):
            nxt = np.mean(last_vals[-window:])
            future_pred.append(nxt)
            last_vals.append(nxt)
        future_pred = np.array(future_pred)

    # ── مقاييس الدقة ─────────────────────────────────
    mae  = mean_absolute_error(test["revenue"], test_pred)
    rmse = np.sqrt(mean_squared_error(test["revenue"], test_pred))
    r2   = r2_score(test["revenue"], test_pred) if len(test) > 1 else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📉 MAE",  f"{mae:,.0f}")
    c2.metric("📉 RMSE", f"{rmse:,.0f}")
    c3.metric("📈 R²",   f"{r2:.3f}")
    c4.metric("📅 فترات التوقع", f"{forecast_periods}")

    # ── مخطط التوقع ─────────────────────────────────
    st.markdown('<div class="section-title">📊 مخطط التوقع</div>', unsafe_allow_html=True)

    # تواريخ المستقبل
    last_date = ts["date"].max()
    if freq == "ME":
        future_dates = pd.date_range(last_date + pd.offsets.MonthBegin(1), periods=forecast_periods, freq="MS")
    elif freq == "W":
        future_dates = pd.date_range(last_date + pd.Timedelta(weeks=1), periods=forecast_periods, freq="W")
    else:
        future_dates = pd.date_range(last_date + pd.Timedelta(days=1), periods=forecast_periods, freq="D")

    fig = go.Figure()

    # بيانات حقيقية
    fig.add_trace(go.Scatter(
        x=train["date"], y=train["revenue"],
        mode="lines+markers", name="تدريب (Train)",
        line=dict(color="#667eea", width=2),
        marker=dict(size=4),
    ))
    fig.add_trace(go.Scatter(
        x=test["date"], y=test["revenue"],
        mode="lines+markers", name="اختبار (Test)",
        line=dict(color="#48bb78", width=2),
        marker=dict(size=4),
    ))

    # توقع على فترة الاختبار
    fig.add_trace(go.Scatter(
        x=test["date"], y=test_pred,
        mode="lines", name=f"توقع النموذج ({model_choice})",
        line=dict(color="#f093fb", width=2, dash="dash"),
    ))

    # توقع المستقبل
    fig.add_trace(go.Scatter(
        x=future_dates, y=future_pred,
        mode="lines+markers", name="التوقع المستقبلي",
        line=dict(color="#fc8181", width=3, dash="dot"),
        marker=dict(size=8, symbol="diamond"),
    ))

    # منطقة عدم اليقين (±15%)
    upper = future_pred * 1.15
    lower = future_pred * 0.85
    fig.add_trace(go.Scatter(
        x=list(future_dates) + list(future_dates[::-1]),
        y=list(upper) + list(lower[::-1]),
        fill="toself", fillcolor="rgba(252,129,129,0.15)",
        line=dict(color="rgba(255,255,255,0)"),
        name="نطاق عدم اليقين (±15%)",
    ))

    fig.update_layout(
        title=f"توقع المبيعات — {model_choice}",
        xaxis_title="التاريخ", yaxis_title="الإيرادات",
        height=480, hovermode="x unified",
        legend=dict(orientation="h", y=-0.2),
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── جدول التوقعات ────────────────────────────────
    st.markdown('<div class="section-title">📋 جدول التوقعات المستقبلية</div>', unsafe_allow_html=True)
    forecast_df = pd.DataFrame({
        "الفترة": future_dates.strftime("%Y-%m-%d"),
        "الإيرادات المتوقعة": [f"{v:,.0f}" for v in future_pred],
        "أدنى توقع (-15%)": [f"{v:,.0f}" for v in lower],
        "أعلى توقع (+15%)": [f"{v:,.0f}" for v in upper],
    })
    st.dataframe(forecast_df, use_container_width=True, hide_index=True)

    # ── LSTM (إذا متاح) ──────────────────────────────
    st.markdown("---")
    with st.expander("🧠 تجربة LSTM Neural Network (يحتاج TensorFlow)", expanded=False):
        if st.button("🚀 تدريب LSTM"):
            try:
                import tensorflow as tf
                from tensorflow.keras.models import Sequential
                from tensorflow.keras.layers import LSTM, Dense, Dropout

                st.info("⏳ جاري تدريب الشبكة العصبية...")
                series = ts["revenue"].values.reshape(-1, 1)
                scaler_lstm = MinMaxScaler()
                series_sc = scaler_lstm.fit_transform(series)

                SEQ = min(6, len(series_sc) - 2)
                Xl, yl = [], []
                for i in range(SEQ, len(series_sc)):
                    Xl.append(series_sc[i-SEQ:i])
                    yl.append(series_sc[i])
                Xl, yl = np.array(Xl), np.array(yl)

                model_lstm = Sequential([
                    LSTM(64, return_sequences=True, input_shape=(SEQ, 1)),
                    Dropout(0.2),
                    LSTM(32),
                    Dense(1),
                ])
                model_lstm.compile(optimizer="adam", loss="mse")

                progress = st.progress(0)
                for epoch in range(1, 51):
                    model_lstm.fit(Xl, yl, epochs=1, batch_size=4, verbose=0)
                    progress.progress(epoch / 50)

                last_seq = series_sc[-SEQ:].copy()
                preds_lstm = []
                for _ in range(forecast_periods):
                    p = model_lstm.predict(last_seq.reshape(1, SEQ, 1), verbose=0)[0][0]
                    preds_lstm.append(p)
                    last_seq = np.append(last_seq[1:], [[p]], axis=0)
                preds_lstm = scaler_lstm.inverse_transform(np.array(preds_lstm).reshape(-1,1)).flatten()

                fig_l = go.Figure()
                fig_l.add_trace(go.Scatter(x=ts["date"], y=ts["revenue"],
                                           mode="lines", name="Actual", line=dict(color="#667eea")))
                fig_l.add_trace(go.Scatter(x=future_dates, y=preds_lstm,
                                           mode="lines+markers", name="LSTM Forecast",
                                           line=dict(color="#9c27b0", width=3, dash="dot")))
                fig_l.update_layout(title="LSTM Neural Network Forecast", height=380)
                st.plotly_chart(fig_l, use_container_width=True)
                st.success("✅ LSTM اكتمل!")

            except ImportError:
                st.error("❌ TensorFlow غير مثبّت. شغّل: `pip install tensorflow`")
            except Exception as e:
                st.error(f"❌ خطأ: {e}")

