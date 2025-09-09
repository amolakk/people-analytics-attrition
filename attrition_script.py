"""
Outputs created:
- attrition.db             (SQLite database with table 'employees')
- dept_attrition.png       (bar chart)
- tenure_attrition.png     (bar chart)
- findings.md              (short, readable summary)
"""

import os, sqlite3
import pandas as pd
import matplotlib.pyplot as plt

CSV_FILENAME = "attrition.csv"
DB_PATH = "attrition.db"
TABLE_NAME = "employees"

def ensure_csv_exists(path: str):
    """Fail fast with a friendly message if the CSV is missing."""
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"CSV not found at '{path}'."
        )

def load_csv_to_sqlite(csv_path: str, db_path: str, table_name: str) -> int:
    df = pd.read_csv(csv_path)
    con = sqlite3.connect(db_path)
    try:
        # if_exists="replace" makes runs reproducible
        df.to_sql(table_name, con, if_exists="replace", index=False)
    finally:
        con.close()
    print(f"Loaded {len(df)} rows into '{table_name}' in {db_path}.")
    return len(df)

def sql_to_df(query: str, db_path: str = DB_PATH) -> pd.DataFrame:
    con = sqlite3.connect(db_path)
    try:
        return pd.read_sql_query(query, con)
    finally:
        con.close()

def compute_kpis():
    """
    Core metrics as SQL:
    - overall attrition rate
    - by department
    - by tenure bands
    """
    overall = sql_to_df("""
        SELECT ROUND(AVG(CASE WHEN Attrition='Yes' THEN 1.0 ELSE 0 END), 4) AS attrition_rate
        FROM employees;
    """)
    # AVG over a 1/0 CASE yields a rate

    by_dept = sql_to_df("""
        SELECT Department,
               COUNT(*) AS headcount,
               SUM(CASE WHEN Attrition='Yes' THEN 1 ELSE 0 END) AS attritions,
               1.0 * SUM(CASE WHEN Attrition='Yes' THEN 1 ELSE 0 END)/COUNT(*) AS attrition_rate
        FROM employees
        GROUP BY Department;
    """)

    by_tenure = sql_to_df("""
        WITH bands AS (
          SELECT
            CASE 
              WHEN YearsAtCompany < 1 THEN '0-1'
              WHEN YearsAtCompany BETWEEN 1 AND 2 THEN '1-2'
              WHEN YearsAtCompany BETWEEN 3 AND 5 THEN '3-5'
              WHEN YearsAtCompany BETWEEN 6 AND 10 THEN '6-10'
              ELSE '10+'
            END AS tenure_band,
            Attrition
          FROM employees
        )
        SELECT tenure_band,
               COUNT(*) AS headcount,
               1.0 * SUM(CASE WHEN Attrition='Yes' THEN 1 ELSE 0 END)/COUNT(*) AS attrition_rate
        FROM bands
        GROUP BY tenure_band;
    """)
    # Tenure bands reduce noise and align to interventions (onboarding vs. career pathing).

    return overall, by_dept, by_tenure

def make_plots(by_dept: pd.DataFrame, by_tenure: pd.DataFrame):
    # Dept chart
    by_dept_plot = by_dept.sort_values("attrition_rate", ascending=False)
    plt.figure()
    plt.bar(by_dept_plot["Department"], by_dept_plot["attrition_rate"])
    plt.title("Attrition Rate by Department")
    plt.xlabel("Department"); plt.ylabel("Attrition Rate")
    plt.xticks(rotation=20); plt.tight_layout()
    plt.savefig("dept_attrition.png", dpi=200, bbox_inches="tight")
    plt.close()

    # Tenure chart
    order = {"0-1":1,"1-2":2,"3-5":3,"6-10":4,"10+":5}
    by_tenure_plot = by_tenure.assign(order=by_tenure["tenure_band"].map(order)) \
                               .sort_values("order")
    plt.figure()
    plt.bar(by_tenure_plot["tenure_band"], by_tenure_plot["attrition_rate"])
    plt.title("Attrition Rate by Tenure Band")
    plt.xlabel("Tenure Band (Years)"); plt.ylabel("Attrition Rate")
    plt.tight_layout()
    plt.savefig("tenure_attrition.png", dpi=200, bbox_inches="tight")
    plt.close()

    print("Saved plots → dept_attrition.png, tenure_attrition.png")

def write_findings_md(overall: pd.DataFrame, by_dept: pd.DataFrame, by_tenure: pd.DataFrame):
    # Overall rate (guard against empty)
    overall_rate = float(overall.iloc[0, 0]) if not overall.empty else None
    overall_rate_str = f"{overall_rate:.2%}" if overall_rate is not None else "N/A"

    # Top-3 departments by attrition rate
    top3 = by_dept.sort_values("attrition_rate", ascending=False).head(3)
    hot_depts = (
        ", ".join([f"{row.Department} ({row.attrition_rate:.2%})" for row in top3.itertuples()])
        if not top3.empty else "N/A"
    )

    # Tenure band with HIGHEST attrition (not just the first by chronology)
    order = {"0-1":1, "1-2":2, "3-5":3, "6-10":4, "10+":5}
    by_tenure_sorted = by_tenure.assign(order=by_tenure["tenure_band"].map(order))
    if not by_tenure_sorted.empty:
        max_idx = by_tenure_sorted["attrition_rate"].idxmax()
        max_band = by_tenure_sorted.loc[max_idx]
        tenure_line = f"highest attrition in {max_band.tenure_band} years band ({max_band.attrition_rate:.2%})"
    else:
        tenure_line = "N/A"

    md = f"""# Key Findings — Attrition Analysis

- **Overall attrition:** {overall_rate_str}
- **Department hot spots:** {hot_depts}
- **Tenure risk:** {tenure_line}
"""
    with open("findings.md", "w") as f:
        f.write(md)
    print("Wrote findings.md")


def main():
    ensure_csv_exists(CSV_FILENAME)                              # 1) prove data exists
    load_csv_to_sqlite(CSV_FILENAME, DB_PATH, TABLE_NAME)        # 2) create auditable table
    overall, by_dept, by_tenure = compute_kpis()                 # 3) compute the metrics in SQL
    print("\n=== OVERALL ATTRITION RATE ===\n", overall)
    print("\n=== BY DEPARTMENT ===\n", by_dept.sort_values("attrition_rate", ascending=False))
    print("\n=== BY TENURE BAND ===\n", by_tenure)
    make_plots(by_dept, by_tenure)                               # 4) charts for storytelling
    write_findings_md(overall, by_dept, by_tenure)               # 5) clear summary
    print("\nDone. Open dept_attrition.png, tenure_attrition.png, and findings.md")

if __name__ == "__main__":
    main()
