# PhonePe Pulse – Transaction Insights

Analyse and visualise aggregated PhonePe payment data across Indian states, districts, and pincodes using SQL, Python, and Streamlit.

---

## Project Structure

```
phonepe_project/
│
├── data_extraction/
│   └── load_data.py          # ETL pipeline: JSON → MySQL
│
├── notebooks/
│   └── PhonePe_EDA.ipynb     # Full exploratory analysis (20+ charts)
│
├── sql_queries/
│   ├── schema.sql             # DB schema creation
│   └── business_queries.sql  # 10 analytical SQL queries
│
├── streamlit_app/
│   └── app.py                # Interactive dashboard
│
└── requirements.txt
```

---

## Setup Instructions

### 1. Clone the PhonePe Data Repository
```bash
git clone https://github.com/PhonePe/pulse.git
```

### 2. Create a Python Virtual Environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Mac / Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up the MySQL Database
```bash
mysql -u root -p < sql_queries/schema.sql
```

### 5. Run the ETL Pipeline
Edit `data_extraction/load_data.py` and update:
- `PULSE_PATH` → path to your cloned pulse repo
- `DB_CONFIG` → your MySQL credentials

Then run:
```bash
python data_extraction/load_data.py
```

### 6. Open the Jupyter Notebook
```bash
jupyter notebook notebooks/PhonePe_EDA.ipynb
```

### 7. Launch the Streamlit Dashboard
```bash
streamlit run streamlit_app/app.py
```

---

## Streamlit Secrets (optional for deployment)

Create `.streamlit/secrets.toml`:
```toml
DB_HOST     = "localhost"
DB_USER     = "root"
DB_PASSWORD = "your_password"
DB_NAME     = "phonepe_pulse"
```

---

## Technologies Used

- Python 3.10+
- MySQL 8
- Pandas, NumPy, Matplotlib, Seaborn, Plotly
- Streamlit
- Jupyter Notebook

---

## Data Source

[PhonePe Pulse GitHub Repository](https://github.com/PhonePe/pulse)
