## Importing Libraries

from pathlib import Path
import pandas as pd
import numpy as np


# # Set display options for clear terminal reading
pd.set_option('display.max_columns',None)  # Setting this to None forces Pandas to show every single column without hiding any.
pd.set_option('display.width',1000) # Setting the character width to 1000 forces Pandas to print each row as a single wide line instead of wrapping it into a messy block.

#1. Load raw dataset

df = pd.read_csv("FY_2026_Hospital_Readmissions_Reduction_Program_Hospital.csv")
print("Data loaded successfully! Shape:", df.shape)


##2. Date Casting (explicitly casting the dates format into datetime)

df['Start Date'] = pd.to_datetime(df['Start Date'], format = '%m/%d/%Y')
df['End Date'] = pd.to_datetime(df['End Date'], format = '%m/%d/%Y')


##3. Handle Text Supressions and Clean Numeric Readmissions

# 3(a) Creating a flag first to preserve the context before coercing without loosing the information of the too few to report
# This creates a new boolean column that replaces row that says "Too few to report" with "True" and rest of the rows "False"
df['Is_Supressed'] = df['Number of Readmissions'] == 'Too Few to Report'

# 3(b) errors = 'coerce' tells pd.to_numeric to force convert the invalid data into NaN (Not a Number), without crashing the code when it encounters unconvertible values.
df['Number of Readmissions Clean'] = pd.to_numeric(df['Number of Readmissions'], errors = 'coerce')

# 3(c) We are performing Imputation (Replacing null or missimg values with estimated, calculated or default values to ensure a dataset is complete and ready for modeling)
# There are two operations being performed in this code of line.
# fillna(0) find and replaces all null values with 0 &&&&&&&& change the type of the entire column as integer because missing values often cause pandas to treat non numeric columns as decimal floats.
df['Footnote'] = df['Footnote'].fillna(0).astype(int)


## 4 Outlier Detection, IQR is calculated to detect extreme values.

Q1 = df['Excess Readmission Ratio'].quantile(0.25)
Q3 = df['Excess Readmission Ratio'].quantile(0.75)

IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR
df['Is_Outlier'] = (df['Excess Readmission Ratio'] < lower_bound) | (df['Excess Readmission Ratio'] > upper_bound)

##5 Domain Aware Feature Engineering
# a) Creating a Binary Target variable for ML

df['Penalty_Status'] = (df['Excess Readmission Ratio'] > 1.0).astype(int)

# b) Calculating data metrics 
df['Readmission_Variance'] = df['Predicted Readmission Rate'] - df['Expected Readmission Rate']

# c) Discharge volume binning
# REASON : Transforming continuous data into discrete categories makes patterns easier to see, 
# helps certain machine learning models run better, and turns complex numbers into simple groups like small, medium, or large. It helps people underst
# It segments numeric data into distinct bins.
# It transforms continuous numerical data into discrete categorical labels.

df['Discharge_Volume_Category'] = pd.cut(
    df['Number of Discharges'],
    bins=[-np.inf, 100, 300, 500, np.inf],
    labels=['Small (<100)', 'Medium (100-300)', 'Large (300-500)', 'High-Volume (>500)']
)

print(" Feature engineering completed.")
print(f" - Penalized hospital instances (Penalty_Status = 1): {df['Penalty_Status'].sum()}")   # Print the sum of all the hospitals that have penalty, penalty status = 1 means True and penalty status 0 means False.

output_file = "Cleaned_Hospital_Readmissions_Phase2.csv"
df.to_csv(output_file, index=False)
print(f"\n Cleaned dataset successfully exported to: {output_file}")

# Verification Summary

print("\n-- Phase 2 Summary --")
print(f"Total Rows: {len(df)}")
print(f"Total columns: {df.shape[1]}")
print(f"Suppressed Records (Too Few to Report): {df['Is_Supressed'].sum()}")
print(f"Outlier Rows Flagged: {df['Is_Outlier'].sum()}")
print(f"Penalized Hospitals (Excess Ratio > 1.0): {df['Penalty_Status'].sum()}")


## Categorical Breakdown and Sample Preview

#df['...'].value_counts(dropna=False):
# Counts how many records fall into each group of your binned column (Small, Medium, Large, High-Volume).
# Setting dropna=False ensures it also shows you the count of missing (NaN) values, so you know exactly how many rows had suppressed or missing discharge numbers.
print("\n--- Discharge Volume Distribution ---")
print(df['Discharge_Volume_Category'].value_counts(dropna=False)) 

print("\n--- Engineered Dataset Sample (First 5 Rows) ---")
# Selects a subset of key columns rather than printing all ~16+ columns, keeping your terminal view neat and scannable.
preview_cols = ['Facility ID', 'Measure Name', 'Excess Readmission Ratio', 'Penalty_Status', 'Readmission_Variance', 'Discharge_Volume_Category', 'Is_Outlier']
# Prints the top 5 rows of those specific columns so you can visually verify that your calculations worked before moving to Phase 3.
print(df[preview_cols].head(7))