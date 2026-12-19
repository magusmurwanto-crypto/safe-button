# app.py - VERSI AMAN, LAMA + BARU JALAN BARENG
from flask import Flask, render_template, request, jsonify
import os

app = Flask(__name__)

# --- SUPABASE SETUP ---
SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")
supabase = None
if SUPABASE_URL and SUPABASE_KEY:
    try:
        from supabase import create_client
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        print("Supabase ON")
    except Exception as e:
        print("Supabase gagal, pakai memori dulu:", e)

users_memori = {}

def get_users():
    if supabase:
        r = supabase.table("users").select("*").execute()
        return r.data or []
    return list(users_memori.values())

def find_user(username):
    if supabase:
        r = supabase.table("users").select("*").eq("username", username).execute()
        return r.data[0] if r.data else None
    return users_memori.get(username)

# --- JALAN LAMA & BARU ---
@app.route("/")
def index_lama():
    return render_template("index.html")

@app.route("/v2")
def index_baru():
    return render_template("index_v2.html")

# --- API ---
@app.route("/api/register", methods=["POST"])
def register():
    d = request.json
    if find_user(d["username"]):
        return jsonify({"ok": False, "msg": "Username sudah ada!"})
    data = {"username": d["username"], "password": d["password"], "nohp": d["nohp"], "nik": d["nik"]}
    if supabase:
        supabase.table("users").insert(data).execute()
    else:
        users_memori[d["username"]] = data
    return jsonify({"ok": True, "msg": "Daftar Berhasil! Silahkan Login!"})

@app.route("/api/login", methods=["POST"])
def login():
    d = request.json
    u = find_user(d["username"])
    if u and u["password"] == d["password"]:
        return jsonify({"ok": True, "username": u["username"], "nik": u["nik"], "nohp": u["nohp"]})
    return jsonify({"ok": False, "msg": "Username / Password salah!"})

@app.route("/api/users")
def list_users():
    return jsonify(get_users())

@app.route("/api/users/<username>", methods=["DELETE"])
def hapus_user(username):
    if supabase:
        supabase.table("users").delete().eq("username", username).execute()
    else:
        users_memori.pop(username, None)
    return jsonify({"ok": True, "msg": f"Member {username} dihapus!"})

@app.route("/api/sos", methods=["POST"])
def sos():
    print("SOS:", request.json)
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))