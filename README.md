<div align="center">

# 📊 Insight360 AI
### *Next-Generation Hybrid Business & Decision Intelligence Platform*

Turn raw CSV or Excel data into **verified KPIs**, **proactive anomaly alerts**, **statistical forecasts**, **K-Means customer segments**, **What-If simulations**, **voice & natural-language charts**, and **board-ready slide decks** — powered by deterministic Python analytics + **Google Gemini**.

<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Streamlit-1.51%2B-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit" />
  <img src="https://img.shields.io/badge/Google%20Gemini-3.5%20Flash%20Lite-4285F4?style=for-the-badge&logo=google&logoColor=white" alt="Gemini" />
  <img src="https://img.shields.io/badge/Plotly-Interactive%20BI-3F4F75?style=for-the-badge&logo=plotly&logoColor=white" alt="Plotly" />
  <img src="https://img.shields.io/badge/Scikit--Learn-Clustering-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white" alt="Scikit-Learn" />
  <img src="https://img.shields.io/badge/Statsmodels-Forecasting-1F4E79?style=for-the-badge" alt="Statsmodels" />
  <img src="https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge" alt="MIT License" />
</p>

<p>
  <a href="https://insight360-ai-business-intelligence-platformgit-bkwyufm4awrnq8.streamlit.app/" target="_blank">
    <img src="https://img.shields.io/badge/🚀%20Live%20Demo-Launch%20Insight360%20AI-00C853?style=for-the-badge" alt="Live Demo" />
  </a>
</p>

<p>
  <a href="https://insight360-ai-business-intelligence-platformgit-bkwyufm4awrnq8.streamlit.app/">Live App</a> •
  <a href="#-why-insight360-ai">Overview</a> •
  <a href="#-core-capabilities">Capabilities</a> •
  <a href="#-hybrid-architecture">Architecture</a> •
  <a href="#-product-showcase">Screenshots</a> •
  <a href="#-quick-start">Quick Start</a> •
  <a href="#-project-structure">Structure</a>
</p>

</div>

---

## 🌐 Live Deployment

> **Try Insight360 AI directly in your browser:**  
> 👉 **https://insight360-ai-business-intelligence-platformgit-bkwyufm4awrnq8.streamlit.app/**

---

## 🌟 Why Insight360 AI?

Most AI data tools let an LLM guess numbers from raw rows — leading to **metric hallucinations**.  
**Insight360 AI** pairs a **deterministic analytics engine** (`Pandas`, `NumPy`, `Statsmodels`, `Scikit-Learn`) with **Google Gemini** so every KPI, outlier, cluster, and forecast is **mathematically computed first**, and AI is used strictly for **reasoning, voice interaction, visualization planning, and executive storytelling**.

| Traditional BI Dashboards | LLM-Only Chatbots | **Insight360 AI (Hybrid Engine)** |
| :--- | :--- | :--- |
| Static charts you must inspect manually | Hallucinates KPIs & totals | ✅ **100% deterministic KPIs** verified before AI reasoning |
| No natural-language interaction | Breaks on complex filtering | ✅ **Text, Voice & NL-to-Chart** validated safely against columns |
| Backward-looking only | No statistical forecasting | ✅ **Holt-Winters Forecasting**, **What-If Simulator** & **Anomaly Radar** |
| Hard to share outside tool | Plain-text output only | ✅ **HTML Executive Briefs**, **Excel Workbooks** & **5-Slide Decks** |

---

## ✨ Core Capabilities

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🚨 Proactive Anomaly & Outlier Radar</h3>
      <ul>
        <li>Scans time-series spikes/drops, IQR numeric outliers, and category concentration risks (≥ 60%).</li>
        <li>Ignores ID/code columns automatically to prevent false alarms.</li>
        <li>One-click <strong>🤖 Explain Why</strong> root-cause analysis via Gemini.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>🔮 AI Forecasting & Trend Predictor</h3>
      <ul>
        <li>Auto-detects date columns and non-ID numeric metrics.</li>
        <li>Fits <strong>Holt-Winters Seasonal</strong>, <strong>Holt Linear</strong>, or trend models across Monthly/Weekly/Daily frequencies.</li>
        <li>Plots 3–12 period projections with <strong>95% confidence bounds</strong> + AI commentary.</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🎯 "What-If" Decision Simulator</h3>
      <ul>
        <li>Interactive sliders for <strong>Price, Volume, Operating Cost & Discounts</strong> (or dynamic numeric levers).</li>
        <li>Real-time <strong>Baseline vs. Simulated</strong> KPI cards, deltas & grouped charts.</li>
        <li><strong>🤖 Evaluate Scenario with AI</strong> checks feasibility and margin risk.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>🧩 Smart Segments & AI Filter</h3>
      <ul>
        <li><strong>K-Means Clustering</strong> ranks records into clear business tiers (<em>High-Value</em>, <em>Mid-Tier</em>, <em>At-Risk</em>) with CSV export & AI playbook.</li>
        <li><strong>Plain-English Filter</strong> (e.g., <code>Profit &lt; 0</code>) with Gemini JSON parsing, offline regex fallback & zero <code>eval()</code>.</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🤖 Voice + Natural-Language Chart Assistant</h3>
      <ul>
        <li><strong>💬 NL-to-Chart:</strong> Ask <em>"Plot top 10 categories by profit"</em> to render interactive Plotly charts + data tables right inside chat.</li>
        <li><strong>🎙️ Ask by Voice:</strong> Record spoken questions directly via <code>st.audio_input()</code> using Gemini multimodal audio.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>📤 Executive Export & Slide Deck</h3>
      <ul>
        <li>One-click <strong>CSV</strong>, <strong>Multi-Sheet Excel</strong> (Data, KPIs, Recommendations), and <strong>JSON KPI</strong> exports.</li>
        <li><strong>🌐 Shareable HTML Executive Brief</strong> (print-to-PDF ready).</li>
        <li><strong>📽️ Interactive 5-Slide HTML Deck</strong> with arrow-key navigation, fullscreen mode & live inline preview.</li>
      </ul>
    </td>
  </tr>
</table>

### Supported Business Domains (Auto-Detected)
`🛒 Retail` · `👥 HR` · `💰 Finance` · `🏦 Banking` · `🏥 Healthcare` · `🎓 Education` · `🛍️ E-Commerce` · `👗 Fashion` · `🎬 Entertainment`

---

## 🏗️ Hybrid Architecture

```mermaid
flowchart TD
    A["📂 CSV / Excel Upload or 10 Built-in Sample Datasets"] --> B["🧹 Automated Data Cleaning & Quality Scoring"]
    B --> C["🧠 Domain Auto-Detection (9 Industries)"]
    C --> D1["📈 Pandas KPI Engine"]
    C --> D2["🚨 Anomaly & Outlier Radar"]
    C --> D3["🔮 Statsmodels Forecasting"]
    C --> D4["🧩 K-Means & What-If Simulator"]
    D1 & D2 & D3 & D4 --> E["🛡️ Verified Context Builder"]
    E --> F["✨ Google Gemini 3.5 Flash Lite + Offline Fallbacks"]
    F --> G1["💬 Text, Voice & NL-to-Chart BI"]
    F --> G2["📑 AI Reports & Root-Cause Analysis"]
    F --> G3["📽️ HTML Briefs & 5-Slide Interactive Deck"]
```

---

## 📸 Product Showcase

| 1. Dataset Upload & Landing Screen | 2. AI Executive Summary & Performance |
| :---: | :---: |
| ![Landing Screen](screenshots/Page-1.png) | ![AI Executive Summary](screenshots/Page-2.png) |
| **Clean 1st-page upload UI + collapsed Sample Datasets & live Gemini status** | **Instant executive headline, performance highlights, opportunities & quality checks** |

| 3. Executive Overview & Domain Detection | 4. Interactive Business Dashboard |
| :---: | :---: |
| ![Executive Overview](screenshots/Page-3.png) | ![Business Dashboard](screenshots/Page-4.png) |
| **Auto-detected domain confidence, KPI cards & Proactive Anomaly Radar** | **Interactive Plotly charts, correlation heatmaps & trend analysis** |

| 5. What-If Decision Simulator | 6. Smart Segments & AI Filter |
| :---: | :---: |
| ![What-If Decision Simulator](screenshots/Page-5.png) | ![Smart Segments](screenshots/Page-6.png) |
| **Real-time lever simulation with Baseline vs. Simulated impact & AI critique** | **K-Means clustering tiers, segment scatter plots & plain-English filtering** |

<div align="center">

#### 7. Cleaned Dataset Preview & Conversational AI Assistant (Text · Voice · NL Charts)
<img src="screenshots/Page-7.png" alt="AI Assistant and Dataset Preview" width="88%" />

</div>

---

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/pratiksutar841/Insight360-AI-Business-Intelligence-Platform.git
cd Insight360-AI-Business-Intelligence-Platform
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Gemini API Key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=YOUR_API_KEY
```

> **Works Offline Too:** Data cleaning, KPIs, dashboards, What-If simulations, K-Means segmentation, anomaly detection, offline NL charts, and all exports run even without an API key. Adding `GEMINI_API_KEY` enables AI Assistant Q&A, voice transcription, AI reports, anomaly root-cause analysis, and AI scenario/forecast critiques.

### 4. Launch the platform

```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## 🛠️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend & App** | Python 3.10+, Streamlit (`st.audio_input`, `components.v1.html`) |
| **Generative AI & Voice** | Google Gemini API (`google-genai`, `gemini-3.5-flash-lite`) |
| **Analytics & ML** | Pandas, NumPy, Statsmodels (`ExponentialSmoothing`), Scikit-Learn (`StandardScaler`, `KMeans`) |
| **Visualization** | Plotly Express & Graph Objects, Matplotlib, Seaborn |
| **Exports & Config** | OpenPyXL, XlsxWriter, HTML5/CSS3/JS, Python-dotenv |

---

## 📂 Project Structure

<details>
<summary><b>Click to expand full project layout</b></summary>

```text
Insight360-AI-Business-Intelligence-Platform/
├── app.py                        # Main Streamlit entry point & page router
├── requirements.txt              # Python dependencies
├── .env                          # Local API key configuration (gitignored)
├── README.md
│
├── components/                   # Modular Streamlit UI pages
│   ├── ai_assistant.py           # Conversational BI + Voice + NL-to-Chart
│   ├── dashboard.py              # Interactive Plotly dashboard suite
│   ├── export_page.py            # CSV, Excel, JSON, HTML Brief & Slide Deck
│   ├── footer.py                 # App footer
│   ├── forecasting.py            # Time-series predictor UI
│   ├── metrics.py                # KPI metric components
│   ├── overview.py               # Executive overview + Proactive Anomaly Radar
│   ├── reports.py                # AI Executive Report generator
│   ├── segmentation.py           # K-Means Smart Segments + NL Filter
│   ├── sidebar.py                # Uploader, sample datasets, AI status & nav
│   ├── simulator.py              # What-If Decision Simulator UI
│   └── theme.py                  # Custom styling loader
│
├── utils/                        # Deterministic engines & AI helpers
│   ├── analytics.py              # Core KPI & summary engine
│   ├── anomaly_detector.py       # IQR, spike & concentration radar
│   ├── chart_assistant.py        # NL-to-Plotly spec builder + fallback
│   ├── charts.py                 # Dashboard chart builders
│   ├── data_cleaning.py          # Automated cleaning & quality scoring
│   ├── dataset_detector.py       # 9-domain classifier
│   ├── domain_router.py          # Domain KPI & recommendation router
│   ├── dynamic_recommendation.py # Rule-based insights & chart suggestions
│   ├── executive_summary.py      # Summary generator
│   ├── export.py                 # CSV, Excel, JSON, HTML Brief & Slide Deck
│   ├── forecasting.py            # Statsmodels Holt-Winters forecaster
│   ├── gpt_engine.py             # Lazy Gemini client, text & voice engine
│   ├── prompt_builder.py         # Grounded business prompt constructor
│   └── segmentation.py           # K-Means clustering & safe NL filter
│
├── kpis/                         # Domain-specific KPI calculators (9 industries)
├── recommendations/              # Domain-specific strategy modules
├── datasets/                     # 10 built-in sample CSV datasets
├── screenshots/                  # Page-1.png ... Page-7.png
└── styles/
    └── style.css
```

</details>

---

## 👨‍💻 Author & Maintainer

<div align="center">

### **Pratik Sutar**
*AI & Data Science Developer*

[![GitHub](https://img.shields.io/badge/GitHub-pratiksutar841-181717?style=for-the-badge&logo=github)](https://github.com/pratiksutar841)

*Extended & upgraded with Proactive Anomaly Radar, AI Time-Series Forecasting, What-If Decision Simulator, K-Means Smart Segmentation, Plain-English Data Filtering, Voice-to-Insight, Natural-Language Chart Builder, Sample Dataset Switcher, HTML Executive Briefs, and Interactive 5-Slide Presentations.*

---

Licensed under the **MIT License** 

</div>
