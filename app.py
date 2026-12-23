from flask import Flask, render_template, request, jsonify
import sqlite3, os, re

app = Flask(__name__)
DB = "database.db"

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

# --- BARU: CEK NIK KETAT ---
def cek_nik(nik):
    if not re.match(r'^[0-9]{16}$', nik): return "NIK harus 16 angka!"
    if len(set(nik)) == 1: return "NIK tidak valid!"
    prov = nik[:2]
    daftar = ['11','12','13','14','15','16','17','18','19','21','31','32','33','34','35','36','51','52','53','61','62','63','64','65','71','72','73','74','75','76','81','82','91','92']
    if prov not in daftar: return "Kode wilayah NIK tidak valid!"
    tgl = int(nik[6:8]); bln = int(nik[8:10])
    if tgl > 40: tgl -= 40
    if tgl < 1 or tgl > 31: return "Tanggal lahir di NIK tidak valid!"
    if bln < 1 or bln > 12: return "Bulan lahir di NIK tidak valid!"
    hari = [31,29,31,30,31,30,31,31,30,31,30,31]
    if tgl > hari[bln-1]: return "Tanggal lahir di NIK tidak valid!"
    return ""

# --- BARU: CEK PASSPORT ---
def cek_passport(pas):
    if not re.match(r'^[A-Z][A-Z0-9]{7,8}$', pas): return "Passport tidak valid! Contoh X1234567"
    return ""

# --- BARU: CEK NO HP + LUAR NEGERI ---
def cek_nohp(h):
    h = h.replace(" ", "").replace("-", "")
    angka = h.replace("+", "")
    if len(set(angka)) == 1: return "No HP tidak valid!"
    if h.startswith("+"):
        if not re.match(r'^\+\d{10,15}$', h): return "No HP tidak valid! Contoh +628123456789"
        return ""
    if re.match(r'^08[1-9][0-9]{7,10}$', h): return ""
    if re.match(r'^628[1-9][0-9]{7,10}$', h): return ""
    return "No HP tidak valid! Contoh +628123456789 atau 08123456789"

# ===== TAMBAHAN BARU 1: BIAR DB LAMA NGGAK ERROR =====
def tambah_kolom(table, kolom, tipe):
    try:
        conn = sqlite3.connect(DB); c = conn.cursor()
        c.execute(f"PRAGMA table_info({table})")
        cols = [r[1] for r in c.fetchall()]
        if kolom not in cols:
            c.execute(f"ALTER TABLE {table} ADD COLUMN {kolom} {tipe}")
            conn.commit()
        conn.close()
    except Exception as e:
        print("Tambah kolom gagal:", e)

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE, password TEXT, nohp TEXT, nik TEXT,
        passport TEXT, negara TEXT, chat_app TEXT, chat_id TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS sos_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT, nik TEXT, nohp TEXT, lat TEXT, lon TEXT,
        status TEXT DEFAULT 'DITERIMA',
        waktu DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    conn.commit(); conn.close()
    # TAMBAHAN BARU: Kalau DB Ayah yang lama belum ada kolom ini, otomatis ditambah
    tambah_kolom("users", "chat_app", "TEXT")
    tambah_kolom("users", "chat_id", "TEXT")
    tambah_kolom("sos_log", "status", "TEXT DEFAULT 'DITERIMA'")
init_db()

# --- 4 FUNGSI HALAMAN ---
@app.route("/")
def home(): return render_template("index.html")

@app.route("/v2")
def home_v2(): return render_template("index_v2.html")

@app.route("/v3")
def home_v3(): return render_template("index_v3.html")

@app.route("/v4")
def home_v4(): return render_template("index_v4.html")

# --- DAFTAR BARU ---
@app.route("/api/register", methods=["POST"])
def register():
    d = request.get_json()
    u = d.get("username","").strip(); p = d.get("password","").strip()
    h = d.get("nohp","").strip(); n = d.get("nik","").strip()
    pas = d.get("passport","").strip().upper()
    negara = d.get("negara","Indonesia").strip()
    # ===== TAMBAHAN BARU 2: Ambil WeChat / IG =====
    chat_app = d.get("chat_app","WhatsApp").strip()
    chat_id = d.get("chat_id","").strip()
    if not u or not p or not h: return jsonify({"ok":False, "msg":"Isi Username, Password, No HP ya!"})
    err_hp = cek_nohp(h)
    if err_hp: return jsonify({"ok":False, "msg":err_hp})
    if not n and not pas: return jsonify({"ok":False, "msg":"Isi NIK atau Passport salah satu!"})
    if n:
        err = cek_nik(n)
        if err: return jsonify({"ok":False, "msg":err})
    if pas:
        err = cek_passport(pas)
        if err: return jsonify({"ok":False, "msg":err})
    if supabase:
        try:
            cek = supabase.table("users").select("*").eq("username", u).execute()
            if cek.data: return jsonify({"ok":False, "msg":"Username sudah dipakai! Coba yang lain!"})
            supabase.table("users").insert({"username":u,"password":p,"nohp":h,"nik":n,"passport":pas,"negara":negara,"chat_app":chat_app,"chat_id":chat_id}).execute()
            return jsonify({"ok":True, "msg":"Berhasil Daftar "+u+"!"})
        except Exception as e: print("Supabase register gagal:", e)
    try:
        conn = sqlite3.connect(DB); c = conn.cursor()
        c.execute("INSERT INTO users (username,password,nohp,nik,passport,negara,chat_app,chat_id) VALUES (?,?,?,?,?,?,?,?)", (u,p,h,n,pas,negara,chat_app,chat_id))
        conn.commit(); conn.close()
        return jsonify({"ok":True, "msg":"Berhasil Daftar "+u+"!"})
    except: return jsonify({"ok":False, "msg":"Username sudah dipakai! Coba yang lain!"})

@app.route("/api/login", methods=["POST"])
def login():
    d = request.get_json()
    u = d.get("username","").strip(); p = d.get("password","").strip()
    if u == "admin" and p == "admin123":
        return jsonify({"ok":True, "username":"ADMIN", "nohp":"-", "nik":"-"})
    if supabase:
        try:
            r = supabase.table("users").select("*").eq("username", u).eq("password", p).execute()
            if r.data:
                row = r.data[0]
                return jsonify({"ok":True, "username":row["username"], "nohp":row.get("nohp"), "nik":row.get("nik"), "passport":row.get("passport")})
        except Exception as e: print("Supabase login gagal:", e)
    conn = sqlite3.connect(DB); c = conn.cursor()
    c.execute("SELECT username,nohp,nik FROM users WHERE username=? AND password=?", (u,p))
    row = c.fetchone(); conn.close()
    if row: return jsonify({"ok":True, "username":row[0], "nohp":row[1], "nik":row[2]})
    return jsonify({"ok":False, "msg":"Username / Password salah!"})

@app.route("/api/users")
def users():
    if supabase:
        try:
            r = supabase.table("users").select("username,nohp,nik,passport,negara,chat_app,chat_id").order("username").execute()
            return jsonify([{"username":x["username"],"nohp":x.get("nohp"),"nik":x.get("nik"),"passport":x.get("passport"),"negara":x.get("negara"),"chat_app":x.get("chat_app"),"chat_id":x.get("chat_id")} for x in (r.data or [])])
        except Exception as e: print("Supabase users gagal:", e)
    conn = sqlite3.connect(DB); c = conn.cursor()
    c.execute("SELECT username,nohp,nik,passport,negara,chat_app,chat_id FROM users ORDER BY id DESC")
    rows = c.fetchall(); conn.close()
    return jsonify([{"username":r[0],"nohp":r[1],"nik":r[2],"passport":r[3],"negara":r[4],"chat_app":r[5],"chat_id":r[6]} for r in rows])

@app.route("/api/users/<username>", methods=["DELETE"])
def hapus_user(username):
    if supabase:
        try: supabase.table("users").delete().eq("username", username).execute()
        except Exception as e: print("Supabase hapus gagal:", e)
    conn = sqlite3.connect(DB); c = conn.cursor()
    c.execute("DELETE FROM users WHERE username=?", (username,)); conn.commit(); conn.close()
    return jsonify({"ok":True, "msg":f"Member {username} dihapus!"})

@app.route("/api/sos", methods=["POST"])
def sos():
    d = request.get_json()
    if supabase:
        try: supabase.table("sos_log").insert({"username":d.get("username"),"nik":d.get("nik"),"nohp":d.get("nohp"),"lat":str(d.get("lat")),"lon":str(d.get("lon")),"status":"DITERIMA"}).execute()
        except Exception as e: print("Supabase SOS gagal:", e)
    conn = sqlite3.connect(DB); c = conn.cursor()
    c.execute("INSERT INTO sos_log (username,nik,nohp,lat,lon,status) VALUES (?,?,?,?,?,'DITERIMA')", (d.get("username"),d.get("nik"),d.get("nohp"),d.get("lat"),d.get("lon")))
    conn.commit(); conn.close()
    return jsonify({"ok":True})

# ===== TAMBAHAN BARU 3: 4 API BARU UNTUK ADMIN + STATUS + AMAN - TEMPEL DI BAWAH SINI =====
@app.route("/api/sos/list")
def sos_list():
    if supabase:
        try:
            r = supabase.table("sos_log").select("*").order("id", desc=True).execute()
            return jsonify([{"id":x.get("id"),"username":x.get("username"),"nohp":x.get("nohp"),"lat":x.get("lat"),"lon":x.get("lon"),"status":x.get("status","DITERIMA"),"waktu":x.get("waktu","")} for x in (r.data or [])])
        except Exception as e: print("Supabase sos list gagal:", e)
    conn = sqlite3.connect(DB); c = conn.cursor()
    c.execute("SELECT id, username, nohp, lat, lon, status, waktu FROM sos_log ORDER BY id DESC")
    rows = c.fetchall(); conn.close()
    return jsonify([{"id":r[0],"username":r[1],"nohp":r[2],"lat":r[3],"lon":r[4],"status":r[5] or "DITERIMA","waktu":r[6]} for r in rows])

@app.route("/api/sos/update", methods=["POST"])
def sos_update():
    d = request.get_json()
    if supabase:
        try: supabase.table("sos_log").update({"status":d.get("status")}).eq("id", d.get("id")).execute()
        except Exception as e: print("Supabase sos update gagal:", e)
    conn = sqlite3.connect(DB); c = conn.cursor()
    c.execute("UPDATE sos_log SET status=? WHERE id=?", (d.get("status"), d.get("id")))
    conn.commit(); conn.close()
    return jsonify({"ok":True})

@app.route("/api/sos/status/<username>")
def sos_status(username):
    if supabase:
        try:
            r = supabase.table("sos_log").select("status,waktu").eq("username", username).order("id", desc=True).limit(1).execute()
            if r.data: return jsonify({"ok":True, "status":r.data[0].get("status","DITERIMA"), "waktu":r.data[0].get("waktu","")})
        except Exception as e: print("Supabase sos status gagal:", e)
    conn = sqlite3.connect(DB); c = conn.cursor()
    c.execute("SELECT status, waktu FROM sos_log WHERE username=? ORDER BY id DESC LIMIT 1", (username,))
    row = c.fetchone(); conn.close()
    if row: return jsonify({"ok":True, "status":row[0] or "DITERIMA", "waktu":row[1]})
    return jsonify({"ok":False})

@app.route("/api/sos/aman", methods=["POST"])
def sos_aman():
    d = request.get_json()
    if supabase:
        try:
            r = supabase.table("sos_log").select("id").eq("username", d.get("username")).order("id", desc=True).limit(1).execute()
            if r.data: supabase.table("sos_log").update({"status":"SAYA SUDAH AMAN"}).eq("id", r.data[0]["id"]).execute()
        except Exception as e: print("Supabase sos aman gagal:", e)
    conn = sqlite3.connect(DB); c = conn.cursor()
    c.execute("UPDATE sos_log SET status='SAYA SUDAH AMAN' WHERE username=? ORDER BY id DESC LIMIT 1", (d.get("username"),))
    conn.commit(); conn.close()
    return jsonify({"ok":True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
