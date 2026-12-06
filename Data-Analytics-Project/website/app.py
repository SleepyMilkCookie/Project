from pathlib import Path
import sqlite3
import matplotlib

from flask import Flask, render_template

# Prevents Matplotlib to open a GUI window in flask servers.
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

app = Flask(__name__)

# Portable path for all GitHub teammates (Windows, Mac, Linux)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "database" / "dab111project.db"
PLOT_PATH = Path(app.static_folder) / "depression_by_gender.png"

def get_db_connection():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def depression_plot(db_path: Path, output_path: Path) -> bool:
    if not db_path.exists():
        return False

    conn = get_db_connection()
    try:
        df = pd.read_sql_query("SELECT Gender, Depression FROM StudentDepression_Detection", conn,)
    finally:
        conn.close()

    if df.empty:
        return False

    df["Gender"] = df["Gender"].fillna("Unknown").astype(str)
    counts_df = (df.groupby(["Depression", "Gender"], dropna = False).size().reset_index(name="Student_Count"))

    output_path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(12, 6))
    sns.barplot(
        data = counts_df,
        x= 'Depression',
        y= "Student_Count",
        hue="Gender",
        palette="Pastel1",)

    plt.title("Students' Depression Status by Gender", fontsize = 15, fontweight = "bold")
    plt.xlabel("Has Depression", fontsize = 13)
    plt.ylabel("Number of Students", fontsize = 13)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    return True

@app.route("/")
def index():
    return render_template("index.html", show_records=False, show_plot=False, plot_exists = PLOT_PATH.exists(), error_message = None)

@app.route("/show_plot")
def show_plot():
    plot_created = depression_plot(DB_PATH, PLOT_PATH)
    return render_template("index.html", show_records=False, show_plot=True, plot_exists = plot_created and PLOT_PATH.exists(), error_message = None if plot_created else f"Cannot generate plot from {DB_PATH}")

@app.route("/records")
def records():
    plot_exists = PLOT_PATH.exists()

    if not DB_PATH.exists():
        return render_template("index.html", show_records=False, show_plot = False, plot_exists = plot_exists, error_message =f"Database cannot be found at {DB_PATH}"),500

    conn = get_db_connection()
    try:
        dataset = conn.execute("SELECT * FROM StudentDepression_Detection").fetchall()
    finally:
        conn.close()

    # Count students by Gender (or change "Gender" to "Depression" / "Health_Condition")
    chart_data = {}
    for row in dataset:
        og_gender = row["Gender"]
        category = "Unknown" if og_gender is None else str(og_gender)
        chart_data[category] = chart_data.get(category, 0) + 1

    return render_template(
        "index.html",
        show_records=True,
        show_plot=False,
        cleaned_dataset=dataset,
        chart_labels=list(chart_data.keys()),
        chart_values=list(chart_data.values())
    )

if __name__ == "__main__":
    app.run(debug=True)