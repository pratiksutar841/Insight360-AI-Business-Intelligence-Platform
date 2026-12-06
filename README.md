# 🚀 DecisionAI – AI-Powered Business Intelligence Platform

<p align="center">

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red?style=for-the-badge&logo=streamlit)
![Google Gemini](https://img.shields.io/badge/Google-Gemini%203.5-blue?style=for-the-badge&logo=google)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analytics-black?style=for-the-badge&logo=pandas)
![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Dashboards-3F4F75?style=for-the-badge&logo=plotly)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Clustering-F7931E?style=for-the-badge&logo=scikit-learn)
![Statsmodels](https://img.shields.io/badge/Statsmodels-Forecasting-1f4e79?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

</p>

---

# 🌐 Live Demo

### 🚀 Try DecisionAI

https://ai-data-analyst-assistant-dihdjusjw4ciry6rcv5bhf.streamlit.app/

---

# 📖 Overview

DecisionAI is an **AI-powered Business Intelligence & Decision Analytics Platform** built with **Streamlit** and **Google Gemini** (`gemini-3.5-flash-lite`). It transforms raw CSV or Excel business datasets into cleaned data, verified KPIs, interactive dashboards, statistical forecasts, customer segments, scenario simulations, and board-ready reports.

Unlike LLM-only chatbots that hallucinate numbers, DecisionAI uses a **hybrid deterministic + Generative AI architecture**: all data cleaning, KPI calculations, anomaly detection, clustering, and forecasting are computed deterministically with Pandas, NumPy, Statsmodels, and Scikit-Learn before passing verified metrics to Google Gemini for reasoning and storytelling.

Upload any business dataset (or load one of the built-in sample datasets) and DecisionAI will automatically:

- Clean, validate, and score data quality
- Auto-detect the business domain (Retail, HR, Finance, Banking, Healthcare, Education, E-commerce, Fashion, Entertainment)
- Surface statistical anomalies, outliers, and concentration risks
- Build interactive Plotly dashboards and domain-specific KPIs
- Forecast future trends with 95% confidence bounds
- Simulate "What-If" business decisions with interactive sliders
- Segment records via K-Means clustering and filter data in plain English
- Answer text or **voice** questions and generate live charts in chat
- Export CSV, Excel workbooks, JSON KPIs, HTML Executive Briefs, and interactive Presentation Slide Decks

---

# 🏗️ Architecture

DecisionAI follows a **hybrid AI architecture** that separates deterministic computation from LLM reasoning:

```
Dataset (CSV / Excel / Built-in Sample)
    │
    ▼
Data Cleaning, Validation & Quality Scoring
    │
    ▼
Domain Detection & Dataset Profiling (9 Business Domains)
    │
    ├──► Business KPI Engine (Pandas)
    ├──► Anomaly & Outlier Radar (IQR / Period Shifts / Concentration)
    ├──► Time-Series Forecasting Engine (Statsmodels Holt-Winters)
    └──► K-Means Segmentation & What-If Simulator (Scikit-Learn / Pandas)
    │
    ▼
Verified Metrics & Context Builder
    │
    ▼
Google Gemini (gemini-3.5-flash-lite) + Offline Fallbacks
    │
    ├──► Conversational BI (Text + Voice + NL-to-Chart)
    ├──► AI Root-Cause & Scenario Evaluations
    ├──► Executive Reports
    └──► HTML Briefs & 5-Slide Interactive Presentations
```

### Why this architecture?

- ✅ Prevents incorrect KPI calculations and numeric hallucinations
- ✅ Keeps core analytics, dashboards, simulator, and offline charts functional even without an API key
- ✅ Protects against unsafe code execution by validating all LLM chart/filter outputs against `df.columns`
- ✅ Produces explainable, audit-ready insights and exports

---

# ✨ Features

## 📂 Smart Dataset Upload & Built-In Sample Datasets

- **CSV & Excel Support** (`.csv`, `.xlsx`, `.xls`) with automatic encoding fallback (`utf-8`, `cp1252`, `latin1`)
- **Built-in Sample Dataset Switcher** inside the sidebar (`⚡ Sample Datasets`) with 10 ready-to-explore datasets across Retail, HR, Finance, Banking, Healthcare, Education, E-commerce, and Entertainment
- Searchable, column-selectable, paginated **Dataset Preview** with filtered CSV download

---

## 🧹 Automated Data Cleaning & Quality Scoring

DecisionAI automatically performs:

- Missing value detection & reporting
- Duplicate row detection & handling
- Data type validation & column standardization
- Dataset quality score (0–100%), completeness metrics, and status rating

---

## 🧠 Executive Overview & Domain Detection

Automatically generates:

- Dataset summary (rows, columns, numeric/categorical/date breakdown, memory usage)
- Domain classification with confidence score across **9 supported domains**
- Domain-specific KPI cards (`kpis/`)
- Recommended KPIs, recommended charts, and rule-based business insights

---

## 🚨 Proactive Anomaly & Outlier Radar *(New)*

Automatically scans datasets on the **Overview** page to surface what needs attention without manual hunting:

- **Period-over-Period Shifts:** Flags sharp spikes or drops across time-series metrics
- **Statistical Outliers:** Uses IQR bounds to identify unusual numeric values (ignoring ID/code columns)
- **Concentration Risks:** Flags categories representing an outsized share (≥ 60%) of records
- **One-Click "Explain Why":** Sends the flagged anomaly to Gemini for likely causes, business impact, and investigation steps

---

## 📊 Interactive Business Dashboard

Interactive Plotly visualizations in the **Dashboard** page include:

- Sales Trend & Monthly Revenue
- Sales by Region, Category & Customer Segment
- Top Customers & Top Products
- Quantity Sold & Profit Margin Analysis
- Sales vs. Profit Scatter (with OLS trendline)
- Customer Distribution, Correlation Heatmap & Missing Values Chart

---

## 🔮 AI Forecasting & Trend Predictor *(New)*

Dedicated **Forecasting** page powered by `statsmodels`:

- Automatically detects date/time columns and non-ID numeric metrics
- Supports **Monthly**, **Weekly**, and **Daily** resampling with `sum` or `mean` aggregation
- Fits **Holt-Winters Seasonal**, **Holt Linear Trend**, or linear trend models depending on series length
- Plots historical values, 3–12 period forecasts, and **95% confidence bands** on an interactive Plotly chart
- Includes **🤖 Explain Forecast with AI** for executive trajectory & seasonality commentary

---

## 🎯 "What-If" Decision Simulator *(New)*

Dedicated **What-If Simulator** page for forward-looking scenario modeling:

- Adjusts **Price / Ticket Size**, **Volume / Demand**, **Operating Cost**, and **Discount Rate** sliders (or top numeric levers for non-sales datasets)
- Instantly displays **Baseline vs. Simulated** KPIs, deltas, percentage changes, and a grouped comparison bar chart
- Includes **🤖 Evaluate Scenario with AI** to check feasibility, upside opportunities, and margin risks

---

## 🧩 Smart Segments & Natural-Language Filter *(New)*

Dedicated **Smart Segments** page combining ML clustering and plain-English querying:

- **Auto-Segmentation (K-Means):** Standardizes selected numeric features (`StandardScaler` + `KMeans`), ranks clusters into clear business tiers (*High-Value*, *Core / Mid-Tier*, *Developing*, *At-Risk / Low*), visualizes segment share & scatter plots, downloads segmented CSVs, and generates an **AI Segment Action Plan**
- **Natural-Language Filter:** Type plain-English rules (e.g., `Profit < 0` or `Region = West and Sales > 500`); uses Gemini JSON filter specs with an offline regex fallback and strict column/operator validation (no `eval`/`exec`)

---

## 🤖 AI Business Assistant (Text, Voice & NL-to-Chart) *(Upgraded)*

Interactive conversational assistant powered by **Google Gemini**:

- **Business Q&A & Quick Actions:** Explain Dashboard, Growth Opportunities, Risk Analysis, CEO Report, Financial Analysis, Marketing Strategy
- **💬 Natural-Language Chart Builder *(New)*:** Ask for charts in plain English (e.g., *"Show a bar chart of top 10 categories"* or *"Plot sales trend"*). Gemini returns a validated JSON chart spec (with an offline fallback parser) and renders live interactive Plotly charts + data tables directly inside the chat
- **🎙️ Ask by Voice *(New)*:** Record spoken business or chart questions using Streamlit's `st.audio_input()` and transcribe via Gemini multimodal audio input directly into the assistant

---

## 📑 AI Executive Report Generator

Generates structured stakeholder reports covering:

- Executive Summary & KPI Analysis
- Key Findings, Opportunities, Challenges & Risks
- Strategic Recommendations & Conclusion

---

## 📤 Export Center *(Upgraded)*

Download and share insights in multiple formats:

- **CSV** cleaned dataset
- **Multi-Sheet Excel Workbook** (`.xlsx` with Cleaned Data, KPIs, and Recommendations)
- **JSON KPI Report**
- **AI Executive Report** (`.txt`)
- **🌐 Shareable HTML Executive Brief *(New)*:** Self-contained, print-ready HTML report containing KPI cards, executive summary, anomaly radar findings, and strategic recommendations
- **📽️ One-Click Presentation Slide Deck *(New)*:** Interactive 5-slide HTML deck with keyboard arrow navigation, fullscreen mode, and inline preview directly inside the Export page

---

# 🛠️ Technology Stack

| Category | Technology |
|----------|------------|
| Language | Python 3.10+ |
| Frontend | Streamlit |
| AI / LLM & Voice | Google Gemini API (`google-genai`, `gemini-3.5-flash-lite`) |
| Data Analysis | Pandas, NumPy |
| Forecasting | Statsmodels (`ExponentialSmoothing`) |
| Machine Learning | Scikit-Learn (`StandardScaler`, `KMeans`) |
| Visualization | Plotly, Matplotlib, Seaborn |
| Excel & Exports | OpenPyXL, XlsxWriter, HTML5/CSS3/JS |
| Configuration | Python-dotenv |

---

# 📸 Screenshots

## Overview
<img width="1920" height="899" alt="Screenshot (2272)" src="https://github.com/user-attachments/assets/b0314e1c-5780-45e4-8141-6be562ea9e68" />
<img width="1866" height="895" alt="Screenshot (2273)" src="https://github.com/user-attachments/assets/44627a4f-c684-4f60-b65b-9265b9a1e738" />
<img width="1894" height="894" alt="Screenshot (2274)" src="https://github.com/user-attachments/assets/43d97e03-b895-4131-b865-2a7d19b5d953" />

## Dashboard
<img width="1895" height="919" alt="Screenshot (2282)" src="https://github.com/user-attachments/assets/02a7cd28-3561-433c-9210-98d0dfb33a62" />
<img width="1864" height="907" alt="Screenshot (2283)" src="https://github.com/user-attachments/assets/0438def1-cd67-423b-b310-32727bc6889e" />

## AI Assistant
<img width="1891" height="907" alt="Screenshot (2293)" src="https://github.com/user-attachments/assets/96e5bfed-c44e-43d1-ac92-3f202b823135" />

## Export Center
<img width="1874" height="905" alt="Screenshot (2299)" src="https://github.com/user-attachments/assets/34e28735-3820-4dd2-bd0d-e8da9d2b99e2" />

---

# 🚀 Installation & Setup

### 1. Navigate to the project folder

```bash
cd DecisionAI-AI-Powered-Business-Intelligence-Platform-main
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=YOUR_API_KEY
```

> **Note:** Core analytics, dashboards, anomaly detection, What-If simulations, K-Means segmentation, offline NL charts, and exports also work without an API key. Adding `GEMINI_API_KEY` unlocks AI Assistant Q&A, voice transcription, AI executive summaries, anomaly root-cause explanations, and AI scenario/forecast critiques.

### 4. Run the application

```bash
streamlit run app.py
```

Then open **http://localhost:8501** in your browser.

---

# 📂 Project Structure

```
DecisionAI-AI-Powered-Business-Intelligence-Platform-main
│
├── app.py
├── requirements.txt
├── .env
├── README.md
│
├── components/
│   ├── ai_assistant.py
│   ├── dashboard.py
│   ├── export_page.py
│   ├── footer.py
│   ├── forecasting.py
│   ├── metrics.py
│   ├── overview.py
│   ├── reports.py
│   ├── segmentation.py
│   ├── sidebar.py
│   ├── simulator.py
│   └── theme.py
│
├── utils/
│   ├── ai_context.py
│   ├── analytics.py
│   ├── anomaly_detector.py
│   ├── business_recommendations.py
│   ├── business_recommendations_v2.py
│   ├── chart_assistant.py
│   ├── charts.py
│   ├── data_cleaning.py
│   ├── data_utils.py
│   ├── dataset_detector.py
│   ├── domain_router.py
│   ├── dynamic_recommendation.py
│   ├── executive_summary.py
│   ├── export.py
│   ├── forecasting.py
│   ├── gpt_engine.py
│   ├── insight_utils.py
│   ├── prompt_builder.py
│   ├── segmentation.py
│   └── viz_utils.py
│
├── kpis/
│   ├── banking_kpis.py
│   ├── ecommerce_kpis.py
│   ├── education_kpis.py
│   ├── entertainment_kpis.py
│   ├── fashion_kpis.py
│   ├── finance_kpis.py
│   ├── healthcare_kpis.py
│   ├── hr_kpis.py
│   └── retail_kpis.py
│
├── recommendations/
│   └── ... (domain-specific recommendation modules)
│
├── datasets/
│   └── ... (10 built-in sample CSV datasets)
│
└── styles/
    └── style.css
```

---

# 📊 Workflow

```
Upload Dataset (or Load Built-in Sample)
        │
        ▼
Automated Data Cleaning & Validation
        │
        ▼
Domain Detection & Dataset Profiling
        │
        ▼
Deterministic KPIs + Anomaly Radar
        │
        ├──► Interactive Dashboard
        ├──► Time-Series Forecasting
        ├──► What-If Decision Simulator
        ├──► Smart Segments & AI Filter
        └──► AI Assistant (Text + Voice + NL Charts)
        │
        ▼
Export Center (CSV, Excel, JSON, HTML Brief, Interactive Slide Deck)
```

---

# 📜 License

This project is licensed under the MIT License.

---

# 👨‍💻 Author & Maintainer

## Pratik Sutar

AI & Data Science Developer

- Enhanced and extended DecisionAI with Proactive Anomaly Radar, AI Time-Series Forecasting, What-If Decision Simulator, K-Means Smart Segmentation & Natural-Language Filtering, Voice-to-Insight & NL-to-Chart in AI Assistant, Sample Dataset Switcher, Shareable HTML Executive Briefs, and Interactive Presentation Slide Decks.
- Original base platform credit: Pruthvi M (MIT License).
