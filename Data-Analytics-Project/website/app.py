from flask import Flask, render_template
from pathlib import Path
import sqlite3

app = Flask(__name__)

# Portable path for all GitHub teammates (Windows, Mac, Linux)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "database" / "dab111project.db"

def get_db_connection():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    return render_template("index.html", show_records=False)

@app.route("/records")
def records():
    conn = get_db_connection()
    try:
        dataset = conn.execute("SELECT * FROM StudentDepression_Detection").fetchall()
    finally:
        conn.close()

    # Count students by Gender (or change "Gender" to "Depression" / "Health_Condition")
    chart_data = {}
    for row in dataset:
        category = str(row["Gender"])
        chart_data[category] = chart_data.get(category, 0) + 1

    return render_template(
        "index.html",
        show_records=True,
        cleaned_dataset=dataset,
        chart_labels=list(chart_data.keys()),
        chart_values=list(chart_data.values())
    )

if __name__ == "__main__":
    app.run(debug=True)