from flask import Flask, render_template_string, request, redirect, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "LEARNOVA-2026-guvenli-anahtar"

def db():
    con = sqlite3.connect("learnova.db")
    con.row_factory = sqlite3.Row
    return con

def kurulum():
    con = db()
    con.execute("""
    CREATE TABLE IF NOT EXISTS kullanicilar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kullanici_adi TEXT UNIQUE NOT NULL,
        sifre TEXT NOT NULL
    )
    """)
    con.execute("""
    CREATE TABLE IF NOT EXISTS egitimlerim (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kullanici TEXT NOT NULL,
        ders TEXT NOT NULL,
        tamamlandi INTEGER DEFAULT 0,
        UNIQUE(kullanici, ders)
    )
    """)
    con.commit()
    con.close()

egitimler = {
    "python": ("Python Programlama", "Yazılım", "Python öğrenmeye başla."),
    "yapayzeka": ("Yapay Zekâ", "Teknoloji", "Yapay zekâ dünyasını keşfet."),
    "veri": ("Veri Bilimi", "Veri Bilimi", "Verileri analiz etmeyi öğren."),
    "web": ("Web Tasarımı", "Yazılım", "Web sitesi tasarlamayı öğren."),
    "siber": ("Siber Güvenlik", "Teknoloji", "Dijital güvenliğin temellerini öğren.")
}

stil = """
<style>
* {box-sizing:border-box;margin:0;padding:0}
body {
 background:#0b0b0b;color:white;
 font-family:Arial,sans-serif;
}
header {
 padding:23px 8%;display:flex;
 justify-content:space-between;align-items:center;
 border-bottom:1px solid #333;
}
.logo {color:#d4af37;font-size:27px;font-weight:bold;letter-spacing:3px}
nav a {color:white;text-decoration:none;margin-left:16px}
nav a:hover {color:#d4af37}
.container {padding:45px 8%;min-height:75vh}
h1,h2 {color:#d4af37;margin-bottom:20px}
p {color:#bbb;line-height:1.7}
.cards {
 display:grid;
 grid-template-columns:repeat(auto-fit,minmax(220px,1fr));
 gap:20px;margin:25px 0;
}
.card {
 background:#181818;border:1px solid #383838;
 padding:25px;border-radius:12px;
}
.card h3 {color:#d4af37;margin-bottom:15px}
.btn {
 display:inline-block;background:#d4af37;color:black;
 padding:12px 20px;border:0;border-radius:6px;
 text-decoration:none;font-weight:bold;margin-top:15px;
 cursor:pointer;
}
.btn:hover {background:#f0d36b}
input {
 width:100%;padding:14px;margin:12px 0;
 background:#292929;color:white;
 border:1px solid #555;border-radius:6px;
}
.form {
 max-width:420px;margin:35px auto;
 background:#181818;padding:30px;
 border:1px solid #d4af37;border-radius:12px;
}
.form button {width:100%}
.form a {color:#d4af37}
footer {
 text-align:center;padding:25px;
 color:#888;border-top:1px solid #333;
}
.message {color:#ff7777;margin:15px 0}
@media(max-width:650px) {
 header {flex-direction:column;gap:20px}
 nav {display:flex;flex-wrap:wrap;justify-content:center;gap:12px}
 nav a {margin:0}
}
</style>
"""

def sayfa(baslik, icerik, **veriler):
    veriler.setdefault("kullanici",session.get("kullanici"))

    return render_template_string("""
    <!DOCTYPE html>
    <html lang="tr">
    <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{{ baslik }} | LEARNOVA</title>
    """ + stil + """
    </head>
    <body>
    <header>
      <div class="logo">LEARNOVA</div>
      <nav>
        <a href="/">Ana Sayfa</a>
        {% if kullanici %}
          <a href="/panel">Panelim</a>
          <a href="/katalog">Eğitimler</a>
          <a href="/profil">Profilim</a>
          <a href="/cikis">Çıkış</a>
        {% else %}
          <a href="/giris">Giriş Yap</a>
          <a href="/kayit">Kayıt Ol</a>
        {% endif %}
      </nav>
    </header>
    <main class="container">""" + icerik + """
    </main>
    <footer>© 2026 LEARNOVA | Geleceğini Bilgiyle Şekillendir.</footer>
    </body>
    </html>
    """, baslik=baslik, **veriler)

@app.route("/")
def home():
    return sayfa("Ana Sayfa", """
    <div style="text-align:center;padding:55px 10px">
      <h1>Geleceğini Bilgiyle Şekillendir.</h1>
      <p>Öğren, keşfet ve kendini geliştir. LEARNOVA ile geleceğe hazırlan.</p>
      <a class="btn" href="/katalog">Eğitimleri Keşfet</a>
    </div>
    <h2>Öne Çıkan Kategoriler</h2>
    <div class="cards">
      <div class="card"><h3>💻 Yazılım</h3><p>Programlama öğren.</p></div>
      <div class="card"><h3>🤖 Yapay Zekâ</h3><p>Yeni teknolojileri keşfet.</p></div>
      <div class="card"><h3>📊 Veri Bilimi</h3><p>Veri analizini öğren.</p></div>
      <div class="card"><h3>🔐 Siber Güvenlik</h3><p>Dijital güvenliği keşfet.</p></div>
    </div>
    """)

@app.route("/kayit", methods=["GET", "POST"])
def kayit():
    hata = ""

    if request.method == "POST":
        kullanici = request.form.get("kullanici", "").strip()
        sifre = request.form.get("sifre", "")

        if len(kullanici) < 3 or len(sifre) < 8:
            hata = "Kullanıcı adı en az 3, şifre en az 8 karakter olmalı."
        else:
            con = db()
            try:
                con.execute(
                    "INSERT INTO kullanicilar (kullanici_adi,sifre) VALUES (?,?)",
                    (kullanici, generate_password_hash(sifre))
                )
                con.commit()
                con.close()
                return redirect("/giris")
            except sqlite3.IntegrityError:
                hata = "Bu kullanıcı adı zaten kayıtlı."
                con.close()

    return sayfa("Kayıt Ol", """
    <div class="form">
      <h1>Hesap Oluştur</h1>
      <p>LEARNOVA ailesine katıl!</p>
      <p class="message">{{ hata }}</p>
      <form method="POST">
        <input name="kullanici" placeholder="Kullanıcı adı" minlength="3" required>
        <input name="sifre" type="password" placeholder="Şifre" minlength="8" required>
        <button class="btn">Kayıt Ol</button>
      </form>
      <p>Zaten hesabın var mı? <a href="/giris">Giriş Yap</a></p>
    </div>
    """).replace("{{ hata }}", hata)

@app.route("/giris", methods=["GET", "POST"])
def giris():
    hata = ""

    if request.method == "POST":
        kullanici = request.form.get("kullanici", "").strip()
        sifre = request.form.get("sifre", "")

        con = db()
        sonuc = con.execute(
            "SELECT * FROM kullanicilar WHERE kullanici_adi=?",
            (kullanici,)
        ).fetchone()
        con.close()

        if sonuc and check_password_hash(sonuc["sifre"], sifre):
            session.clear()
            session["kullanici"] = kullanici
            return redirect("/panel")
        else:
            hata = "Kullanıcı adı veya şifre hatalı."

    return sayfa("Giriş Yap", """
    <div class="form">
      <h1>Tekrar Hoş Geldin!</h1>
      <p>Hesabına giriş yap.</p>
      <p class="message">{{ hata }}</p>
      <form method="POST">
        <input name="kullanici" placeholder="Kullanıcı adı" required>
        <input name="sifre" type="password" placeholder="Şifre" required>
        <button class="btn">Giriş Yap</button>
      </form>
      <p>Hesabın yok mu? <a href="/kayit">Kayıt Ol</a></p>
    </div>
    """).replace("{{ hata }}", hata)

@app.route("/panel")
def panel():
    if "kullanici" not in session:
        return redirect("/giris")

    con = db()
    dersler = con.execute(
        "SELECT * FROM egitimlerim WHERE kullanici=?",
        (session["kullanici"],)
    ).fetchall()
    con.close()

    toplam = len(dersler)
    biten = sum(d["tamamlandi"] for d in dersler)

    return sayfa("Öğrenci Paneli", """
    <h1>Öğrenci Panelim</h1>
    <p>Hoş geldin, {{ kullanici }}! Öğrenmeye devam et.</p>

    <div class="cards">
      <div class="card"><h3>📚 Eğitimlerim</h3><h2>{{ toplam }}</h2></div>
      <div class="card"><h3>🏆 Tamamlanan</h3><h2>{{ biten }}</h2></div>
    </div>

    <h2>Katıldığım Eğitimler</h2>
    {% if dersler %}
      <div class="cards">
      {% for d in dersler %}
        <div class="card">
          <h3>{{ d['ders'] }}</h3>
          {% if d['tamamlandi'] %}
            <p>✓ Tamamlandı</p>
          {% else %}
            <p>Devam ediyor</p>
            <a class="btn" href="/tamamla/{{ d['id'] }}">Tamamla</a>
          {% endif %}
        </div>
      {% endfor %}
      </div>
    {% else %}
      <p>Henüz bir eğitime katılmadın.</p>
    {% endif %}
    <a class="btn" href="/katalog">Eğitimleri Keşfet</a>
    """, kullanici=session["kullanici"], toplam=toplam,
    biten=biten, dersler=dersler)

@app.route("/katalog")
def katalog():
    if "kullanici" not in session:
        return redirect("/giris")

    return sayfa("Eğitim Kataloğu", """
    <h1>Eğitim Kataloğu</h1>
    <p>Kendine uygun bir eğitim seç.</p>
    <div class="cards">
    {% for kod, d in egitimler.items() %}
      <div class="card">
        <h3>{{ d[0] }}</h3>
        <p>{{ d[1] }}</p>
        <p>{{ d[2] }}</p>
        <a class="btn" href="/katil/{{ kod }}">Eğitime Katıl</a>
      </div>
    {% endfor %}
    </div>
    """, egitimler=egitimler)

@app.route("/katil/<kod>")
def katil(kod):
    if "kullanici" not in session:
        return redirect("/giris")
    if kod not in egitimler:
        return "Eğitim bulunamadı.", 404

    con = db()
    con.execute(
        "INSERT OR IGNORE INTO egitimlerim (kullanici,ders) VALUES (?,?)",
        (session["kullanici"], egitimler[kod][0])
    )
    con.commit()
    con.close()
    return redirect("/panel")

@app.route("/tamamla/<int:ders_id>")
def tamamla(ders_id):
    if "kullanici" not in session:
        return redirect("/giris")

    con = db()
    con.execute(
        "UPDATE egitimlerim SET tamamlandi=1 WHERE id=? AND kullanici=?",
        (ders_id, session["kullanici"])
    )
    con.commit()
    con.close()
    return redirect("/panel")

@app.route("/profil")
def profil():
    if "kullanici" not in session:
        return redirect("/giris")

    return sayfa("Profilim", """
    <h1>Kişisel Profilim</h1>
    <div class="card">
      <h3>👤 Kullanıcı Bilgileri</h3>
      <p>Kullanıcı adı: {{ kullanici }}</p>
      <p>Platform: LEARNOVA</p>
      <p>Üyelik durumu: Aktif</p>
    </div>
    <a class="btn" href="/panel">Panele Dön</a>
    """, kullanici=session["kullanici"])

@app.route("/cikis")
def cikis():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    kurulum()
    app.run(debug=True)