"""
utils/data_loader.py
يتعامل مع: CSV Upload | WooCommerce API | Shopify API
"""

import pandas as pd
import numpy as np
import streamlit as st
import requests
import json
from datetime import datetime


# ══════════════════════════════════════════════
#  CSV LOADER
# ══════════════════════════════════════════════
def load_from_csv(orders_file, items_file=None, customers_file=None, products_file=None):
    """تحميل الداتا من ملفات CSV"""
    try:
        orders = pd.read_csv(orders_file, encoding="utf-8-sig")
        orders = standardize_orders(orders)

        items = pd.read_csv(items_file, encoding="utf-8-sig") if items_file else generate_items_from_orders(orders)
        items = standardize_items(items)  # ← Standardize items columns
        customers = pd.read_csv(customers_file, encoding="utf-8-sig") if customers_file else generate_customers_from_orders(orders)
        products = pd.read_csv(products_file, encoding="utf-8-sig") if products_file else generate_products_from_items(items)

        return orders, items, customers, products, None
    except Exception as e:
        return None, None, None, None, str(e)


def standardize_orders(df):
    """توحيد أسماء الأعمدة من أي متجر"""
    col_map = {
        # English variants
        "id": "order_id", "order_id": "order_id", "order id": "order_id",
        "number": "order_id", "order_number": "order_id",
        "customer_id": "customer_id", "customer id": "customer_id",
        "date": "order_date", "order_date": "order_date",
        "created_at": "order_date", "date_created": "order_date",
        "status": "status", "order_status": "status",
        "total": "total_amount", "total_amount": "total_amount",
        "order_total": "total_amount", "grand_total": "total_amount",
        "payment_method": "payment_method", "payment method": "payment_method",
        "billing_city": "city", "city": "city", "customer_city": "city",
        # Arabic variants
        "رقم الطلب": "order_id", "معرف الزبون": "customer_id",
        "تاريخ الطلب": "order_date", "الحالة": "status",
        "المبلغ الكلي": "total_amount", "طريقة الدفع": "payment_method",
        "المدينة": "city",
    }
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.rename(columns={k.lower(): v for k, v in col_map.items()})

    # قيم افتراضية للأعمدة المفقودة
    if "order_id" not in df.columns:
        df["order_id"] = range(1, len(df) + 1)
    if "customer_id" not in df.columns:
        df["customer_id"] = np.random.randint(1, max(2, len(df)//3), len(df))
    if "order_date" not in df.columns:
        df["order_date"] = pd.Timestamp.now()
    if "status" not in df.columns:
        df["status"] = "completed"
    if "total_amount" not in df.columns:
        df["total_amount"] = 0.0
    if "payment_method" not in df.columns:
        df["payment_method"] = "unknown"
    if "city" not in df.columns:
        df["city"] = "unknown"

    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce").fillna(0)
    df = df.dropna(subset=["order_date"])
    return df


def standardize_items(df):
    """توحيد أسماء الأعمدة في order_items من أي متجر"""
    if df is None or len(df) == 0:
        return df
    
    col_map = {
        # English variants
        "order_id": "order_id", "order id": "order_id",
        "product_id": "product_id", "product id": "product_id",
        "product_name": "product_name", "product name": "product_name",
        "name": "product_name", "product": "product_name",
        "title": "product_name", "sku": "product_id",
        "category": "category", "product_category": "category",
        "quantity": "quantity", "qty": "quantity",
        "unit_price": "unit_price", "price": "unit_price", "unit price": "unit_price",
        "total_price": "total_price", "total": "total_price", "total price": "total_price",
        "line_total": "total_price", "amount": "total_price",
        # Arabic variants
        "رقم الطلب": "order_id", "معرف المنتج": "product_id",
        "اسم المنتج": "product_name", "الفئة": "category",
        "الكمية": "quantity", "سعر الوحدة": "unit_price",
        "السعر الكلي": "total_price",
    }
    
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.rename(columns={k.lower(): v for k, v in col_map.items()})
    
    # قيم افتراضية للأعمدة المفقودة
    if "product_name" not in df.columns:
        if "product_id" in df.columns:
            df["product_name"] = "منتج_" + df["product_id"].astype(str)
        else:
            df["product_name"] = "منتج_غير محدد"
    
    if "product_id" not in df.columns:
        df["product_id"] = range(1, len(df) + 1)
    
    if "category" not in df.columns:
        df["category"] = "غير محدد"
    
    if "quantity" not in df.columns:
        df["quantity"] = 1
    
    if "unit_price" not in df.columns and "total_price" in df.columns:
        df["unit_price"] = df["total_price"] / df["quantity"]
    elif "unit_price" not in df.columns:
        df["unit_price"] = 0.0
    
    if "total_price" not in df.columns:
        df["total_price"] = df["quantity"] * df["unit_price"]
    
    if "order_id" not in df.columns:
        df["order_id"] = 1
    
    # تحويل الأنواع
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(1).astype(int)
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce").fillna(0)
    df["total_price"] = pd.to_numeric(df["total_price"], errors="coerce").fillna(0)
    df["product_id"] = pd.to_numeric(df["product_id"], errors="coerce").fillna(1).astype(int)
    df["order_id"] = pd.to_numeric(df["order_id"], errors="coerce").fillna(1).astype(int)
    
    return df


def generate_items_from_orders(orders):
    """إنشاء order_items افتراضي إذا ما رُفع"""
    items = []
    for _, row in orders.iterrows():
        n = np.random.randint(1, 4)
        for _ in range(n):
            price = round(row["total_amount"] / n, 2)
            items.append({
                "order_id": row["order_id"],
                "product_id": np.random.randint(1, 50),
                "product_name": f"منتج_{np.random.randint(1,50)}",
                "category": np.random.choice(["إلكترونيات","ملابس","منزل","رياضة","جمال"]),
                "quantity": np.random.randint(1, 4),
                "unit_price": price,
                "total_price": price,
            })
    return pd.DataFrame(items)


def generate_customers_from_orders(orders):
    cust_ids = orders["customer_id"].unique()
    cities = orders.groupby("customer_id")["city"].first().reindex(cust_ids).fillna("غير محدد")
    return pd.DataFrame({
        "customer_id": cust_ids,
        "customer_name": [f"زبون_{i}" for i in cust_ids],
        "city": cities.values,
        "gender": np.random.choice(["ذكر","أنثى"], len(cust_ids)),
        "age": np.random.randint(18, 65, len(cust_ids)),
    })


def generate_products_from_items(items):
    if "product_id" not in items.columns:
        return pd.DataFrame()
    prods = items.groupby("product_id").agg(
        product_name=("product_name","first"),
        category=("category","first"),
        price=("unit_price","mean"),
    ).reset_index()
    prods["cost"] = prods["price"] * 0.6
    return prods


# ══════════════════════════════════════════════
#  WOOCOMMERCE API LOADER
# ══════════════════════════════════════════════
def load_from_woocommerce(store_url, consumer_key, consumer_secret, max_orders=500):
    """سحب البيانات من WooCommerce REST API"""
    try:
        base = store_url.rstrip("/") + "/wp-json/wc/v3"
        auth = (consumer_key, consumer_secret)
        headers = {"Content-Type": "application/json"}

        all_orders = []
        page = 1
        per_page = 100

        with st.spinner("⏳ جاري سحب الطلبات من WooCommerce..."):
            while len(all_orders) < max_orders:
                resp = requests.get(
                    f"{base}/orders",
                    auth=auth, headers=headers,
                    params={"per_page": per_page, "page": page},
                    timeout=15
                )
                if resp.status_code != 200:
                    return None, None, None, None, f"خطأ {resp.status_code}: {resp.text[:200]}"
                batch = resp.json()
                if not batch:
                    break
                all_orders.extend(batch)
                page += 1
                if len(batch) < per_page:
                    break

        if not all_orders:
            return None, None, None, None, "لم يتم العثور على طلبات"

        orders, items = parse_woo_orders(all_orders)
        items = standardize_items(items)  # ← Standardize items columns
        customers = generate_customers_from_orders(orders)
        products = generate_products_from_items(items)
        return orders, items, customers, products, None

    except requests.exceptions.ConnectionError:
        return None, None, None, None, "❌ تعذّر الاتصال بالمتجر. تحقق من الرابط."
    except Exception as e:
        return None, None, None, None, str(e)


def parse_woo_orders(raw_orders):
    orders_list, items_list = [], []
    for o in raw_orders:
        order_id   = o.get("id")
        cust_id    = o.get("customer_id", 0) or 0
        date_str   = o.get("date_created", "")
        status     = o.get("status", "")
        total      = float(o.get("total", 0))
        payment    = o.get("payment_method_title", "")
        city       = o.get("billing", {}).get("city", "")

        # ترجمة حالات WooCommerce
        status_map = {
            "completed": "مكتمل", "processing": "قيد المعالجة",
            "cancelled": "ملغي", "refunded": "مرتجع",
            "pending": "معلق", "on-hold": "معلق",
        }
        status = status_map.get(status, status)

        orders_list.append({
            "order_id": order_id, "customer_id": cust_id,
            "order_date": date_str, "status": status,
            "total_amount": total, "payment_method": payment, "city": city,
        })

        for item in o.get("line_items", []):
            items_list.append({
                "order_id": order_id,
                "product_id": item.get("product_id"),
                "product_name": item.get("name", ""),
                "category": item.get("category", "عام"),
                "quantity": item.get("quantity", 1),
                "unit_price": float(item.get("price", 0)),
                "total_price": float(item.get("total", 0)),
            })

    orders_df = pd.DataFrame(orders_list)
    orders_df["order_date"] = pd.to_datetime(orders_df["order_date"], errors="coerce")
    orders_df["total_amount"] = pd.to_numeric(orders_df["total_amount"], errors="coerce").fillna(0)
    return orders_df, pd.DataFrame(items_list)


# ══════════════════════════════════════════════
#  SHOPIFY API LOADER
# ══════════════════════════════════════════════
def load_from_shopify(shop_url, access_token, max_orders=500):
    """سحب البيانات من Shopify Admin API"""
    try:
        shop_url = shop_url.rstrip("/")
        if not shop_url.startswith("https://"):
            shop_url = "https://" + shop_url
        base = f"{shop_url}/admin/api/2024-01"
        headers = {
            "X-Shopify-Access-Token": access_token,
            "Content-Type": "application/json",
        }

        all_orders = []
        params = {"limit": 250, "status": "any"}

        with st.spinner("⏳ جاري سحب الطلبات من Shopify..."):
            while len(all_orders) < max_orders:
                resp = requests.get(f"{base}/orders.json", headers=headers, params=params, timeout=15)
                if resp.status_code != 200:
                    return None, None, None, None, f"خطأ {resp.status_code}: {resp.text[:200]}"
                data = resp.json().get("orders", [])
                if not data:
                    break
                all_orders.extend(data)
                # Shopify pagination via Link header
                link = resp.headers.get("Link", "")
                if 'rel="next"' not in link:
                    break
                # استخرج page_info من الـ link
                import re
                m = re.search(r'page_info=([^&>]+).*rel="next"', link)
                if not m:
                    break
                params = {"limit": 250, "page_info": m.group(1)}

        if not all_orders:
            return None, None, None, None, "لم يتم العثور على طلبات"

        orders, items = parse_shopify_orders(all_orders)
        items = standardize_items(items)  # ← Standardize items columns
        customers = generate_customers_from_orders(orders)
        products = generate_products_from_items(items)
        return orders, items, customers, products, None

    except requests.exceptions.ConnectionError:
        return None, None, None, None, "❌ تعذّر الاتصال بالمتجر. تحقق من الرابط."
    except Exception as e:
        return None, None, None, None, str(e)


def parse_shopify_orders(raw_orders):
    orders_list, items_list = [], []
    status_map = {
        "fulfilled": "مكتمل", "unfulfilled": "قيد المعالجة",
        "cancelled": "ملغي", "refunded": "مرتجع", "partial": "جزئي",
    }
    for o in raw_orders:
        order_id = o.get("id")
        cust     = o.get("customer") or {}
        cust_id  = cust.get("id", 0)
        date_str = o.get("created_at", "")
        status   = status_map.get(o.get("fulfillment_status", ""), o.get("financial_status", ""))
        total    = float(o.get("total_price", 0))
        payment  = o.get("payment_gateway", "")
        addr     = o.get("billing_address") or {}
        city     = addr.get("city", "")

        orders_list.append({
            "order_id": order_id, "customer_id": cust_id,
            "order_date": date_str, "status": status,
            "total_amount": total, "payment_method": payment, "city": city,
        })

        for item in o.get("line_items", []):
            items_list.append({
                "order_id": order_id,
                "product_id": item.get("product_id"),
                "product_name": item.get("name", ""),
                "category": item.get("vendor", "عام"),
                "quantity": item.get("quantity", 1),
                "unit_price": float(item.get("price", 0)),
                "total_price": float(item.get("quantity", 1)) * float(item.get("price", 0)),
            })

    orders_df = pd.DataFrame(orders_list)
    orders_df["order_date"] = pd.to_datetime(orders_df["order_date"], errors="coerce")
    orders_df["total_amount"] = pd.to_numeric(orders_df["total_amount"], errors="coerce").fillna(0)
    return orders_df, pd.DataFrame(items_list)


# ══════════════════════════════════════════════
#  SAMPLE DATA GENERATOR
# ══════════════════════════════════════════════
def generate_sample_data():
    """توليد داتا تجريبية للعرض"""
    np.random.seed(42)
    n_orders = 2000
    n_customers = 400

    cities = ["عمان","دبي","الرياض","القاهرة","بيروت","الكويت","جدة","أبوظبي"]
    categories = ["إلكترونيات","ملابس","منزل ومطبخ","رياضة","جمال وعناية"]
    products_list = {
        "إلكترونيات": ["لابتوب","موبايل","سماعات","شاحن","ساعة ذكية","تابلت"],
        "ملابس": ["تيشيرت","بنطلون","جاكيت","حذاء","كاب"],
        "منزل ومطبخ": ["طنجرة","مقلاة","وسادة","ستارة","كوب"],
        "رياضة": ["كرة قدم","حذاء رياضي","دامبل","حصيرة يوغا"],
        "جمال وعناية": ["كريم","شامبو","عطر","مرطب"],
    }
    statuses = ["مكتمل"]*6 + ["ملغي","مرتجع"]
    payments = ["بطاقة ائتمان"]*5 + ["كاش","تحويل بنكي","محفظة إلكترونية"]

    start = datetime(2023, 1, 1)
    end   = datetime(2024, 12, 31)
    delta = (end - start).days

    orders_list, items_list = [], []
    for oid in range(1, n_orders + 1):
        cid   = np.random.randint(1, n_customers + 1)
        odate = start + pd.Timedelta(days=int(np.random.randint(0, delta)))
        stat  = np.random.choice(statuses)
        pay   = np.random.choice(payments)
        city  = np.random.choice(cities)
        n_items = np.random.randint(1, 5)
        total = 0
        for _ in range(n_items):
            cat  = np.random.choice(categories)
            prod = np.random.choice(products_list[cat])
            qty  = np.random.randint(1, 4)
            price= round(np.random.uniform(5, 600), 2)
            total += qty * price
            items_list.append({
                "order_id": oid, "product_id": abs(hash(prod)) % 200 + 1,
                "product_name": prod, "category": cat,
                "quantity": qty, "unit_price": price,
                "total_price": round(qty * price, 2),
            })
        orders_list.append({
            "order_id": oid, "customer_id": cid,
            "order_date": odate, "status": stat,
            "total_amount": round(total, 2),
            "payment_method": pay, "city": city,
        })

    orders_df = pd.DataFrame(orders_list)
    items_df  = pd.DataFrame(items_list)

    customers_df = pd.DataFrame({
        "customer_id": range(1, n_customers + 1),
        "customer_name": [f"زبون_{i}" for i in range(1, n_customers + 1)],
        "city": np.random.choice(cities, n_customers),
        "gender": np.random.choice(["ذكر","أنثى"], n_customers),
        "age": np.random.randint(18, 65, n_customers),
    })

    prods = items_df.groupby("product_id").agg(
        product_name=("product_name","first"),
        category=("category","first"),
        price=("unit_price","mean"),
    ).reset_index()
    prods["cost"] = prods["price"] * 0.6
    products_df = prods

    return orders_df, items_df, customers_df, products_df
