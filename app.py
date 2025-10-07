from flask import Flask, render_template, request, redirect, url_for, g
import sqlite3
import os

app = Flask(__name__)
app.config['DATABASE'] = os.path.join(app.root_path, 'expenses.db')
app.config['SECRET_KEY'] = 'dev'  # only for local dev

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(app.config['DATABASE'])
        db.row_factory = sqlite3.Row
    return db

def init_db():
    db = sqlite3.connect(app.config['DATABASE'])
    cur = db.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        category TEXT NOT NULL,
        description TEXT,
        amount REAL NOT NULL
    )""")
    db.commit()
    db.close()

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.route('/')
def index():
    db = get_db()
    expenses = db.execute('SELECT id, date, category, description, amount FROM expenses ORDER BY date DESC LIMIT 100').fetchall()
    total_row = db.execute('SELECT SUM(amount) as total FROM expenses').fetchone()
    total = total_row['total'] if total_row and total_row['total'] is not None else 0.0
    cat_totals = db.execute('SELECT category, SUM(amount) as total FROM expenses GROUP BY category').fetchall()
    return render_template('index.html', expenses=expenses, total=total, cat_totals=cat_totals)

@app.route('/submit', methods=['POST'])
def submit():
    date = request.form.get('date')
    category = request.form.get('category')
    description = request.form.get('description')
    amount = request.form.get('amount')
    # basic backend validation
    if not date or not category or not amount:
        return redirect(url_for('index'))
    try:
        amount_val = float(amount)
    except ValueError:
        return redirect(url_for('index'))
    db = get_db()
    db.execute('INSERT INTO expenses (date, category, description, amount) VALUES (?, ?, ?, ?)',
               (date, category, description, amount_val))
    db.commit()
    return redirect(url_for('success'))

@app.route('/success')
def success():
    db = get_db()
    recent = db.execute('SELECT id, date, category, description, amount FROM expenses ORDER BY date DESC LIMIT 10').fetchall()
    total_row = db.execute('SELECT SUM(amount) as total FROM expenses').fetchone()
    total = total_row['total'] if total_row and total_row['total'] is not None else 0.0
    return render_template('success.html', recent=recent, total=total)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
