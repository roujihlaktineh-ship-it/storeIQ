# 🛒 StoreIQ - Smart Store Analytics Platform

<div align="center">

**Advanced Analytics & AI-Powered Intelligence for E-Commerce**

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-green?logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

**[English](#english) | [العربية](#arabic)**

</div>

---

## English

### 📋 Overview

**StoreIQ** is a comprehensive e-commerce analytics platform that provides real-time insights into store performance, customer behavior, and sales trends. The platform supports multiple data sources (WooCommerce, Shopify, CSV) and includes AI-powered analysis using Hugging Face Llama-3 model.

### ✨ Key Features

- 📊 **Real-time Sales Analytics** - Track revenue, orders, and trends
- 👥 **Customer RFM Analysis** - Recency, Frequency, Monetary segmentation
- 🎯 **K-Means Clustering** - Automated customer segmentation
- 📈 **Sales Forecasting** - LSTM-based predictions
- 🔍 **Anomaly Detection** - Identify suspicious patterns
- 🎁 **Smart Recommendations** - Product suggestions based on analytics
- 💬 **AI Chatbot** - Natural language queries with Hugging Face Llama-3
- 🌍 **Multi-language Support** - Arabic, English, German

### 🏗️ Project Structure

```
StoreIQ/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── .env                            # Environment variables (not in git)
├── .gitignore                      # Git ignore rules
├── README.md                       # This file
│
├── pages_backup/                   # All analytics pages
│   ├── home.py                     # Data loading interface
│   ├── sales.py                    # Sales analysis
│   ├── customers_rfm.py            # RFM segmentation
│   ├── clustering.py               # Customer clustering
│   ├── forecasting.py              # Sales forecasting
│   ├── anomaly.py                  # Anomaly detection
│   ├── recommendations.py          # Product recommendations
│   └── chatbot.py                  # AI-powered chatbot
│
├── utils/                          # Utility modules
│   ├── data_loader.py              # Multi-source data loading
│   ├── translations.py             # Multi-language support
│   └── __init__.py
│
└── data/                           # Sample datasets (not in git)
    ├── customers.csv
    ├── orders.csv
    └── order_items.csv
```

### 🚀 Getting Started

#### Prerequisites
- Python 3.10+
- pip (Python package manager)
- Git

#### Installation

1. **Clone the repository**
```bash
git clone https://github.com/roujihlaktineh-ship-it/storeIQ.git
cd storeIQ
```

2. **Create virtual environment**
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows PowerShell
# or
source .venv/bin/activate   # macOS/Linux
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
# Edit .env and add:
# HUGGING_API_KEY=hf_your_token_from_huggingface
```

5. **Run the application**
```bash
streamlit run app.py
```

App opens at: `http://localhost:8501`

### 📊 Data Sources

#### CSV Upload
- Upload your own orders, customers, and items CSV files
- Supports multiple column name formats (auto-standardized)
- Handles missing columns gracefully

#### WooCommerce
- Real-time store sync
- Automatic data standardization
- Orders, customers, and products

#### Shopify
- Store domain + access token
- Full API integration
- Automatic column mapping

#### Demo Data
- Pre-generated sample data for testing
- ~2000 sample orders
- No configuration needed

### 🤖 AI Chatbot Features

- **Model**: Meta-Llama-3-8B-Instruct (Hugging Face)
- **Fallback**: Mistral-7B-Instruct-v0.2
- **Context**: Automatic extraction from your store data
- **Languages**: Arabic, English, German

### 📈 Analytics Pages

| Page | Features | Technologies |
|------|----------|---------------|
| Sales | Revenue trends, top products | Pandas, Plotly |
| RFM Analysis | Customer segmentation | RFM Scoring |
| Clustering | K-Means segmentation | scikit-learn, PCA |
| Forecasting | 30/60/90-day predictions | LSTM, TensorFlow |
| Anomaly Detection | Suspicious patterns | Isolation Forest |
| Recommendations | Product suggestions | Collaborative Filtering |
| Chatbot | Natural language queries | Hugging Face Llama-3 |

### 🔐 Security & Privacy

**Never committed to GitHub:**
- `.env` files (API keys, tokens)
- `.venv/`, `venv/` directories
- CSV data files
- `__pycache__/`, `.pyc` files
- Log files
- Customer data

All sensitive data excluded via `.gitignore`

### 📚 Dependencies

See [requirements.txt](requirements.txt) for complete list.

### 🐛 Troubleshooting

#### "HF Token NOT found"
1. Get token: https://huggingface.co/settings/tokens
2. Add to `.env`: `HUGGING_API_KEY=hf_your_token`
3. Restart Streamlit

#### "product_name KeyError"
- Use demo data first to test
- Ensure CSV has product name column

#### Data won't load from WooCommerce/Shopify
- Verify API credentials
- Check API permissions
- Test store URL format

### 📖 Resources

- [Streamlit Docs](https://docs.streamlit.io/)
- [Hugging Face API](https://huggingface.co/docs/hub/api)
- [Plotly Charting](https://plotly.com/python/)
- [scikit-learn ML](https://scikit-learn.org/)

### 📄 License

MIT License - see LICENSE file for details

### 👤 Author

**Rouji Hlaktineh**
- GitHub: [@roujihlaktineh-ship-it](https://github.com/roujihlaktineh-ship-it)

---

## Arabic

### 📋 نظرة عامة

**StoreIQ** منصة شاملة لتحليل المتاجر الإلكترونية توفر رؤية حقيقية عن أداء المتجر وسلوك العملاء. تدعم عدة مصادر بيانات وتشمل تحليلاً ذكياً بـ Hugging Face Llama-3.

### ✨ المميزات الرئيسية

- 📊 **تحليل المبيعات** - تابع الإيرادات والطلبات
- 👥 **تحليل RFM** - تقسيم العملاء
- 🎯 **التجميع** - تقسيم عملاء ذكي
- 📈 **التنبؤ** - توقع المبيعات
- 🔍 **كشف الشذوذ** - اكتشاف الأنماط المريبة
- 🎁 **التوصيات** - اقتراحات منتجات
- 💬 **مساعد ذكي** - استعلامات بـ Llama-3
- 🌍 **متعدد اللغات** - العربية، الإنجليزية، الألمانية

### 🚀 البدء السريع

```bash
# 1. استنساخ المستودع
git clone https://github.com/roujihlaktineh-ship-it/storeIQ.git
cd storeIQ

# 2. إنشاء بيئة افتراضية
python -m venv .venv
.venv\Scripts\Activate.ps1

# 3. تثبيت المكتبات
pip install -r requirements.txt

# 4. إضافة HUGGING_API_KEY إلى .env

# 5. التشغيل
streamlit run app.py
```

---

**آخر تحديث:** May 2026