import sqlite3
from flask import Flask, render_template, request, redirect, session, url_for
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# 🧱 Create database and table if not exists
conn = sqlite3.connect('database.db')
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT
            )''')
c.execute('''CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                action TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )''')
conn.commit()
conn.close()


# 🧍 Register Route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        # Check if username already exists
        c.execute("SELECT * FROM users WHERE username=?", (username,))
        existing = c.fetchone()

        if existing:
            conn.close()
            return "⚠️ Username already exists. Try another."

        # Insert new user
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()
        return redirect(url_for('login'))
    return render_template('register.html')


# 🔐 Login Route
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            return "❌ Invalid username or password!"
    return render_template('login.html')


# 🏠 Dashboard Route
@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT action, timestamp FROM history WHERE username=? ORDER BY timestamp DESC", (username,))
    entries = c.fetchall()
    conn.close()

    return render_template('dashboard.html', username=username, entries=entries)


# ➕ Add New Entry Route
@app.route('/add_entry', methods=['POST'])
def add_entry():
    if 'username' not in session:
        return redirect(url_for('login'))

    action = request.form['action']
    username = session['username']

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO history (username, action, timestamp) VALUES (?, ?, ?)",
              (username, action, datetime.now()))
    conn.commit()
    conn.close()

    return redirect(url_for('dashboard'))


# 👁️ See All History (Admin View)
@app.route('/see_history')
def see_history():
    if 'username' not in session:
        return redirect(url_for('login'))

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT username, action, timestamp FROM history ORDER BY timestamp DESC")
    all_history = c.fetchall()
    conn.close()

    return render_template('see_history.html', all_history=all_history)


# 🚪 Logout
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)
