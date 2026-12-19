from flask import Flask, render_template, request, jsonify
import sqlite3, os

app = Flask(__name__)
DB = "database.db"

# --- DATABASE BARU (SUPABASE) + LAMA (SQLITE) ---
SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")
supabase = None
if SUPABASE_URL and SUPABASE_KEY:
    try:
        from supabase import create_client
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        print("Pakai Supabase - Baru")
    except Exception as e:
        print("Supabase gagal, pakai SQLite lama:", e)
        supabase = None

def init_db():
    # Tetap bikin tabel lama, buat cadangan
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

# --- JALAN LAMA & BARU ---
@app.route("/")
def home():
    return render_template("index.html")  # YANG ASLI - TIDAK DIUBAH

@app.route("/v2")
def home_v2():
    return render_template("index_v2.html")  # YANG BARU V2

# --- FUNGSI LAMA: DAFTAR - TIDAK DIKURANGI ---
@app.route("/api/register", methods=["POST"])
def register():
    d = request.get_json()
    u = d.get("username","").strip()
    p = d.get("password","").strip()
    h = d.get("nohp","").strip()
    n = d.get("nik","").strip()
    if not u or not p or not h or not n:
        return jsonify({"ok":False, "msg":"Isi semua ya!"})
    # Coba ke Supabase dulu kalau ada
    if supabase:
        try:
            cek = supabase.table("users").select("*").eq("username", u).execute()
            if cek.data:
                return jsonify({"ok":False, "msg":"Username sudah dipakai! Coba yang lain!"})
            supabase.table("users").insert({"username":u,"password":p,"nohp":h,"nik":n}).execute()
            return jsonify({"ok":True, "msg":"Berhasil Daftar "+u+"!"})
        except Exception as e:
            print("Supabase register gagal, pindah ke SQLite:", e)
    # Kalau tidak ada Supabase, pakai SQLite lama
    try:
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("INSERT INTO users (username,password,nohp,nik) VALUES (?,?,?,?)", (u,p,h,n))
        conn.commit()
        conn.close()
        return jsonify({"ok":True, "msg":"Berhasil Daftar "+u+"!"})
    except:
        return jsonify({"ok":False, "msg":"Username sudah dipakai! Coba yang lain!"})

# --- FUNGSI LAMA: LOGIN - TIDAK DIKURANGI + ADMIN ---
@app.route("/api/login", methods=["POST"])
def login():
    d = request.get_json()
    u = d.get("username","").strip()
    p = d.get("password","").strip()
    if u == "admin" and p == "admin123":
        return jsonify({"ok":True, "username":"ADMIN", "nohp":"-", "nik":"-"})
    if supabase:
        try:
            r = supabase.table("users").select("*").eq("username", u).eq("password", p).execute()
            if r.data:
                row = r.data[0]
                return jsonify({"ok":True, "username":row["username"], "nohp":row.get("nohp"), "nik":row.get("nik")})
        except Exception as e:
            print("Supabase login gagal:", e)
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT username,nohp,nik FROM users WHERE username=? AND password=?", (u,p))
    row = c.fetchone()
    conn.close()
    if row:
        return jsonify({"ok":True, "username":row[0], "nohp":row[1], "nik":row[2]})
    return jsonify({"ok":False, "msg":"Username / Password salah!"})

# --- FUNGSI LAMA: LIHAT MEMBER - TIDAK DIKURANGI ---
@app.route("/api/users")
def users():
    if supabase:
        try:
            r = supabase.table("users").select("username,nohp,nik").order("username").execute()
            return jsonify([{"username":x["username"],"nohp":x.get("nohp"),"nik":x.get("nik")} for x in (r.data or [])])
        except Exception as e:
            print("Supabase users gagal:", e)
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT username,nohp,nik FROM users ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return jsonify([{"username":r[0],"nohp":r[1],"nik":r[2]} for r in rows])

# --- BARU: HAPUS MEMBER (BUAT ADMIN) ---
@app.route("/api/users/<username>", methods=["DELETE"])
def hapus_user(username):
    if supabase:
        try:
            supabase.table("users").delete().eq("username", username).execute()
        except Exception as e:
            print("Supabase hapus gagal:", e)
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE username=?", (username,))
    conn.commit()
    conn.close()
    return jsonify({"ok":True, "msg":f"Member {username} dihapus!"})

# --- FUNGSI LAMA: SOS - TIDAK DIKURANGI ---
@app.route("/api/sos", methods=["POST"])
def sos():
    d = request.get_json()
    if supabase:
        try:
            supabase.table("sos_log").insert({"username":d.get("username"),"nik":d.get("nik"),"nohp":d.get("nohp"),"lat":str(d.get("lat")),"lon":str(d.get("lon"))}).execute()
        except Exception as e:
            print("Supabase SOS gagal:", e)
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT INTO sos_log (username,nik,nohp,lat,lon) VALUES (?,?,?,?,?)", (d.get("username"),d.get("nik"),d.get("nohp"),d.get("lat"),d.get("lon")))
    conn.commit()
    conn.close()
    return jsonify({"ok":True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))