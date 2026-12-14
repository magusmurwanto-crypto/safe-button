from flask import Flask, render_template, request, jsonify
import json, os

app = Flask(__name__)
FILE_USER = "users.json"

def load_user():
    if not os.path.exists(FILE_USER):
        return {}
    try:
        with open(FILE_USER) as f:
            return json.load(f)
    except:
        return {}

def save_user(data):
    with open(FILE_USER, "w") as f:
        json.dump(data, f)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/daftar', methods=['POST'])
def daftar():
    d = request.get_json()
    u = d.get('username','').strip()
    p = d.get('password','')
    if not u or not p:
        return jsonify({"ok": False, "pesan": "Isi Username dan Password dulu!"})
    users = load_user()
    if u in users:
        return jsonify({"ok": False, "pesan": "Username sudah dipakai, coba yang lain!"})
    users[u] = p
    save_user(users)
    return jsonify({"ok": True, "pesan": "Pendaftaran Berhasil! Silahkan Login"})

@app.route('/api/login', methods=['POST'])
def login():
    d = request.get_json()
    u = d.get('username','').strip()
    p = d.get('password','')
    users = load_user()
    if u in users and users[u] == p:
        return jsonify({"ok": True, "pesan": "Login Berhasil!"})
    return jsonify({"ok": False, "pesan": "Username atau Password Salah!"})

@app.route('/api/panik', methods=['POST'])
def panik():
    d = request.get_json()
    print("PANIK:", d)
    return jsonify({"ok": True, "pesan": "Laporan terkirim, kami akan membantu Anda secepatnya"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
