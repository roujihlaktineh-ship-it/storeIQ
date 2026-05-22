"""
utils/translations.py
نظام الترجمة المركزي — عربي | English | Deutsch
"""

TRANSLATIONS = {

    # ══════════════════════════════════════════════
    #  عام / General
    # ══════════════════════════════════════════════
    "app_title":         {"ar": "تحليل المتاجر الذكي",      "en": "Smart Store Analytics",       "de": "Smart Store Analytik"},
    "app_subtitle":      {"ar": "منصة تحليل المتاجر الإلكترونية الشاملة", "en": "Comprehensive E-Commerce Analytics Platform", "de": "Umfassende E-Commerce-Analyseplattform"},
    "app_supports":      {"ar": "WooCommerce | Shopify | CSV", "en": "WooCommerce | Shopify | CSV", "de": "WooCommerce | Shopify | CSV"},
    "data_source":       {"ar": "📂 مصدر البيانات",          "en": "📂 Data Source",               "de": "📂 Datenquelle"},
    "choose_source":     {"ar": "اختر مصدر البيانات:",       "en": "Choose data source:",          "de": "Datenquelle wählen:"},
    "csv_upload":        {"ar": "📁 رفع ملف CSV",            "en": "📁 Upload CSV File",           "de": "📁 CSV-Datei hochladen"},
    "woo_api":           {"ar": "🔌 WooCommerce API",         "en": "🔌 WooCommerce API",           "de": "🔌 WooCommerce API"},
    "shopify_api":       {"ar": "🛍️ Shopify API",            "en": "🛍️ Shopify API",              "de": "🛍️ Shopify API"},
    "navigation":        {"ar": "🧭 الصفحات",                "en": "🧭 Navigation",                "de": "🧭 Navigation"},
    "go_to":             {"ar": "انتقل إلى:",                "en": "Go to:",                       "de": "Navigieren zu:"},
    "language":          {"ar": "🌍 اللغة",                  "en": "🌍 Language",                  "de": "🌍 Sprache"},
    "data_loaded":       {"ar": "✅ البيانات محملة",          "en": "✅ Data Loaded",               "de": "✅ Daten geladen"},
    "orders":            {"ar": "الطلبات",                   "en": "Orders",                       "de": "Bestellungen"},
    "revenue":           {"ar": "الإيرادات",                 "en": "Revenue",                      "de": "Einnahmen"},
    "customers":         {"ar": "الزبائن",                   "en": "Customers",                    "de": "Kunden"},
    "footer":            {"ar": "🎓 مشروع تخرج | Smart Store Analytics v1.0", "en": "🎓 Graduation Project | Smart Store Analytics v1.0", "de": "🎓 Abschlussprojekt | Smart Store Analytics v1.0"},
    "loading":           {"ar": "⏳ جاري التحميل...",         "en": "⏳ Loading...",                "de": "⏳ Wird geladen..."},
    "error":             {"ar": "❌ خطأ",                    "en": "❌ Error",                      "de": "❌ Fehler"},
    "success":           {"ar": "✅ نجاح",                   "en": "✅ Success",                    "de": "✅ Erfolg"},
    "download_csv":      {"ar": "⬇️ تنزيل CSV",              "en": "⬇️ Download CSV",              "de": "⬇️ CSV herunterladen"},
    "filter_date_from":  {"ar": "من تاريخ",                  "en": "From date",                    "de": "Von Datum"},
    "filter_date_to":    {"ar": "إلى تاريخ",                 "en": "To date",                      "de": "Bis Datum"},
    "no_data":           {"ar": "لا توجد بيانات",            "en": "No data available",            "de": "Keine Daten verfügbar"},
    "preview_data":      {"ar": "👁️ معاينة الداتا",          "en": "👁️ Preview Data",             "de": "👁️ Datenvorschau"},

    # ══════════════════════════════════════════════
    #  صفحات / Pages
    # ══════════════════════════════════════════════
    "page_home":         {"ar": "🏠 الرئيسية",               "en": "🏠 Home",                      "de": "🏠 Startseite"},
    "page_sales":        {"ar": "📊 تحليل المبيعات",         "en": "📊 Sales Analysis",            "de": "📊 Umsatzanalyse"},
    "page_rfm":          {"ar": "👥 تحليل الزبائن (RFM)",    "en": "👥 Customer Analysis (RFM)",   "de": "👥 Kundenanalyse (RFM)"},
    "page_cluster":      {"ar": "🤖 تقسيم الزبائن (K-Means)","en": "🤖 Customer Segmentation",    "de": "🤖 Kundensegmentierung"},
    "page_forecast":     {"ar": "📈 توقع المبيعات",          "en": "📈 Sales Forecasting",         "de": "📈 Umsatzprognose"},
    "page_anomaly":      {"ar": "🔍 كشف الشذوذ",             "en": "🔍 Anomaly Detection",         "de": "🔍 Anomalieerkennung"},
    "page_recommend":    {"ar": "🎯 توصية المنتجات",         "en": "🎯 Product Recommendations",   "de": "🎯 Produktempfehlungen"},
    "page_chatbot":      {"ar": "💬 المساعد الذكي",          "en": "💬 AI Assistant",              "de": "💬 KI-Assistent"},

    # ══════════════════════════════════════════════
    #  الصفحة الرئيسية / Home
    # ══════════════════════════════════════════════
    "home_upload_title":     {"ar": "📁 رفع ملفات CSV",          "en": "📁 Upload CSV Files",          "de": "📁 CSV-Dateien hochladen"},
    "home_mandatory_file":   {"ar": "الملف الإلزامي: orders.csv", "en": "Required file: orders.csv",    "de": "Pflichtdatei: orders.csv"},
    "home_optional_files":   {"ar": "الملفات الاختيارية: order_items.csv | customers.csv | products.csv",
                               "en": "Optional: order_items.csv | customers.csv | products.csv",
                               "de": "Optional: order_items.csv | customers.csv | products.csv"},
    "home_auto_generate":    {"ar": "إذا لم ترفع الاختيارية — النظام يولّدها تلقائياً ✅",
                               "en": "If not uploaded — system generates them automatically ✅",
                               "de": "Wenn nicht hochgeladen — System generiert sie automatisch ✅"},
    "home_show_columns":     {"ar": "📋 شوف هيكل الأعمدة المطلوبة", "en": "📋 View required column structure", "de": "📋 Erforderliche Spaltenstruktur anzeigen"},
    "home_upload_orders":    {"ar": "🧾 orders.csv *",            "en": "🧾 orders.csv *",              "de": "🧾 orders.csv *"},
    "home_upload_items":     {"ar": "📦 order_items.csv",         "en": "📦 order_items.csv",           "de": "📦 order_items.csv"},
    "home_upload_customers": {"ar": "👥 customers.csv",           "en": "👥 customers.csv",             "de": "👥 customers.csv"},
    "home_upload_products":  {"ar": "🏷️ products.csv",           "en": "🏷️ products.csv",             "de": "🏷️ products.csv"},
    "home_analyze_btn":      {"ar": "🚀 تحليل الملفات",          "en": "🚀 Analyze Files",             "de": "🚀 Dateien analysieren"},
    "home_demo_btn":         {"ar": "🎲 جرّب بداتا تجريبية",     "en": "🎲 Try with Demo Data",        "de": "🎲 Mit Demodaten testen"},
    "home_demo_loaded":      {"ar": "✅ تم تحميل داتا تجريبية!", "en": "✅ Demo data loaded!",          "de": "✅ Demodaten geladen!"},
    "home_data_success":     {"ar": "✅ تم تحميل البيانات بنجاح! اختر صفحة من القائمة الجانبية.",
                               "en": "✅ Data loaded successfully! Choose a page from the sidebar.",
                               "de": "✅ Daten erfolgreich geladen! Wähle eine Seite aus der Seitenleiste."},
    "home_missing_orders":   {"ar": "❌ orders.csv مطلوب!",      "en": "❌ orders.csv is required!",   "de": "❌ orders.csv ist erforderlich!"},
    "home_data_summary":     {"ar": "📊 ملخص البيانات المحملة",  "en": "📊 Loaded Data Summary",       "de": "📊 Zusammenfassung der geladenen Daten"},
    "home_total_orders":     {"ar": "🧾 إجمالي الطلبات",         "en": "🧾 Total Orders",              "de": "🧾 Gesamtbestellungen"},
    "home_completed_orders": {"ar": "✅ الطلبات المكتملة",        "en": "✅ Completed Orders",           "de": "✅ Abgeschlossene Bestellungen"},
    "home_total_revenue":    {"ar": "💰 إجمالي الإيرادات",       "en": "💰 Total Revenue",             "de": "💰 Gesamtumsatz"},
    "home_total_customers":  {"ar": "👥 عدد الزبائن",            "en": "👥 Total Customers",           "de": "👥 Gesamtkunden"},
    "home_period":           {"ar": "📅 الفترة الزمنية",         "en": "📅 Time Period",               "de": "📅 Zeitraum"},
    "feat_sales":            {"ar": "تحليل المبيعات",            "en": "Sales Analysis",               "de": "Umsatzanalyse"},
    "feat_sales_desc":       {"ar": "إيرادات، مدن، دفع",         "en": "Revenue, cities, payment",     "de": "Umsatz, Städte, Zahlung"},
    "feat_customers":        {"ar": "تحليل الزبائن",             "en": "Customer Analysis",            "de": "Kundenanalyse"},
    "feat_customers_desc":   {"ar": "RFM + تقسيم",              "en": "RFM + Segmentation",            "de": "RFM + Segmentierung"},
    "feat_forecast":         {"ar": "توقع المبيعات",             "en": "Sales Forecast",               "de": "Umsatzprognose"},
    "feat_forecast_desc":    {"ar": "Linear + LSTM",             "en": "Linear + LSTM",                "de": "Linear + LSTM"},
    "feat_anomaly":          {"ar": "كشف الشذوذ",                "en": "Anomaly Detection",            "de": "Anomalieerkennung"},
    "feat_anomaly_desc":     {"ar": "Isolation Forest",          "en": "Isolation Forest",             "de": "Isolation Forest"},

    # ══════════════════════════════════════════════
    #  تحليل المبيعات / Sales
    # ══════════════════════════════════════════════
    "sales_title":           {"ar": "📊 تحليل المبيعات الشامل",  "en": "📊 Comprehensive Sales Analysis", "de": "📊 Umfassende Umsatzanalyse"},
    "sales_total_rev":       {"ar": "💰 إجمالي الإيرادات",       "en": "💰 Total Revenue",             "de": "💰 Gesamtumsatz"},
    "sales_completed":       {"ar": "🧾 الطلبات المكتملة",        "en": "🧾 Completed Orders",           "de": "🧾 Abgeschlossene Bestellungen"},
    "sales_avg_order":       {"ar": "📦 متوسط قيمة الطلب",       "en": "📦 Avg Order Value",            "de": "📦 Durchschnittlicher Bestellwert"},
    "sales_cancel_rate":     {"ar": "❌ معدل الإلغاء",            "en": "❌ Cancellation Rate",          "de": "❌ Stornierungsrate"},
    "sales_return_rate":     {"ar": "🔄 معدل الإرجاع",           "en": "🔄 Return Rate",               "de": "🔄 Rückgabequote"},
    "sales_active_cust":     {"ar": "👥 الزبائن النشطين",         "en": "👥 Active Customers",          "de": "👥 Aktive Kunden"},
    "sales_monthly":         {"ar": "📈 المبيعات الشهرية",        "en": "📈 Monthly Sales",             "de": "📈 Monatlicher Umsatz"},
    "sales_by_city":         {"ar": "🏙️ المبيعات حسب المدينة",  "en": "🏙️ Sales by City",            "de": "🏙️ Umsatz nach Stadt"},
    "sales_payment":         {"ar": "💳 طرق الدفع",              "en": "💳 Payment Methods",           "de": "💳 Zahlungsmethoden"},
    "sales_by_dow":          {"ar": "📅 المبيعات حسب يوم الأسبوع","en": "📅 Sales by Day of Week",      "de": "📅 Umsatz nach Wochentag"},
    "sales_dist":            {"ar": "📊 توزيع قيم الطلبات",      "en": "📊 Order Value Distribution",  "de": "📊 Bestellwertverteilung"},
    "sales_by_cat":          {"ar": "🏷️ المبيعات حسب الفئة",    "en": "🏷️ Sales by Category",        "de": "🏷️ Umsatz nach Kategorie"},
    "sales_top_days":        {"ar": "🗓️ أعلى 10 أيام مبيعاً",  "en": "🗓️ Top 10 Sales Days",        "de": "🗓️ Top 10 Verkaufstage"},
    "sales_monthly_chart":   {"ar": "الإيرادات وعدد الطلبات شهرياً", "en": "Monthly Revenue & Orders", "de": "Monatlicher Umsatz & Bestellungen"},

    # ══════════════════════════════════════════════
    #  Chatbot
    # ══════════════════════════════════════════════
    "chat_title":        {"ar": "💬 المساعد الذكي للمتجر",   "en": "💬 Smart Store Assistant",     "de": "💬 Intelligenter Store-Assistent"},
    "chat_subtitle":     {"ar": "اسألني أي شيء عن بيانات متجرك — مدعوم بـ Claude AI 🤖",
                          "en": "Ask me anything about your store data — Powered by Claude AI 🤖",
                          "de": "Fragen Sie mich alles über Ihre Store-Daten — Powered by Claude AI 🤖"},
    "chat_api_key":      {"ar": "🔑 إعدادات Chatbot",        "en": "🔑 Chatbot Settings",          "de": "🔑 Chatbot-Einstellungen"},
    "chat_api_label":    {"ar": "Anthropic API Key:",        "en": "Anthropic API Key:",           "de": "Anthropic API-Schlüssel:"},
    "chat_api_set":      {"ar": "✅ API Key محدد",            "en": "✅ API Key set",               "de": "✅ API-Schlüssel gesetzt"},
    "chat_clear":        {"ar": "🗑️ مسح المحادثة",          "en": "🗑️ Clear Chat",               "de": "🗑️ Chat löschen"},
    "chat_suggestions":  {"ar": "💡 أسئلة مقترحة — اضغط لتبدأ", "en": "💡 Suggested Questions — Click to start", "de": "💡 Vorgeschlagene Fragen — Zum Starten klicken"},
    "chat_input_ph":     {"ar": "✍️ اكتب سؤالك هنا...",     "en": "✍️ Type your question here...", "de": "✍️ Frage hier eingeben..."},
    "chat_send":         {"ar": "إرسال ✈️",                  "en": "Send ✈️",                      "de": "Senden ✈️"},
    "chat_thinking":     {"ar": "🤔 جاري التفكير...",        "en": "🤔 Thinking...",               "de": "🤔 Wird bearbeitet..."},
    "chat_no_data":      {"ar": "⚠️ لا توجد بيانات محملة — قم بتحميل بيانات المتجر من الصفحة الرئيسية.",
                          "en": "⚠️ No data loaded — please load store data from the Home page.",
                          "de": "⚠️ Keine Daten geladen — bitte Daten von der Startseite laden."},
    "chat_no_key":       {"ar": "❌ أدخل Anthropic API Key من الشريط الجانبي أولاً!",
                          "en": "❌ Please enter your Anthropic API Key in the sidebar first!",
                          "de": "❌ Bitte zuerst den Anthropic API-Schlüssel in der Seitenleiste eingeben!"},
    "chat_you":          {"ar": "أنت 👤",                    "en": "You 👤",                       "de": "Sie 👤"},
    "chat_bot":          {"ar": "🤖 المساعد",                "en": "🤖 Assistant",                 "de": "🤖 Assistent"},
    "chat_q1":           {"ar": "لخّص أداء المتجر بشكل عام",  "en": "Summarize store performance",  "de": "Filialleistung zusammenfassen"},
    "chat_q2":           {"ar": "ما هي أفضل المدن من حيث المبيعات؟", "en": "Which cities have the best sales?", "de": "Welche Städte haben die besten Verkäufe?"},
    "chat_q3":           {"ar": "من هم زبائن VIP وكيف أحافظ عليهم؟", "en": "Who are VIP customers and how to retain them?", "de": "Wer sind VIP-Kunden und wie halte ich sie?"},
    "chat_q4":           {"ar": "كيف أستعيد الزبائن الخاملين؟", "en": "How to re-engage inactive customers?", "de": "Wie spreche ich inaktive Kunden wieder an?"},
    "chat_q5":           {"ar": "لماذا يرتفع معدل الإلغاء وكيف أحسّنه؟", "en": "Why is cancellation rate high and how to improve it?", "de": "Warum ist die Stornierungsrate hoch?"},
    "chat_q6":           {"ar": "ما أفضل المنتجات وما الذي أروّج له؟", "en": "What are the best products to promote?", "de": "Welche Produkte sollte ich bewerben?"},
    "chat_q7":           {"ar": "ما طريقة الدفع الأكثر استخداماً؟", "en": "What is the most used payment method?", "de": "Was ist die meistgenutzte Zahlungsmethode?"},
    "chat_q8":           {"ar": "كيف أزيد إيرادات المتجر الشهر القادم؟", "en": "How to increase revenue next month?", "de": "Wie steigere ich den Umsatz nächsten Monat?"},
    "chat_warn_no_data": {"ar": "⚠️ يرجى تحميل البيانات من الصفحة الرئيسية أولاً.",
                          "en": "⚠️ Please load data from the Home page first.",
                          "de": "⚠️ Bitte zuerst Daten von der Startseite laden."},
}


def t(key: str) -> str:
    """الترجمة الرئيسية — استخدمها في كل مكان"""
    import streamlit as st
    lang = st.session_state.get("lang", "ar")
    entry = TRANSLATIONS.get(key)
    if entry is None:
        return key  # fallback: return key as-is
    return entry.get(lang, entry.get("ar", key))


def get_lang() -> str:
    import streamlit as st
    return st.session_state.get("lang", "ar")


def lang_selector():
    """عنصر اختيار اللغة للـ sidebar"""
    import streamlit as st
    if "lang" not in st.session_state:
        st.session_state.lang = "ar"

    lang_options = {"🇸🇦 العربية": "ar", "🇬🇧 English": "en", "🇩🇪 Deutsch": "de"}
    current_label = {v: k for k, v in lang_options.items()}.get(st.session_state.lang, "🇸🇦 العربية")

    selected = st.selectbox(
        t("language"),
        list(lang_options.keys()),
        index=list(lang_options.keys()).index(current_label),
        key="lang_selector_widget",
    )
    new_lang = lang_options[selected]
    if new_lang != st.session_state.lang:
        st.session_state.lang = new_lang
        st.rerun()
