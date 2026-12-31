
from flask import Flask, render_template, request, redirect, session
import sqlite3
import os
import pickle

app = Flask(__name__)
app.secret_key = "bugtrack_ai_secret"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "bugtrack.db")
MODEL_PATH = os.path.join(BASE_DIR, "models", "bug_model.pkl")


# Database connection
def get_db():
    return sqlite3.connect(DB_PATH)


# Create database
def create_database():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS bugs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT,
            status TEXT DEFAULT 'Open',
            reported_by TEXT
        )
    """)

    # Add new columns without deleting old records
    columns = [
        row[1] for row in conn.execute(
            "PRAGMA table_info(bugs)"
        ).fetchall()
    ]

    if "confidence" not in columns:
        conn.execute(
            "ALTER TABLE bugs ADD COLUMN confidence REAL"
        )

    if "priority" not in columns:
        conn.execute(
            "ALTER TABLE bugs ADD COLUMN priority TEXT"
        )
    # Automatically assign priorities to old bug reports
    conn.execute("""
        UPDATE bugs
        SET priority = CASE
            WHEN category = 'Crash Bug' THEN 'High'
            WHEN category = 'UI Bug' THEN 'Low'
            WHEN category IN ('Functional Bug', 'Performance Bug') THEN 'Medium'
            ELSE 'Medium'
        END
        WHERE priority IS NULL OR priority = ''
    """)


    conn.commit()
    conn.close()


# Load AI model
model = None

if os.path.exists(MODEL_PATH):
    with open(MODEL_PATH, "rb") as file:
        model = pickle.load(file)


# Bug Priority Detection
def detect_priority(category):

    if category == "Crash Bug":
        return "High"

    elif category == "Functional Bug":
        return "Medium"

    elif category == "Performance Bug":
        return "Medium"

    elif category == "UI Bug":
        return "Low"

    else:
        return "Medium"


# Home
@app.route("/")
def home():
    return render_template("login.html")


# Register
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()

        try:
            conn.execute(
                "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                (username, email, password)
            )
            conn.commit()

        except sqlite3.IntegrityError:
            conn.close()
            return "Email already registered!"

        conn.close()

        return redirect("/")

    return render_template("register.html")


# Login
@app.route("/login", methods=["POST"])
def login():

    email = request.form["email"]
    password = request.form["password"]

    conn = get_db()

    user = conn.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email, password)
    ).fetchone()

    conn.close()

    if user:
        session["username"] = user[1]
        return redirect("/dashboard")

    return "Invalid email or password"


# Dashboard
@app.route("/dashboard")
def dashboard():

    if "username" not in session:
        return redirect("/")

    conn = get_db()

    total = conn.execute(
        "SELECT COUNT(*) FROM bugs"
    ).fetchone()[0]

    open_bugs = conn.execute(
        "SELECT COUNT(*) FROM bugs WHERE status='Open'"
    ).fetchone()[0]

    closed_bugs = conn.execute(
        "SELECT COUNT(*) FROM bugs WHERE status='Closed'"
    ).fetchone()[0]

    recent_bugs = conn.execute(
        "SELECT * FROM bugs ORDER BY id DESC LIMIT 5"
    ).fetchall()

    category_data = conn.execute(
        """SELECT category, COUNT(*)
           FROM bugs
           GROUP BY category"""
    ).fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        username=session["username"],
        total=total,
        open_bugs=open_bugs,
        closed_bugs=closed_bugs,
        recent_bugs=recent_bugs,
        category_data=category_data
    )


# Report Bug with AI Confidence and Priority
@app.route("/report", methods=["GET", "POST"])
def report():

    if "username" not in session:
        return redirect("/")

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]

        category = "Unclassified"
        confidence = None

        if model:
            category = model.predict([description])[0]

            if hasattr(model, "predict_proba"):
                probabilities = model.predict_proba([description])[0]

                confidence = round(
                    float(max(probabilities)) * 100, 2
                )

        # Detect bug priority
        priority = detect_priority(category)

        conn = get_db()

        conn.execute(
            """INSERT INTO bugs
            (title, description, category, reported_by,
             confidence, priority)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (
                title,
                description,
                category,
                session["username"],
                confidence,
                priority
            )
        )

        conn.commit()
        conn.close()

        return redirect("/bugs")

    return render_template("report.html")


# Bug History
@app.route("/bugs")
def bugs():

    if "username" not in session:
        return redirect("/")

    conn = get_db()

    records = conn.execute(
        "SELECT * FROM bugs ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template("bugs.html", records=records)


# Update Bug Status
@app.route("/update/<int:bug_id>")
def update(bug_id):

    if "username" not in session:
        return redirect("/")

    conn = get_db()

    conn.execute(
        "UPDATE bugs SET status='Closed' WHERE id=?",
        (bug_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/bugs")


# Logout
@app.route("/logout")
def logout():

    session.clear()
    return redirect("/")


# Run application
if __name__ == "__main__":

    create_database()

    print("BUGTRACK AI STARTED SUCCESSFULLY!")
    print("AI CONFIDENCE SCORE FEATURE READY!")
    print("BUG PRIORITY DETECTION FEATURE READY!")

    app.run(debug=True)
