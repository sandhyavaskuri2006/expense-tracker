from flask import Flask, render_template, request, redirect
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
DB_PATH = 'data/expenses.db'

def init_db():
    if not os.path.exists('data'):
        os.makedirs('data')

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    amount REAL,
                    type TEXT,
                    category TEXT,
                    date_time TEXT
                )''')

    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("SELECT * FROM transactions ORDER BY id DESC")
    data = c.fetchall()

    # Calculate totals
    income = sum(x[2] for x in data if x[3] == 'Income')
    expense = sum(x[2] for x in data if x[3] == 'Expense')
    balance = income - expense

    conn.close()

    return render_template('index.html',
                           transactions=data,
                           income=income,
                           expense=expense,
                           balance=balance)

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        title = request.form['title']
        amount = float(request.form['amount'])
        type_ = request.form['type']
        category = request.form['category']

        date_time = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        c.execute("""INSERT INTO transactions 
                     (title, amount, type, category, date_time) 
                     VALUES (?, ?, ?, ?, ?)""",
                  (title, amount, type_, category, date_time))

        conn.commit()
        conn.close()

        return redirect('/')

    return render_template('add.html')

@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("DELETE FROM transactions WHERE id=?", (id,))
    conn.commit()

    conn.close()
    return redirect('/')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)