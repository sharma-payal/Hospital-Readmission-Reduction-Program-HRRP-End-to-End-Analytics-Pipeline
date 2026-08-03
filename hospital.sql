CREATE DATABASE IF NOT EXISTS hospital_db;
USE hospital_db;
SHOW TABLES;

-- a. Verify the total row count matches 18,330

SELECT COUNT(*) AS total_records FROM hospital_readmissions;

--  b. Inspect the table schema and standard column names

DESCRIBE hospital_readmissions;

-- c. Preview the first 10 rows

SELECT * FROM hospital_readmissions LIMIT 10;


-- 1. Total Excess Readmissions & Financial Penalty Risk
--    Identify high-risk measures across all hospitals:

SELECT 
    Measure_Name,
    COUNT(*) AS total_hospitals_evaluated,
    SUM(CASE WHEN Excess_Readmission_Ratio > 1.0 THEN 1 ELSE 0 END) AS high_risk_hospitals,
    ROUND(AVG(Excess_Readmission_Ratio), 4) AS avg_readmission_ratio
FROM hospital_readmissions
GROUP BY Measure_Name
ORDER BY avg_readmission_ratio DESC;

-- 2. Top 10 Hospitals with Highest Excess Readmission Ratios
--    Find the specific facility outliers that need operational intervention:

SELECT 
    Facility_Name,
    State,
    Measure_Name,
    Number_of_Discharges,
    Excess_Readmission_Ratio
FROM hospital_readmissions
WHERE Excess_Readmission_Ratio IS NOT NULL
ORDER BY Excess_Readmission_Ratio DESC
LIMIT 10;

-- 3. State-Level Performance & Risk Profile
--    Aggregate performance geographically to pinpoint states requiring regional program oversight:

SELECT 
    State,
    COUNT(DISTINCT Facility_ID) AS total_facilities,
    ROUND(AVG(Excess_Readmission_Ratio), 4) AS avg_state_readmission_ratio,
    SUM(Number_of_Readmissions) AS estimated_total_readmissions
FROM hospital_readmissions
GROUP BY State
HAVING total_facilities >= 5
ORDER BY avg_state_readmission_ratio DESC;


USE hospital_db;

-- ====================================================================
-- KPI 1: Overall Hospital Penalty & High-Risk Rate
-- Business Goal: Measure national impact and proportion of at-risk facilities.
-- ====================================================================
CREATE OR REPLACE VIEW kpi_overall_penalty_summary AS
SELECT 
    COUNT(DISTINCT Facility_ID) AS total_unique_hospitals,
    COUNT(*) AS total_evaluations,
    SUM(CASE WHEN Excess_Readmission_Ratio > 1.0 THEN 1 ELSE 0 END) AS total_high_risk_cases,
    ROUND(
        (SUM(CASE WHEN Excess_Readmission_Ratio > 1.0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*)), 2
    ) AS high_risk_percentage,
    ROUND(AVG(Excess_Readmission_Ratio), 4) AS national_avg_excess_ratio
FROM hospital_readmissions
WHERE Excess_Readmission_Ratio IS NOT NULL;


-- ====================================================================
-- KPI 2: Measure-Specific Performance & Severity Breakdown
-- Business Goal: Pinpoint which medical conditions (e.g., Heart Failure, COPD) drive readmissions.
-- ====================================================================
CREATE OR REPLACE VIEW kpi_measure_performance AS
SELECT 
    Measure_Name,
    COUNT(*) AS total_cases,
    SUM(CASE WHEN Excess_Readmission_Ratio > 1.0 THEN 1 ELSE 0 END) AS penalized_cases,
    ROUND(
        (SUM(CASE WHEN Excess_Readmission_Ratio > 1.0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*)), 2
    ) AS condition_penalty_rate_pct,
    ROUND(AVG(Excess_Readmission_Ratio), 4) AS avg_excess_readmission_ratio,
    SUM(Number_of_Discharges) AS total_discharges,
    SUM(Number_of_Readmissions) AS total_readmissions
FROM hospital_readmissions
WHERE Excess_Readmission_Ratio IS NOT NULL
GROUP BY Measure_Name;


-- ====================================================================
-- KPI 3: Regional / State Risk Ranking
-- Business Goal: Identify geographic hotspots with elevated readmission ratios.
-- ====================================================================
CREATE OR REPLACE VIEW kpi_state_risk_ranking AS
SELECT 
    State,
    COUNT(DISTINCT Facility_ID) AS total_facilities,
    SUM(CASE WHEN Excess_Readmission_Ratio > 1.0 THEN 1 ELSE 0 END) AS penalized_evaluations,
    ROUND(AVG(Excess_Readmission_Ratio), 4) AS state_avg_readmission_ratio,
    SUM(Number_of_Discharges) AS total_state_discharges,
    SUM(Number_of_Readmissions) AS total_state_readmissions
FROM hospital_readmissions
WHERE Excess_Readmission_Ratio IS NOT NULL
GROUP BY State
HAVING total_facilities >= 5;


-- ====================================================================
-- KPI 4: High-Volume Outlier Facilities (Top 20 Critical Interventions)
-- Business Goal: Spot large-capacity hospitals experiencing extreme excess readmissions.
-- ====================================================================
CREATE OR REPLACE VIEW kpi_critical_facility_outliers AS
SELECT 
    Facility_ID,
    Facility_Name,
    State,
    Measure_Name,
    Number_of_Discharges,
    Number_of_Readmissions,
    Excess_Readmission_Ratio
FROM hospital_readmissions
WHERE Excess_Readmission_Ratio > 1.0
  AND Number_of_Discharges > 100
ORDER BY Excess_Readmission_Ratio DESC
LIMIT 20;

-- Query KPI 1: National Metrics
SELECT * FROM kpi_overall_penalty_summary;

-- Query KPI 2: Condition Breakdown
SELECT * FROM kpi_measure_performance ORDER BY condition_penalty_rate_pct DESC;

-- Query KPI 3: Top 10 Highest Risk States
SELECT * FROM kpi_state_risk_ranking ORDER BY state_avg_readmission_ratio DESC LIMIT 10;
