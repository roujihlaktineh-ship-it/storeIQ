# yqra' byanat almtjr alhqyqyh wyrd 'ly 's'lh sahb almtjr
import streamlit as st
import os
import sys
import traceback
import logging
from dotenv import load_dotenv
from huggingface_hub import InferenceClient
import json
import pandas as pd
import numpy as np

# ═══════════════════════════════════════════════════════
#  إعداد Logging و Debugging
# ═══════════════════════════════════════════════════════
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

# تحميل متغيرات البيئة من ملف .env
load_dotenv()

# التحقق من المتغيرات البيئية
hf_token = os.getenv("HUGGING_API_KEY", "").strip()
logger.info("=" * 60)
logger.info("🚀 CHATBOT INITIALIZATION")
logger.info(f"✓ HF Token loaded: {bool(hf_token)}")
if hf_token:
    logger.info(f"  Token length: {len(hf_token)} characters")
else:
    logger.warning("⚠️  HF Token NOT found in .env")
logger.info("=" * 60)


# ══════════════════════════════════════════════════════
#  بناء Context تلقائي من بيانات المتجر
# ══════════════════════════════════════════════════════
def build_store_context():
    """بناء السياق من بيانات المتجر مع debugging شامل"""
    try:
        logger.info("🔍 [DEBUG] Starting build_store_context()")
        
        # التحقق من تحميل البيانات
        data_loaded = st.session_state.get("data_loaded", False)
        logger.info(f"  ├─ data_loaded: {data_loaded}")
        
        if not data_loaded:
            msg = "لا توجد بيانات محملة بعد. يرجى تحميل بيانات المتجر أولاً."
            logger.info(f"  ⚠️  {msg}")
            return msg

        # الحصول على البيانات
        orders = st.session_state.get("orders")
        items = st.session_state.get("order_items")
        
        logger.info(f"  ├─ Orders: {type(orders).__name__}, len={len(orders) if orders is not None else 'None'}")
        logger.info(f"  ├─ Items: {type(items).__name__}, len={len(items) if items is not None else 'None'}")
        
        if orders is None or len(orders) == 0:
            msg = "لا توجد بيانات طلبات متاحة."
            logger.warning(f"  ⚠️  {msg}")
            return msg

        # طباعة أسماء الأعمدة في Streamlit و Logger
        orders_cols = list(orders.columns)
        items_cols = list(items.columns) if items is not None else []
        
        logger.info(f"  ├─ Orders columns: {orders_cols}")
        logger.info(f"  ├─ Items columns: {items_cols}")
        
        # عرض الأعمدة في Streamlit
        st.write("**📊 Orders columns:**", orders_cols)
        if items is not None and len(items) > 0:
            st.write("**📦 Items columns:**", items_cols)

        # نسخ آمنة
        orders = orders.copy()
        
        # تحويل تاريخ الطلب
        if "order_date" in orders.columns:
            orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
            logger.info("  ├─ ✓ order_date converted")
        else:
            logger.warning("  ├─ ⚠️  order_date column missing")
        
        # الطلبات المكتملة
        if "status" in orders.columns:
            completed = orders[
                orders["status"].str.contains("مكتمل|completed|fulfilled", case=False, na=False)
            ].copy()
            logger.info(f"  ├─ Completed orders: {len(completed)}")
        else:
            completed = orders.copy()
            logger.warning("  ├─ ⚠️  status column missing, using all orders")

        if len(completed) == 0:
            msg = "لا توجد طلبات مكتملة في البيانات."
            logger.warning(f"  ⚠️  {msg}")
            return msg

        # أرقام أساسية
        total_rev = completed["total_amount"].sum() if "total_amount" in completed.columns else 0
        total_orders = len(completed)
        avg_order = completed["total_amount"].mean() if "total_amount" in completed.columns else 0
        cancel_rate = (orders["status"].str.contains("ملغي|cancel", case=False, na=False).mean() * 100) if "status" in orders.columns else 0
        return_rate = (orders["status"].str.contains("مرتجع|refund", case=False, na=False).mean() * 100) if "status" in orders.columns else 0
        n_customers = orders["customer_id"].nunique() if "customer_id" in orders.columns else 0
        
        logger.info(f"  ├─ Revenue: {total_rev:,.0f} | Orders: {total_orders} | Avg: {avg_order:,.1f}")

        # أفضل المدن (مع fallback)
        cities_str = "لا تتوفر بيانات"
        if "city" in completed.columns:
            try:
                top_cities = completed.groupby("city")["total_amount"].sum() if "total_amount" in completed.columns else completed.groupby("city").size()
                top_cities = top_cities.sort_values(ascending=False).head(5)
                cities_str = "\n".join([f"  • {c}: {v:,.0f}" for c, v in top_cities.items()])
                logger.info(f"  ├─ ✓ Top cities: {len(top_cities)}")
            except Exception as e:
                logger.error(f"  ├─ ❌ Error in top cities: {str(e)}\n{traceback.format_exc()}")
                cities_str = f"خطأ: {str(e)[:50]}"
        else:
            logger.warning("  ├─ ⚠️  city column missing")

        # طرق الدفع
        pay_str = "لا تتوفر بيانات"
        if "payment_method" in completed.columns:
            try:
                top_pay = completed["payment_method"].value_counts().head(4)
                pay_str = "\n".join([f"  • {p}: {v} طلب ({v/total_orders*100:.1f}%)" for p, v in top_pay.items()]) if total_orders > 0 else "لا توجد طلبات"
                logger.info(f"  ├─ ✓ Payment methods: {len(top_pay)}")
            except Exception as e:
                logger.error(f"  ├─ ❌ Error in payment methods: {str(e)}\n{traceback.format_exc()}")
                pay_str = f"خطأ: {str(e)[:50]}"
        else:
            logger.warning("  ├─ ⚠️  payment_method column missing")

        # أفضل المنتجات والفئات
        prod_str = "لا تتوفر بيانات"
        cat_str = "لا تتوفر بيانات"
        if items is not None and len(items) > 0:
            try:
                if "order_id" in items.columns and "order_id" in completed.columns:
                    comp_items = items[items["order_id"].isin(completed["order_id"])]
                else:
                    comp_items = items
                
                logger.info(f"  ├─ Completed items: {len(comp_items)}")
                
                # أفضل المنتجات
                if "product_name" in comp_items.columns and "total_price" in comp_items.columns:
                    top_p = comp_items.groupby("product_name")["total_price"].sum()
                    top_p = top_p.sort_values(ascending=False).head(5)
                    prod_str = "\n".join([f"  • {p}: {v:,.0f}" for p, v in top_p.items()])
                    logger.info(f"  ├─ ✓ Top products: {len(top_p)}")
                else:
                    logger.warning("  ├─ ⚠️  product_name or total_price column missing")
                
                # أفضل الفئات
                if "category" in comp_items.columns and "total_price" in comp_items.columns:
                    top_c = comp_items.groupby("category")["total_price"].sum()
                    top_c = top_c.sort_values(ascending=False).head(5)
                    cat_str = "\n".join([f"  • {c}: {v:,.0f}" for c, v in top_c.items()])
                    logger.info(f"  ├─ ✓ Top categories: {len(top_c)}")
                else:
                    logger.warning("  ├─ ⚠️  category column missing")
            except Exception as e:
                logger.error(f"  ├─ ❌ Error in products/categories: {str(e)}\n{traceback.format_exc()}")
                prod_str = f"خطأ: {str(e)[:50]}"
                cat_str = f"خطأ: {str(e)[:50]}"

        # آخر 3 أشهر
        monthly_str = "لا تتوفر بيانات"
        if "order_date" in completed.columns and "total_amount" in completed.columns:
            try:
                monthly = completed.set_index("order_date")["total_amount"].resample("ME").sum().tail(3)
                monthly_str = "\n".join([f"  • {str(d)[:7]}: {v:,.0f}" for d, v in monthly.items()])
                logger.info(f"  ├─ ✓ Monthly data: {len(monthly)}")
            except Exception as e:
                logger.error(f"  ├─ ❌ Error in monthly data: {str(e)}\n{traceback.format_exc()}")
                monthly_str = f"خطأ: {str(e)[:50]}"
        else:
            logger.warning("  ├─ ⚠️  order_date or total_amount missing")

        # RFM بسيط
        vip_count = loyal_count = lost_count = avg_recency = 0
        if "customer_id" in completed.columns and "order_date" in completed.columns and "order_id" in completed.columns:
            try:
                snap = completed["order_date"].max() + pd.Timedelta(days=1)
                rfm = completed.groupby("customer_id").agg(
                    Recency=("order_date", lambda x: (snap - x.max()).days),
                    Frequency=("order_id", "count"),
                    Monetary=("total_amount", "sum") if "total_amount" in completed.columns else ("order_id", "count"),
                )
                vip_count = len(rfm[rfm["Monetary"] >= rfm["Monetary"].quantile(0.8)])
                loyal_count = len(rfm[rfm["Frequency"] >= rfm["Frequency"].quantile(0.7)])
                lost_count = len(rfm[rfm["Recency"] >= rfm["Recency"].quantile(0.8)])
                avg_recency = rfm["Recency"].mean()
                logger.info(f"  ├─ ✓ RFM: VIP={vip_count}, Loyal={loyal_count}, Lost={lost_count}")
            except Exception as e:
                logger.error(f"  ├─ ❌ Error in RFM: {str(e)}\n{traceback.format_exc()}")

        context = f"""
═══ ملخص المتجر ═══
• إجمالي الإيرادات: {total_rev:,.0f}
• عدد الطلبات المكتملة: {total_orders:,}
• متوسط قيمة الطلب: {avg_order:,.1f}
• معدل الإلغاء: {cancel_rate:.1f}%
• معدل الإرجاع: {return_rate:.1f}%
• إجمالي الزبائن: {n_customers:,}

═══ شرائح الزبائن (RFM) ═══
• زبائن VIP (أعلى 20% إنفاقاً): {vip_count:,}
• زبائن مخلصون (أعلى 30% تكراراً): {loyal_count:,}
• زبائن خاملون (لم يشتروا مؤخراً): {lost_count:,}
• متوسط أيام منذ آخر شراء: {avg_recency:.0f} يوم

═══ أفضل المدن ═══
{cities_str}

═══ طرق الدفع ═══
{pay_str}

═══ أفضل المنتجات (بالإيرادات) ═══
{prod_str}

═══ أفضل الفئات ═══
{cat_str}

═══ المبيعات الشهرية (آخر 3 أشهر) ═══
{monthly_str}
"""
        logger.info("  └─ ✓ Context built successfully")
        return context.strip()
    
    except Exception as e:
        full_error = traceback.format_exc()
        error_msg = f"⚠️ خطأ في بناء السياق: {str(e)}"
        logger.error(f"  ❌ {error_msg}\n{full_error}")
        st.error(error_msg)
        st.error(f"```\n{full_error}\n```")
        return "خطأ في بناء السياق"


# ══════════════════════════════════════════════════════
#  استدعاء Hugging Face API
# ══════════════════════════════════════════════════════
def ask_huggingface(messages, store_context, api_key, model="meta-llama/Meta-Llama-3-8B-Instruct"):
    """استدعاء Hugging Face API مع debugging شامل"""
    logger.info("🤖 [DEBUG] Starting ask_huggingface()")
    logger.info(f"  ├─ Model: {model}")
    logger.info(f"  ├─ Messages count: {len(messages)}")
    logger.info(f"  ├─ Token exists: {bool(api_key)}")
    
    system_prompt = f"""أنت مساعد تحليل بيانات ذكي متخصص في المتاجر الإلكترونية.
مهمتك مساعدة أصحاب المتاجر على فهم بياناتهم واتخاذ قرارات أفضل.

قواعد الرد:
- تحدث بالعربية دائماً وبأسلوب واضح ومختصر
- استند دائماً إلى الأرقام الحقيقية الموجودة في البيانات
- قدّم توصيات عملية وقابلة للتطبيق
- إذا سُئلت عن شيء خارج البيانات — قل ذلك بصراحة
- استخدم Emojis بشكل معتدل لتحسين القراءة

═══ بيانات المتجر الحالية ═══
{store_context}
"""
    
    try:
        # التحقق من المفتاح
        if not api_key or api_key.strip() == "":
            error_msg = "❌ مفتاح Hugging Face غير متوفر أو فارغ"
            logger.error(f"  ❌ {error_msg}")
            return None, error_msg
        
        logger.info(f"  ├─ Creating InferenceClient...")
        
        # إنشاء العميل - استخدام token بدلاً من api_key
        client = InferenceClient(token=api_key.strip())
        logger.info(f"  ├─ ✓ Client created")
        
        # تجهيز الرسائل
        formatted_messages = [{"role": "system", "content": system_prompt}]
        for msg in messages:
            if isinstance(msg, dict) and "role" in msg and "content" in msg:
                formatted_messages.append({"role": msg["role"], "content": msg["content"]})
        
        logger.info(f"  ├─ Formatted messages: {len(formatted_messages)}")
        logger.info(f"  ├─ Calling {model}...")
        
        # استدعاء النموذج
        response = client.chat_completion(
            model=model,
            messages=formatted_messages,
            max_tokens=1000,
        )
        
        logger.info(f"  ├─ ✓ Response received")
        
        if response and response.choices and len(response.choices) > 0:
            reply = response.choices[0].message.content
            logger.info(f"  ├─ Reply length: {len(reply)} characters")
            logger.info(f"  └─ ✓ ask_huggingface succeeded")
            return reply, None
        else:
            error_msg = "❌ لم تتلق رداً من النموذج"
            logger.error(f"  ❌ {error_msg}")
            return None, error_msg

    except Exception as e:
        full_error = traceback.format_exc()
        logger.error(f"  ❌ Exception in ask_huggingface:\n{full_error}")
        
        error_msg = str(e)
        
        # معالجة أخطاء محددة
        if "401" in error_msg or "Unauthorized" in error_msg:
            return None, "❌ خطأ في المصادقة: تحقق من مفتاح Hugging Face في .env"
        elif "429" in error_msg:
            return None, "❌ عدد الطلبات كثير جداً، حاول لاحقاً"
        elif "timeout" in error_msg.lower():
            return None, "❌ انتهت مهلة الانتظار، حاول مرة أخرى"
        elif "model_not_found" in error_msg.lower() or "404" in error_msg:
            logger.warning(f"  ⚠️  Model not found, switching to Mistral...")
            # إعادة المحاولة مع نموذج بديل
            return ask_huggingface(messages, store_context, api_key, "mistralai/Mistral-7B-Instruct-v0.2")
        else:
            return None, f"❌ خطأ: {error_msg[:100]}"


# ══════════════════════════════════════════════════════
#  الصفحة الرئيسية
# ══════════════════════════════════════════════════════
def show():
    """الصفحة الرئيسية للمساعد الذكي مع debugging"""
    logger.info("=" * 60)
    logger.info("📱 CHATBOT SHOW() CALLED")
    logger.info("=" * 60)
    
    # جلب المفتاح تلقائياً من ملف الـ .env
    api_key = os.getenv("HUGGING_API_KEY", "").strip()
    
    # Debug: عرض حالة المفتاح والبيانات
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🔐 HF Token", "✓ Yes" if api_key else "✗ No", help="Hugging Face Token status")
    with col2:
        data_loaded = st.session_state.get("data_loaded", False)
        st.metric("📊 Data Loaded", "✓ Yes" if data_loaded else "✗ No", help="Data loaded status")
    with col3:
        chat_len = len(st.session_state.get("chat_history", []))
        st.metric("💬 Chat History", chat_len, help="Number of messages")

    st.markdown("""
    <div class="main-header">
        <h2 style="margin:0;">💬 المساعد الذكي للمتجر</h2>
        <p style="margin:0.3rem 0 0 0; opacity:0.9; font-size:0.95rem;">
            اسألني أي شيء عن بيانات متجرك وسأقوم بتحليلها فوراً
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ── الـ Sidebar ────────────────────────
    with st.sidebar:
        st.markdown("---")
        st.markdown("### ⚙️ إعدادات المساعد الذكي")
        
        if api_key:
            st.success("✅ تم تفعيل مفتاح Hugging Face بنجاح.")
            st.info(f"Token length: {len(api_key)} characters")
        else:
            st.error("❌ لم يتم العثور على المفتاح في ملف .env\nأضف HUGGING_API_KEY إلى .env")

        if st.button("🗑️ مسح سجل المحادثة", use_container_width=True):
            logger.info("🗑️  Clearing chat history")
            st.session_state.chat_history = []
            st.rerun()

        st.markdown("---")
        st.markdown("### 🐛 Debug Info")
        st.write(f"Session state keys: {list(st.session_state.keys())}")

    # ── تهيئة Chat History (الحماية الكاملة) ────────────────────────────
    logger.info("Initializing chat_history...")
    if "chat_history" not in st.session_state:
        logger.info("  Creating new chat_history")
        st.session_state.chat_history = []
    
    # التأكد من أن chat_history هو قائمة
    if not isinstance(st.session_state.chat_history, list):
        logger.warning(f"  ⚠️  chat_history is not a list: {type(st.session_state.chat_history)}")
        st.session_state.chat_history = []

    logger.info(f"Chat history initialized: {len(st.session_state.chat_history)} messages")

    # ── بناء السياق ────────────────────────────
    logger.info("Building store context...")
    store_context = build_store_context()
    logger.info(f"Context built: {len(store_context)} characters")

    # ── حالة البيانات ────────────────────────────────
    if not st.session_state.get("data_loaded"):
        st.warning("⚠️ **لا توجد بيانات محملة**\nقم بتحميل بيانات المتجر من الصفحة الرئيسية أولاً للبدء في المحادثة.")
        logger.warning("Data not loaded - returning early")
        return

    logger.info("Data loaded - continuing...")

    # ══════════════════════════════════════════════════
    #  أسئلة مقترحة (تظهر فقط في بداية المحادثة)
    # ══════════════════════════════════════════════════
    if len(st.session_state.chat_history) == 0:
        st.markdown('<div class="section-title">💡 اقتراحات للبدء</div>', unsafe_allow_html=True)

        suggestions = [
            ("📊", "لخص أداء المتجر بشكل عام"),
            ("🏙️", "ما هي أفضل المدن من حيث الإيرادات؟"),
            ("👑", "كيف أحافظ على زبائن الـ VIP؟"),
            ("😴", "كيف يمكنني تنشيط الزبائن الخاملين؟"),
            ("❌", "لماذا يرتفع معدل الإلغاء وكيف أحسنه؟"),
            ("📦", "ما هي المنتجات الأكثر مبيعاً؟"),
            ("💳", "ما هي طريقة الدفع الأكثر استخداماً؟"),
            ("📈", "كيف كانت مبيعات المتجر في آخر 3 أشهر؟"),
        ]

        cols = st.columns(2)
        for i, (icon, question) in enumerate(suggestions):
            col_idx = i % 2
            with cols[col_idx]:
                logger.info(f"Suggestion button: {question}")
                if st.button(f"{icon} {question}", use_container_width=True, key=f"sug_{i}"):
                    logger.info(f"Suggestion clicked: {question}")
                    # إرسال الرسالة مباشرة
                    _send_message(question, store_context, api_key)

        st.markdown("---")

    # ══════════════════════════════════════════════════
    #  عرض المحادثة
    # ══════════════════════════════════════════════════
    logger.info(f"Displaying {len(st.session_state.chat_history)} messages")
    
    for idx, msg in enumerate(st.session_state.chat_history):
        logger.debug(f"  Message {idx}: role={msg.get('role', '?')}, len={len(str(msg.get('content', '')))}")
        
        if isinstance(msg, dict):
            role = msg.get("role", "")
            content = msg.get("content", "")
            
            if role == "user":
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, #667eea, #764ba2);
                    color: white;
                    border-radius: 18px 18px 4px 18px;
                    padding: 0.75rem 1.1rem;
                    margin: 0.6rem 0 0.6rem 15%;
                    text-align: right;
                    font-size: 0.95rem;
                    box-shadow: 0 2px 8px rgba(102,126,234,0.3);
                ">
                    <span style="opacity:0.8; font-size:0.8rem;">👤 أنت</span><br>
                    {content}
                </div>
                """, unsafe_allow_html=True)
            elif role == "assistant":
                # تجنب مشاكل HTML
                content_html = str(content).replace("<", "&lt;").replace(">", "&gt;")
                
                st.markdown(f"""
                <div style="
                    background: #f8f9ff;
                    border: 1px solid #e2e8f0;
                    border-left: 4px solid #667eea;
                    border-radius: 4px 18px 18px 18px;
                    padding: 0.75rem 1.1rem;
                    margin: 0.6rem 15% 0.6rem 0;
                    font-size: 0.95rem;
                    line-height: 1.7;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
                ">
                    <span style="color:#667eea; font-size:0.8rem;">🤖 المساعد الذكي</span><br>
                    {content_html}
                </div>
                """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════
    #  صندوق الإدخال
    # ══════════════════════════════════════════════════
    st.markdown("<br>", unsafe_allow_html=True)

    col_input, col_btn = st.columns([5, 1])
    with col_input:
        user_input = st.text_input(
            "الرسالة:",
            placeholder="اكتب سؤالك هنا عن المبيعات، المنتجات أو الزبائن...",
            key="chat_input",
            label_visibility="collapsed",
        )
    with col_btn:
        send_pressed = st.button("📤 إرسال", use_container_width=True, key="send_btn")

    if send_pressed and user_input and user_input.strip():
        logger.info(f"Input received: '{user_input.strip()[:50]}...'")
        _send_message(user_input.strip(), store_context, api_key)


# ══════════════════════════════════════════════════════
#  Helper: إرسال رسالة
# ══════════════════════════════════════════════════════
def _send_message(text, store_context, api_key):
    """إرسال رسالة والحصول على رد من المساعد الذكي مع debugging"""
    logger.info("=" * 60)
    logger.info(f"📨 _SEND_MESSAGE: '{text[:50]}...'")
    logger.info("=" * 60)
    
    try:
        # التحقق من المفتاح
        if not api_key or api_key.strip() == "":
            error_msg = "❌ **خطأ**: مفتاح Hugging Face غير متوفر.\nأضف HUGGING_API_KEY إلى ملف .env وأعد تشغيل التطبيق."
            logger.error(f"Token missing: {error_msg}")
            st.error(error_msg)
            return

        # التحقق من النص
        if not text or not isinstance(text, str):
            logger.error(f"Invalid text: {type(text)}")
            st.error("❌ الرسالة فارغة أو غير صالحة")
            return

        # التحقق من استقرار chat_history
        if not isinstance(st.session_state.chat_history, list):
            logger.warning(f"chat_history is not list: {type(st.session_state.chat_history)}")
            st.session_state.chat_history = []

        # إضافة رسالة المستخدم
        logger.info(f"Adding user message to history...")
        try:
            st.session_state.chat_history.append({"role": "user", "content": text})
            logger.info(f"✓ User message added")
        except Exception as e:
            logger.error(f"❌ Error adding user message: {str(e)}\n{traceback.format_exc()}")
            st.error(f"❌ خطأ في إضافة الرسالة: {str(e)}")
            return

        # إرسال الرسالة والحصول على رد
        logger.info(f"Calling ask_huggingface...")
        with st.spinner("⏳ جاري تحليل البيانات وتوليد الرد..."):
            try:
                answer, err = ask_huggingface(
                    st.session_state.chat_history,
                    store_context,
                    api_key,
                )
            except Exception as e:
                answer = None
                err = f"❌ خطأ غير متوقع: {str(e)}\n{traceback.format_exc()}"
                logger.error(f"Exception in ask_huggingface: {err}")

        # التعامل مع النتيجة
        if err:
            logger.error(f"Error response: {err}")
            st.error(err)
            # إزالة رسالة المستخدم إذا فشل الرد
            if len(st.session_state.chat_history) > 0:
                st.session_state.chat_history.pop()
                logger.info("Removed user message due to error")
        elif answer:
            logger.info(f"✓ Answer received: {len(answer)} characters")
            try:
                st.session_state.chat_history.append({"role": "assistant", "content": answer})
                logger.info(f"✓ Assistant message added")
                logger.info("=" * 60)
                logger.info("🎉 CHATBOT READY")
                logger.info("=" * 60)
                st.rerun()
            except Exception as e:
                logger.error(f"❌ Error adding assistant message: {str(e)}\n{traceback.format_exc()}")
                st.error(f"❌ خطأ في حفظ الرد: {str(e)}")
        else:
            logger.error("No answer and no error?")
            st.error("❌ لم أستطع الحصول على رد من النموذج")
            if len(st.session_state.chat_history) > 0:
                st.session_state.chat_history.pop()
                logger.info("Removed user message due to no response")
    
    except Exception as e:
        full_error = traceback.format_exc()
        logger.error(f"❌ FATAL ERROR in _send_message:\n{full_error}")
        st.error(f"❌ خطأ حرج: {str(e)}\n```\n{full_error}\n```")
