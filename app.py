from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/lapor", methods=["GET", "POST"])
def lapor():
    if request.method == "POST":
        kota = request.form.get("kota")
        cerita = request.form.get("cerita")
        conn = sqlite3.connect("tombol_aman.db")
        conn.execute("CREATE TABLE IF NOT EXISTS laporan (kota TEXT, cerita TEXT)")
        conn.execute("INSERT INTO laporan (kota, cerita) VALUES (?, ?)", (kota, cerita))
        conn.commit()
        conn.close()
        return "Laporan terkirim. Terima kasih, Anda tidak sendiri."
    return render_template("lapor.html")

@app.route("/edukasi")
def edukasi():
    return render_template("edukasi.html")

if __name__ == "__main__":
    app.run(debug=True)
