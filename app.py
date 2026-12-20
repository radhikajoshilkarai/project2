import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, abort

app = Flask(__name__)

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db.sqlite")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    # Delete the database if it exists, then regenerate it
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = get_db()
    conn.execute(
        """
        CREATE TABLE patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT,
            diagnosis TEXT,
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def read_form():
    """Read and validate patient form data. Returns a tuple or None if invalid."""
    name = request.form.get("name", "").strip()
    age = request.form.get("age", "").strip()
    gender = request.form.get("gender", "").strip()
    phone = request.form.get("phone", "").strip()
    address = request.form.get("address", "").strip()
    diagnosis = request.form.get("diagnosis", "").strip()

    if name and age.isdigit() and gender and phone:
        return (name, int(age), gender, phone, address, diagnosis)
    return None


# ---------- READ + CREATE ----------
@app.route("/", methods=["GET", "POST"])
def index():
    conn = get_db()

    if request.method == "POST":
        data = read_form()
        if data:
            conn.execute(
                """
                INSERT INTO patients (name, age, gender, phone, address, diagnosis)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                data,
            )
            conn.commit()
        conn.close()
        return redirect(url_for("index"))

    patients = conn.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", patients=patients, patient=None)


# ---------- UPDATE ----------
@app.route("/edit/<int:patient_id>", methods=["GET", "POST"])
def edit(patient_id):
    conn = get_db()
    patient = conn.execute(
        "SELECT * FROM patients WHERE id = ?", (patient_id,)
    ).fetchone()

    if patient is None:
        conn.close()
        abort(404)

    if request.method == "POST":
        data = read_form()
        if data:
            conn.execute(
                """
                UPDATE patients
                SET name = ?, age = ?, gender = ?, phone = ?, address = ?, diagnosis = ?
                WHERE id = ?
                """,
                data + (patient_id,),
            )
            conn.commit()
        conn.close()
        return redirect(url_for("index"))

    patients = conn.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", patients=patients, patient=patient)


# ---------- DELETE ----------
@app.route("/delete/<int:patient_id>", methods=["POST"])
def delete(patient_id):
    conn = get_db()
    conn.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    # use_reloader=False prevents init_db from running twice (which would wipe the DB again)
    app.run(debug=True, use_reloader=False)