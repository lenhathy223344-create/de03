import os
import sqlite3
from flask import Flask, request, redirect
import pymysql

app = Flask(__name__)

def get_db_mode():
    return "MySQL (Docker)" if os.environ.get("DB_HOST") else "SQLite (Cloud/Local)"

def run_query(sql, params=(), fetch=False):
    db_host = os.environ.get("DB_HOST")
    if db_host:
        conn = pymysql.connect(
            host=db_host,
            user=os.environ.get("DB_USER", "root"),
            password=os.environ.get("DB_PASSWORD", "123"),
            database=os.environ.get("DB_NAME", "de03db"),
        )
        with conn.cursor() as cur:
            cur.execute("CREATE TABLE IF NOT EXISTS user (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL)")
            cur.execute("SELECT COUNT(*) FROM user")
            if cur.fetchone()[0] == 0:
                cur.execute("INSERT INTO user (name) VALUES ('Nguyen Van A'), ('Tran Thi B'), ('Le Van C')")
                conn.commit()
            cur.execute(sql.replace("?", "%s"), params)
            rows = cur.fetchall() if fetch else None
            conn.commit()
        conn.close()
        return rows
    else:
        conn = sqlite3.connect("users.db")
        cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS user (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL)")
        cur.execute("SELECT COUNT(*) FROM user")
        if cur.fetchone()[0] == 0:
            cur.executemany("INSERT INTO user (name) VALUES (?)", [("Nguyen Van A",), ("Tran Thi B",), ("Le Van C",)])
            conn.commit()
        cur.execute(sql, params)
        rows = cur.fetchall() if fetch else None
        conn.commit()
        conn.close()
        return rows

@app.route("/")
def home():
    try:
        rows = run_query("SELECT id, name FROM user", fetch=True)
        trs = "".join(f"<tr><td>{r[0]}</td><td>{r[1]}</td></tr>" for r in rows)
        form = "<form method='post' action='/add' style='margin-top:12px'><input name='name' placeholder='Nhap ten user' required> <button type='submit'>Them User</button></form>"
        return f"<h2>De 04 1 (Repo de03) - Danh sach User1111 [{get_db_mode()}]</h2><table border='1' cellpadding='8'><tr><th>ID</th><th>Name</th></tr>{trs}</table>{form}"
    except Exception as e:
        return f"<h3>Dang ket noi Database, bam F5 sau 5 giay... ({e})</h3>"

@app.route("/add", methods=["POST"])
def add_user():
    name = request.form.get("name", "").strip()
    if name:
        run_query("INSERT INTO user (name) VALUES (?)", (name,))
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
