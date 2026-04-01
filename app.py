from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime, time

app = Flask(__name__)
app.secret_key = "secret"

# -------- DATABASE --------
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute('''
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        password TEXT
    )
    ''')

    cur.execute('''
    CREATE TABLE IF NOT EXISTS meals(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        date TEXT,
        breakfast TEXT,
        lunch TEXT,
        dinner TEXT
    )
    ''')

    conn.commit()
    conn.close()

init_db()

# -------- LOGIN --------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
        user = cur.fetchone()
        conn.close()

        if user:
            session["user_id"] = user[0]
            return redirect("/dashboard")
        else:
            return "Invalid Login"

    return render_template("login.html")

# -------- SIGNUP --------
@app.route("/signup", methods=["POST"])
def signup():
    name = request.form["name"]
    email = request.form["email"]
    password = request.form["password"]

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)", (name, email, password))
    conn.commit()
    conn.close()

    return redirect("/")

# -------- DASHBOARD --------
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user_id" not in session:
        return redirect("/")

    now = datetime.now().time()

    # Deadlines
    breakfast_deadline = time(4, 0)
    lunch_deadline = time(8, 0)
    dinner_deadline = time(16, 0)

    lock_breakfast = now > breakfast_deadline
    lock_lunch = now > lunch_deadline
    lock_dinner = now > dinner_deadline

    if request.method == "POST":
        breakfast = request.form.get("breakfast", "Yes")
        lunch = request.form.get("lunch", "Yes")
        dinner = request.form.get("dinner", "Yes")

        today = datetime.now().strftime("%Y-%m-%d")

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute("DELETE FROM meals WHERE user_id=? AND date=?", (session["user_id"], today))
        cur.execute(
            "INSERT INTO meals(user_id,date,breakfast,lunch,dinner) VALUES(?,?,?,?,?)",
            (session["user_id"], today, breakfast, lunch, dinner)
        )

        conn.commit()
        conn.close()

    return render_template("dashboard.html",
                           lock_b=lock_breakfast,
                           lock_l=lock_lunch,
                           lock_d=lock_dinner)

# -------- ADMIN --------
@app.route("/admin")
def admin():
    today = datetime.now().strftime("%Y-%m-%d")

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM meals WHERE date=? AND breakfast='Yes'", (today,))
    b = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM meals WHERE date=? AND lunch='Yes'", (today,))
    l = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM meals WHERE date=? AND dinner='Yes'", (today,))
    d = cur.fetchone()[0]

    conn.close()

    return render_template("admin.html", b=b, l=l, d=d)

# -------- LOGOUT --------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# -------- RUN --------
if __name__ == "__main__":
    app.run(debug=True)
