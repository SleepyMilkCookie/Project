from flask import Flask, render_template
from pathlib import Path
import sqlite3

app = Flask(__name__)
DB_PATH = "C:\\Users\\paula\\OneDrive\\Documents\\DAB111 - Python Programing\\python-fileio-lab\\WelcomeScreen\\Data-Analytics-Project\\database\\dab111project.db"

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    return cursor

@app.route("/")
def index():
    return render_template("index.html", show_records=False)

@app.route("/records")
def records():
    conn = get_db_connection()
    try:
        cleaned_dataset = conn.execute("SELECT * FROM StudentDepression_Detection").fetchall()
    finally:
        conn.close()
    chart_data = {}
    for cleaned_dataset in cleaned_dataset:
        category = cleaned_dataset[""]
        chart_data[category] = chart_data.get(category, 0) + cleaned_dataset["Gender"]

    return render_template("index.html", show_records=True,
                           products=cleaned_dataset,
                           chart_labels=list(chart_data.keys()),
                           chart_values=list(chart_data.values()))

if __name__ == "__main__":
    app.run(debug=True)