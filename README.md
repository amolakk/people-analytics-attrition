# Employee Attrition Analysis — SQL → Python

**Goal**  
Measure attrition patterns across departments and tenure bands using an auditable SQL workflow with Python visuals.

**Stack**  
SQLite (via pandas.to_sql) · Python (pandas, matplotlib)

**How to run**  
1) Open in IDE, ensure env has `pandas`, `matplotlib`.  
2) Place `attrition.csv` in the folder.  
3) Run `attrition_script.py`.  
4) Outputs: `attrition.db`, `dept_attrition.png`, `tenure_attrition.png`, `findings.md`.

**Key results (example from this run)**  
- Overall attrition: **16.12%**  
- Department hot spots: **Sales (~20.6%)**, **HR (~19.0%)** vs **R&D (~13.8%)**  
- Tenure risk: **highest in 0–1 yrs (~36.4%)**, elevated in **1–2 yrs (~28.9%)**

**Notes on methodology**  
- Rates computed as mean of a 1/0 attrition flag in SQL.  
- Tenure bands reduce noise and align to real interventions (onboarding vs career pathing).  
- Associations ≠ causation; propose early-tenure onboarding/mentorship pilots and monitor lift.  
- Privacy: avoid reporting small-N groups in real HR data.

**Repo contents**  
- `attrition_script.py` — load CSV → SQLite, compute KPIs, make charts, write findings  
- `attrition.db` — SQLite database with `employees` table  
- `*.png` — charts for README/slide  
- `findings.md` — executive summary

![Attrition by Department](./dept_attrition.png)
![Attrition by Tenure Band](./tenure_attrition.png)