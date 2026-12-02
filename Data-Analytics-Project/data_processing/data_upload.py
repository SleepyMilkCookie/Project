from flask import Flask, render_template
from pathlib import Path
import sqlite3
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "data_processing" / "Student_Depression_Dataset.csv"
DB_PATH = PROJECT_ROOT / "database" / "dab111project.db"

# Ensure the database folder exists before connecting
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(CSV_PATH)
conn = sqlite3.connect(str(DB_PATH))
df.to_sql("StudentDepression_Detection", conn, if_exists="replace", index=False)
conn.close()