from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "jobportal123"

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS jobs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT
    )''')

    conn.commit()
    conn.close()

init_db()

# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template("index.html")

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])
        role = request.form['role']

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)",
                  (username,password,role))
        conn.commit()
        conn.close()

        return redirect(url_for('login'))

    return render_template("register.html")

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=?",(username,))
        user = c.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):
            session['user'] = user[1]
            session['role'] = user[3]
            return redirect(url_for('dashboard'))

    return render_template("login.html")

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template("dashboard.html")

# ---------------- POST JOB ----------------
@app.route('/post_job', methods=['GET','POST'])
def post_job():
    if 'user' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT INTO jobs(title,description) VALUES(?,?)",
                  (title,description))
        conn.commit()
        conn.close()

        return redirect(url_for('view_jobs'))

    return render_template("post_job.html")

# ---------------- VIEW JOBS + SEARCH ----------------
@app.route('/view_jobs')
def view_jobs():
    search = request.args.get('search')

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    if search:
        c.execute("SELECT * FROM jobs WHERE title LIKE ?", ('%'+search+'%',))
    else:
        c.execute("SELECT * FROM jobs")

    jobs = c.fetchall()
    conn.close()

    return render_template("view_jobs.html", jobs=jobs)

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run()