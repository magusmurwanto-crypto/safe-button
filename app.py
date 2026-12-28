from flask import Flask, render_template, request, jsonify
import os, re

app = Flask(__name__)

SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")
supabase = None
if SUPABASE_URL and SUPABASE_KEY:
    try:
        from supabase import create_client
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        print("Pakai Supabase - Baru")
    except Exception as e:
        print("Supabase gagal:", e)
        supabase = None
else:
    print("SUPABASE_URL / SUPABASE_KEY belum diisi di Render!")

def db_error():
    return jsonify({"ok":False, "msg":"Database Supabase belum nyambung! Cek SUPABASE_URL & SUPABASE_KEY di Render!"})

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

def cek_passport(pas):
    if not re.match(r'^[A-Z][A-Z0-9]{7,8}$', pas): return "Passport tidak valid! Contoh X1234567"
    return ""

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

@app.route("/")
def home(): return render_template("index.html")

@app.route("/v2")
def home_v2(): return render_template("index_v2.html")

@app.route("/v3")
def home_v3(): return render_template("index_v3.html")

@app.route("/v4")
def home_v4(): return render_template("index_v4.html")

@app.route("/api/register", methods=["POST"])
def register():
    if not supabase: return db_error()
    d = request.get_json()
    u = d.get("username","").strip(); p = d.get("password","").strip()
    h = d.get("nohp","").strip(); n = d.get("nik","").strip()
    pas = d.get("passport","").strip().upper()
    negara = d.get("negara","Indonesia").strip()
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
    try:
        cek = supabase.table("users").select("*").eq("username", u).execute()
        if cek.data: return jsonify({"ok":False, "msg":"Username sudah dipakai! Coba yang lain!"})
        supabase.table("users").insert({"username":u,"password":p,"nohp":h,"nik":n,"passport":pas,"negara":negara,"chat_app":chat_app,"chat_id":chat_id}).execute()
        return jsonify({"ok":True, "msg":"Berhasil Daftar "+u+"!"})
    except Exception as e:
        print("Supabase register gagal:", e)
        return jsonify({"ok":False, "msg":"Gagal simpan ke Supabase: "+str(e)})

@app.route("/api/login", methods=["POST"])
def login():
    d = request.get_json()
    u = d.get("username","").strip(); p = d.get("password","").strip()
    if u == "admin" and p == "admin123":
        return jsonify({"ok":True, "username":"ADMIN", "nohp":"-", "nik":"-"})
    if not supabase: return db_error()
    try:
        r = supabase.table("users").select("*").eq("username", u).eq("password", p).execute()
        if r.data:
            row = r.data[0]
            return jsonify({"ok":True, "username":row["username"], "nohp":row.get("nohp"), "nik":row.get("nik"), "passport":row.get("passport"), "negara":row.get("negara"), "chat_app":row.get("chat_app"), "chat_id":row.get("chat_id")})
    except Exception as e:
        print("Supabase login gagal:", e)
        return jsonify({"ok":False, "msg":"Gagal cek Supabase: "+str(e)})
    return jsonify({"ok":False, "msg":"Username / Password salah!"})

@app.route("/api/users")
def users():
    if not supabase: return jsonify([])
    try:
        r = supabase.table("users").select("username,nohp,nik,passport,negara,chat_app,chat_id").order("username").execute()
        return jsonify([{"username":x["username"],"nohp":x.get("nohp"),"nik":x.get("nik"),"passport":x.get("passport"),"negara":x.get("negara"),"chat_app":x.get("chat_app"),"chat_id":x.get("chat_id")} for x in (r.data or [])])
    except Exception as e:
        print("Supabase users gagal:", e)
        return jsonify([])

@app.route("/api/users/<username>", methods=["DELETE"])
def hapus_user(username):
    if not supabase: return db_error()
    try:
        supabase.table("users").delete().eq("username", username).execute()
        supabase.table("sos_log").delete().eq("username", username).execute()
        return jsonify({"ok":True, "msg":f"Member {username} dihapus!"})
    except Exception as e:
        return jsonify({"ok":False, "msg":"Gagal hapus: "+str(e)})

@app.route("/api/sos", methods=["POST"])
def sos():
    if not supabase: return db_error()
    d = request.get_json()
    try:
        supabase.table("sos_log").insert({"username":d.get("username"),"nik":d.get("nik"),"nohp":d.get("nohp"),"lat":str(d.get("lat")),"lon":str(d.get("lon")),"status":"DITERIMA"}).execute()
        return jsonify({"ok":True})
    except Exception as e:
        print("Supabase SOS gagal:", e)
        return jsonify({"ok":False, "msg":str(e)})

@app.route("/api/sos/list")
def sos_list():
    if not supabase: return jsonify([])
    try:
        r = supabase.table("sos_log").select("*").order("id", desc=True).execute()
        return jsonify([{"id":x.get("id"),"username":x.get("username"),"nohp":x.get("nohp"),"lat":x.get("lat"),"lon":x.get("lon"),"status":x.get("status","DITERIMA"),"waktu":x.get("waktu","")} for x in (r.data or [])])
    except Exception as e:
        print("Supabase sos list gagal:", e)
        return jsonify([])

@app.route("/api/sos/update", methods=["POST"])
def sos_update():
    if not supabase: return db_error()
    d = request.get_json()
    try:
        supabase.table("sos_log").update({"status":d.get("status")}).eq("id", d.get("id")).execute()
        return jsonify({"ok":True})
    except Exception as e:
        return jsonify({"ok":False, "msg":str(e)})

@app.route("/api/sos/<int:sos_id>", methods=["DELETE"])
def hapus_sos(sos_id):
    if not supabase: return db_error()
    try:
        supabase.table("sos_log").delete().eq("id", sos_id).execute()
        return jsonify({"ok":True, "msg":"Laporan SOS dihapus!"})
    except Exception as e:
        return jsonify({"ok":False, "msg":"Gagal hapus laporan: "+str(e)})

@app.route("/api/sos/status/<username>")
def sos_status(username):
    if not supabase: return jsonify({"ok":False})
    try:
        r = supabase.table("sos_log").select("status,waktu").eq("username", username).order("id", desc=True).limit(1).execute()
        if r.data: return jsonify({"ok":True, "status":r.data[0].get("status","DITERIMA"), "waktu":r.data[0].get("waktu","")})
    except Exception as e:
        print("Supabase sos status gagal:", e)
    return jsonify({"ok":False})

@app.route("/api/sos/aman", methods=["POST"])
def sos_aman():
    if not supabase: return db_error()
    d = request.get_json()
    try:
        r = supabase.table("sos_log").select("id").eq("username", d.get("username")).order("id", desc=True).limit(1).execute()
        if r.data: supabase.table("sos_log").update({"status":"SAYA SUDAH AMAN"}).eq("id", r.data[0]["id"]).execute()
        return jsonify({"ok":True})
    except Exception as e:
        return jsonify({"ok":False, "msg":str(e)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))