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

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE, password TEXT, nohp TEXT, nik TEXT,
        passport TEXT, negara TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS sos_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT, nik TEXT, nohp TEXT, lat TEXT, lon TEXT,
        waktu DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    conn.commit(); conn.close()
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
            supabase.table("users").insert({"username":u,"password":p,"nohp":h,"nik":n,"passport":pas,"negara":negara}).execute()
            return jsonify({"ok":True, "msg":"Berhasil Daftar "+u+"!"})
        except Exception as e: print("Supabase register gagal:", e)
    try:
        conn = sqlite3.connect(DB); c = conn.cursor()
        c.execute("INSERT INTO users (username,password,nohp,nik,passport,negara) VALUES (?,?,?,?,?,?)", (u,p,h,n,pas,negara))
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
            r = supabase.table("users").select("username,nohp,nik,passport,negara").order("username").execute()
            return jsonify([{"username":x["username"],"nohp":x.get("nohp"),"nik":x.get("nik"),"passport":x.get("passport"),"negara":x.get("negara")} for x in (r.data or [])])
        except Exception as e: print("Supabase users gagal:", e)
    conn = sqlite3.connect(DB); c = conn.cursor()
    c.execute("SELECT username,nohp,nik FROM users ORDER BY id DESC")
    rows = c.fetchall(); conn.close()
    return jsonify([{"username":r[0],"nohp":r[1],"nik":r[2]} for r in rows])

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
        try: supabase.table("sos_log").insert({"username":d.get("username"),"nik":d.get("nik"),"nohp":d.get("nohp"),"lat":str(d.get("lat")),"lon":str(d.get("lon"))}).execute()
        except Exception as e: print("Supabase SOS gagal:", e)
    conn = sqlite3.connect(DB); c = conn.cursor()
    c.execute("INSERT INTO sos_log (username,nik,nohp,lat,lon) VALUES (?,?,?,?,?)", (d.get("username"),d.get("nik"),d.get("nohp"),d.get("lat"),d.get("lon")))
    conn.commit(); conn.close()
    return jsonify({"ok":True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
