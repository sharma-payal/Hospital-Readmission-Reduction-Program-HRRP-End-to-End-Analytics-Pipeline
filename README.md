## Hospital Readmissions Reduction Program (HRRP) Analytics Pipeline**
* An end-to-end data engineering and analytics solution designed to process, clean, and model Medicare hospital readmission data.
* This project automates the workflow from raw CSV ingestion to MySQL database storage, targeted SQL analytics, and automated executive KPI reporting.

---

**Key Features:**

* **ETL & Data Engineering:** Automated data cleaning, schema validation, and column normalization via pandas (`01_data_engineering.py`).
* **Database Ingestion:** Secure, idempotent database connection and automated table loading into MySQL using SQLAlchemy and `mysql-connector` (`02_mysql_ingestion.py`).
* **Targeted SQL Analytics:** Custom SQL views and analytical queries to identify high-risk measures, outlier facilities, and state-level penalty exposure (`hospital.sql`).
* **Automated Executive Reporting:** Extraction of high-level KPIs into structured JSON output for downstream analytics and dashboards (`04_executive_report.py`, `executive_summary_report.json`).
* **Pipeline Orchestration:** Single-command execution runner to execute the full data lifecycle sequentially (`run_pipeline.py`).
