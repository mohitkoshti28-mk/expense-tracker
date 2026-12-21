import os
import csv
import io
import sqlite3
import psycopg2
from datetime import date
from flask import Flask, render_template, request, redirect, session, Response
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__,
            template_folder=os.path.join(BASE_DIR, 'templates'),
            static_folder=os.path.join(BASE_DIR, 'static'))

app.secret_key = os.environ.get('SECRET_KEY', 'expense_tracker_secret_key_2026')
DATABASE_URL = os.environ.get('DATABASE_URL')

def get_db():
    if DATABASE_URL:
        return psycopg2.connect(DATABASE_URL)
    return sqlite3.connect(os.path.join(BASE_DIR, 'expenses.db'))

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    if DATABASE_URL:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                t_date TEXT NOT NULL,
                t_type TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                note TEXT
            )
        ''')
    else:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                t_date TEXT NOT NULL,
                t_type TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                note TEXT
            )
        ''')
    conn.commit()
    conn.close()

init_db()

# नया अकाउंट बनाना (Signup)
@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()
        hashed_pw = generate_password_hash(password)
        conn = get_db()
        cursor = conn.cursor()
        p = '%s' if DATABASE_URL else '?'
        try:
            cursor.execute(f"INSERT INTO users (username, password) VALUES ({p}, {p})", (username, hashed_pw))
            conn.commit()
            conn.close()
            return redirect('/login')
        except Exception:
            conn.rollback()
            conn.close()
            error = "यह यूज़रनेम पहले से मौजूद है, कृपया दूसरा चुनें!"
    return render_template('register.html', error=error)

# लॉगिन पेज (Login)
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()
        conn = get_db()
        cursor = conn.cursor()
        p = '%s' if DATABASE_URL else '?'
        cursor.execute(f"SELECT id, password FROM users WHERE username = {p}", (username,))
        user = cursor.fetchone()
        conn.close()
        if user and check_password_hash(user[1], password):
            session['user_id'] = user[0]
            session['username'] = username
            return redirect('/')
        else:
            error = "गलत यूज़रनेम या पासवर्ड!"
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# मुख्य डैशबोर्ड (केवल वर्तमान यूज़र का डेटा दिखेगा)
@app.route('/')
def home():
    if 'user_id' not in session:
        return redirect('/login')

    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    p = '%s' if DATABASE_URL else '?'
    cursor.execute(f"SELECT * FROM transactions WHERE user_id = {p} ORDER BY t_date DESC, id DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()

    # कॉलम इंडेक्स: 0=id, 1=user_id, 2=t_date, 3=t_type, 4=category, 5=amount, 6=note
    total_income = sum(r[5] for r in rows if r[3] == 'Income')
    total_expense = sum(r[5] for r in rows if r[3] == 'Expense')
    balance = total_income - total_expense

    category_totals = {}
    for r in rows:
        if r[3] == 'Expense':
            category_totals[r[4]] = category_totals.get(r[4], 0) + r[5]

    return render_template('index.html',
                           transactions=rows,
                           total_income=total_income,
                           total_expense=total_expense,
                           balance=balance,
                           cat_labels=list(category_totals.keys()),
                           cat_values=list(category_totals.values()),
                           today=date.today().isoformat())

@app.route('/add', methods=['POST'])
def add_transaction():
    if 'user_id' not in session:
        return redirect('/login')

    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    p = '%s' if DATABASE_URL else '?'
    cursor.execute(f"INSERT INTO transactions (user_id, t_date, t_type, category, amount, note) VALUES ({p}, {p}, {p}, {p}, {p}, {p})",
                   (user_id, request.form['t_date'], request.form['t_type'], request.form['category'], float(request.form['amount']), request.form['note']))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/delete/<int:tid>')
def delete_transaction(tid):
    if 'user_id' not in session:
        return redirect('/login')

    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    p = '%s' if DATABASE_URL else '?'
    cursor.execute(f"DELETE FROM transactions WHERE id = {p} AND user_id = {p}", (tid, user_id))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/export')
def export_csv():
    if 'user_id' not in session:
        return redirect('/login')

    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    p = '%s' if DATABASE_URL else '?'
    cursor.execute(f"SELECT t_date, t_type, category, amount, note FROM transactions WHERE user_id = {p} ORDER BY t_date DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Type', 'Category', 'Amount (INR)', 'Note'])
    writer.writerows(rows)

    return Response(output.getvalue(),
                    mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment;filename={session['username']}_expenses.csv"})

if __name__ == '__main__':
    app.run(debug=True)
