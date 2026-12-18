import os
import sqlite3
from flask import Flask
import pymysql

app = Flask(__name__)

def get_users():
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
            cur.execute("SELECT id, name FROM user")
            rows = cur.fetchall()
        conn.close()
        return rows, "MySQL (Docker)"
    else:
        conn = sqlite3.connect("users.db")
        cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS user (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL)")
        cur.execute("SELECT COUNT(*) FROM user")
        if cur.fetchone()[0] == 0:
            cur.executemany("INSERT INTO user (name) VALUES (?)", [("Nguyen Van A",), ("Tran Thi B",), ("Le Van C",)])
            conn.commit()
        cur.execute("SELECT id, name FROM user")
        rows = cur.fetchall()
        conn.close()
        return rows, "SQLite (Cloud/Local)"

@app.route("/")
def home():
    try:
        rows, db_mode = get_users()
        trs = "".join(f"<tr><td>{r[0]}</td><td>{r[1]}</td></tr>" for r in rows)
        return f"<h2>De 04 (Repo de03) - Danh sach User [{db_mode}]</h2><table border='1' cellpadding='8'><tr><th>ID</th><th>Name</th></tr>{trs}</table>"
    except Exception as e:
        return f"<h3>Dang ket noi Database, bam F5 sau 5 giay... ({e})</h3>"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
