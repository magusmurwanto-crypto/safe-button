from flask import Flask, render_template, request, jsonify
import sqlite3, os

app = Flask(__name__)
DB = "database.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        nohp TEXT,
        nik TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS sos_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        nik TEXT,
        nohp TEXT,
        lat TEXT,
        lon TEXT,
        waktu DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/register", methods=["POST"])
def register():
    d = request.get_json()
    u = d.get("username","").strip()
    p = d.get("password","").strip()
    h = d.get("nohp","").strip()
    n = d.get("nik","").strip()
    if not u or not p or not h or not n:
        return jsonify({"ok":False, "msg":"Isi semua ya!"})
    try:
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("INSERT INTO users (username,password,nohp,nik) VALUES (?,?,?,?)", (u,p,h,n))
        conn.commit()
        conn.close()
        return jsonify({"ok":True, "msg":"Berhasil Daftar "+u+"!"})
    except:
        return jsonify({"ok":False, "msg":"Username sudah dipakai! Coba yang lain!"})

@app.route("/api/login", methods=["POST"])
def login():
    d = request.get_json()
    u = d.get("username","").strip()
    p = d.get("password","").strip()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT username,nohp,nik FROM users WHERE username=? AND password=?", (u,p))
    row = c.fetchone()
    conn.close()
    if row:
        return jsonify({"ok":True, "username":row[0], "nohp":row[1], "nik":row[2]})
    return jsonify({"ok":False, "msg":"Username / Password salah!"})

@app.route("/api/users")
def users():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT username,nohp,nik FROM users ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return jsonify([{"username":r[0],"nohp":r[1],"nik":r[2]} for r in rows])

@app.route("/api/sos", methods=["POST"])
def sos():
    d = request.get_json()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT INTO sos_log (username,nik,nohp,lat,lon) VALUES (?,?,?,?,?)", (d.get("username"),d.get("nik"),d.get("nohp"),d.get("lat"),d.get("lon")))
    conn.commit()
    conn.close()
    return jsonify({"ok":True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
