from flask import Flask, render_template, request, redirect, session
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from config import DB_CONFIG, SECRET_KEY

app = Flask(__name__)
app.secret_key = SECRET_KEY


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


# ---------- HOME ----------
@app.route("/")
def index():
    return render_template("index.html")


# ---------- REGISTER ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
                    (name, email, password))
        conn.commit()

        cur.close()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cur.fetchone()

        cur.close()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user"] = user["name"]
            return redirect("/dashboard")
        else:
            return "❌ Invalid email or password"

    return render_template("login.html")


# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")
    return render_template("dashboard.html", username=session["user"])


# ---------- SEARCH PAGE ----------
@app.route("/search")
def search():
    if "user" not in session:
        return redirect("/login")
    return render_template("search.html")


# ---------- FIND INTERNSHIPS ----------
@app.route("/find", methods=["POST"])
def find_internships():
    skills = request.form["skills"].lower().split(",")
    skills = [s.strip() for s in skills]

    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM internships")
    internships = cur.fetchall()

    results = []

    for item in internships:
        required = item["skills"].split(",")
        matched = set(skills).intersection(required)
        missing = set(required) - set(skills)

        if matched:
            results.append({
                "role": item["role"],
                "matched": ", ".join(matched),
                "missing": ", ".join(missing) if missing else "None"
            })

    cur.close()
    conn.close()

    return render_template("results.html", results=results)


# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


app.run(debug=True)
