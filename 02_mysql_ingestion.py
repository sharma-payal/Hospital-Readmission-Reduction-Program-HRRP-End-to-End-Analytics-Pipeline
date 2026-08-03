from pathlib import Path
import urllib.parse
import pandas as pd
from sqlalchemy import create_engine, text
import mysql.connector

# 1. Direct file load from the terminal

df = pd.read_csv("Cleaned_Hospital_Readmissions_Phase2.csv")
print("Cleaned csv has been successfully loaded", df.shape)

# Selects a subset of key columns rather than printing all ~16+ columns, keeping your terminal view neat and scannable.
preview_cols = ['Facility ID', 'Measure Name', 'Excess Readmission Ratio', 'Penalty_Status', 'Readmission_Variance', 'Discharge_Volume_Category', 'Is_Outlier']
# Prints the top 5 rows of those specific columns so you can visually verify that your calculations worked before moving to Phase 3.
print(df[preview_cols].head(7))


## 2. Database Configuration

DB_USER = "root"
DB_PASS = "Angelshar@@2602"
DB_HOST = "localhost"
DB_PORT = "3306"
DB_NAME = "hospital_db"

# Safely encode special characters in the password (e.g. '@' becomes '%40')
encoded_pass = urllib.parse.quote_plus(DB_PASS)


##3. Connect to Mysql Server, create the database if it doesnot exist

root_engine_uri = f"mysql+mysqlconnector://{DB_USER}:{encoded_pass}@{DB_HOST}:{DB_PORT}/"
root_engine = create_engine(root_engine_uri)
with root_engine.connect() as conn:
    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB_NAME};"))
    conn.commit()
    print(f"Database '{DB_NAME}' verified or created successfully.")


## 4. Connect directly to target database 'hospital_db'
db_engine_uri = f"mysql+mysqlconnector://{DB_USER}:{encoded_pass}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
db_engine = create_engine(db_engine_uri)

## 5. Standardize Column Names (replace spaces and hyphens with underscores)
df.columns = [col.strip().replace(" ", "_").replace("-", "_") for col in df.columns]

## 6. Ingest DataFrame into MySQL
df.to_sql(
    name="hospital_readmissions",
    con=db_engine,
    if_exists="replace",  # Overwrites the table if it already exists
    index=False           # Do not write pandas row index into MySQL
)

print(f"Successfully loaded {len(df)} rows into MySQL table 'hospital_readmissions'!")