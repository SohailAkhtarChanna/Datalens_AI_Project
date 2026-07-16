# DataLens AI 🔍
### AI-Powered Exploratory Data Analysis Tool

Upload any CSV dataset and get instant statistical analysis, interactive visualizations, and an AI-written narrative explaining your data — powered by Google Gemini.

---

## ✨ Features

- **Automated EDA** — shape, types, missing values, outliers, duplicates detected instantly
- **6+ Interactive Charts** — histograms, correlation heatmap, box plots, bar charts, scatter matrix
- **AI Data Story** — Gemini reads your data and writes a plain-English executive summary
- **PDF Export** — download a professional report with all stats and the AI narrative
- **Demo Datasets** — try instantly with Titanic, Iris, or Boston Housing

## 🛠️ Tech Stack

| Layer | Tools |
|-------|-------|
| Frontend | Streamlit, custom CSS |
| Visualization | Plotly |
| Data Processing | Pandas, NumPy |
| AI Narrative | Google Gemini 1.5 Flash API |
| PDF Export | ReportLab |

## 🚀 Run Locally

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/datalens-ai.git
cd datalens-ai

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

## 🔑 Gemini API Key

Get a **free** API key at [aistudio.google.com](https://aistudio.google.com/app/apikey)  
Enter it in the sidebar when the app launches.

## 📁 Project Structure

```
datalens-ai/
├── app.py                    # Main Streamlit application
├── requirements.txt
├── assets/
│   └── style.css             # Custom dark theme
├── components/
│   ├── charts.py             # All Plotly visualizations
│   ├── summary_cards.py      # Metric cards UI
│   └── sidebar.py            # Sidebar with API key input
└── utils/
    ├── data_analyzer.py      # Core EDA engine
    ├── gemini_narrator.py    # Gemini API integration
    └── report_generator.py   # PDF report builder
```

## 📸 Screenshots

> Upload screenshot here after running

---

Built by **Sohail Akhtar** · BS Computer Science, Sukkur IBA University  
[LinkedIn](https://linkedin.com/in/sohail-akhtar-669968403) · [GitHub](https://github.com/SohailAkhtarChanna)
