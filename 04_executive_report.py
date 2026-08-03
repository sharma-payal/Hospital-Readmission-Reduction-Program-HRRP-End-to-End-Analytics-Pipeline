import json
import urllib.parse
import pandas as pd
from sqlalchemy import create_engine

# 1. Connection Setup
DB_USER = "root"
DB_PASS = "Angelshar@@2602"  # Update with your password
DB_HOST = "localhost"
DB_PORT = "3306"
DB_NAME = "hospital_db"

encoded_pass = urllib.parse.quote_plus(DB_PASS)
engine = create_engine(f"mysql+mysqlconnector://{DB_USER}:{encoded_pass}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

print("=== GENERATING EXECUTIVE SUMMARY REPORT ===")

# 2. Extract KPI Views
df_summary = pd.read_sql("SELECT * FROM kpi_overall_penalty_summary;", con=engine)
df_measures = pd.read_sql("SELECT * FROM kpi_measure_performance ORDER BY condition_penalty_rate_pct DESC;", con=engine)
df_top_states = pd.read_sql("SELECT * FROM kpi_state_risk_ranking ORDER BY state_avg_readmission_ratio DESC LIMIT 5;", con=engine)

# 3. Compile Business Metrics
report = {
    "pipeline_status": "Success",
    "national_overview": {
        "total_unique_hospitals": int(df_summary["total_unique_hospitals"].iloc[0]),
        "high_risk_case_percentage": float(df_summary["high_risk_percentage"].iloc[0]),
        "national_avg_excess_ratio": float(df_summary["national_avg_excess_ratio"].iloc[0])
    },
    "highest_risk_condition": {
        "measure": df_measures["Measure_Name"].iloc[0],
        "penalty_rate_pct": float(df_measures["condition_penalty_rate_pct"].iloc[0]),
        "avg_excess_ratio": float(df_measures["avg_excess_readmission_ratio"].iloc[0])
    },
    "top_5_at_risk_states": df_top_states[["State", "state_avg_readmission_ratio"]].to_dict(orient="records")
}

# 4. Save to Executive Summary File
with open("executive_summary_report.json", "w") as f:
    json.dump(report, f, indent=4)

print("Report generated successfully -> executive_summary_report.json\n")
print(json.dumps(report, indent=4))