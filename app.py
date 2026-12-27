import sqlite3
from flask import Flask, render_template, request, redirect
def init_db():
    conn = sqlite3.connect("lostfound.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            location TEXT,
            date TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()
app = Flask(__name__)
init_db()
@app.route('/')
def home():
    q = request.args.get('q', '')
    conn = sqlite3.connect("lostfound.db")
    conn.row_factory = sqlite3.Row
    items = conn.execute(
        "SELECT * FROM items WHERE name LIKE ? OR location LIKE ? ORDER BY id DESC",
        (f"%{q}%", f"%{q}%"),
    ).fetchall()
    conn.close()
    return render_template('index.html', items=items)
@app.route('/add', methods=['POST'])
def add():
    conn = sqlite3.connect("lostfound.db")
    conn.execute(
        "INSERT INTO items (name, description, location, date, status) VALUES (?, ?, ?, ?, ?)",
        (
            request.form['name'],
            request.form['description'],
            request.form['location'],
            request.form['date'],
            request.form['status'],
        ),
    )
    conn.commit()
    conn.close()
    return redirect('/')
@app.route('/delete/<int:item_id>', methods=['POST'])
def delete(item_id):
    conn = sqlite3.connect("lostfound.db")
    conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return redirect('/')
@app.route('/edit/<int:item_id>', methods=['GET', 'POST'])
def edit(item_id):
    conn = sqlite3.connect("lostfound.db")
    conn.row_factory = sqlite3.Row
    if request.method == 'POST':
        conn.execute(
            "UPDATE items SET name = ?, description = ?, location = ?, date = ?, status = ? WHERE id = ?",
            (
                request.form['name'],
                request.form['description'],
                request.form['location'],
                request.form['date'],
                request.form['status'],
                item_id,
            ),
        )
        conn.commit()
        conn.close()
        return redirect('/')
    item = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    return render_template('edit.html', item=item)
app.run()