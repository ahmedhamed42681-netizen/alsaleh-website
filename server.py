from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
import sqlite3
import secrets

TOKEN = secrets.token_urlsafe(16)
DB = sqlite3.connect("saleh.db", check_same_thread=False)

DB.execute("""
CREATE TABLE IF NOT EXISTS visits (
    name TEXT, time TEXT
)
""")

DB.execute("""
CREATE TABLE IF NOT EXISTS products (
    name TEXT PRIMARY KEY, price TEXT
)
""")

products = [
    "Rose Gold Matte Blusher RG-467",
    "Hush White Pearl Spray Deo 150 ML",
    "Hush Cloud Kiss Body Milk 300 ML",
    "Last Look Lip Gloss Jelly WoW 2005"
]

for name in products:
    DB.execute(
        "INSERT OR IGNORE INTO products VALUES (?, ?)",
        (name, "")
    )

DB.commit()

def cairo_time():
    try:
        return datetime.now(ZoneInfo("Africa/Cairo")).strftime(
            "%d/%m/%Y - %I:%M %p"
        )
    except Exception:
        return datetime.now().strftime("%d/%m/%Y - %H:%M")

PAGE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>شركة الصالح</title>
<style>
body {
    font-family: Tahoma, Arial;
    background: #f7eef2;
    color: #402631;
    margin: 0;
}
main {
    max-width: 750px;
    margin: 25px auto;
    background: white;
    border-radius: 20px;
    overflow: hidden;
}
header {
    background: #65394b;
    color: white;
    padding: 22px;
}
section, form {
    padding: 16px;
}
input, button {
    padding: 12px;
    border-radius: 10px;
    font-size: 16px;
}
input {
    border: 1px solid #cbb4bf;
    max-width: 90%;
}
button {
    background: #65394b;
    color: white;
    border: 0;
    cursor: pointer;
}
#messages {
    height: 45vh;
    overflow: auto;
    padding: 18px;
}
.msg {
    background: #f2e3ea;
    padding: 12px;
    border-radius: 12px;
    margin: 8px 0;
    white-space: pre-wrap;
}
.user {
    background: #65394b;
    color: white;
}
</style>
<main>
<header>
<h2 id="title">شركة الصالح لمستحضرات التجميل والمكياج</h2>
<button onclick="language('ar')">العربية</button>
<button onclick="language('en')">English</button>
</header>

<section id="login">
<h3 id="welcome">أهلاً بيك</h3>
<p id="notice">سيتم تسجيل اسمك ووقت دخولك لإدارة الشركة.</p>
<input id="name" placeholder="اسمك">
<button id="start" onclick="enter()">ابدأ الشات</button>
</section>

<section id="chat" hidden>
<div id="messages"></div>
<form onsubmit="ask(event)">
<input id="question" placeholder="اكتب سؤالك">
<button id="send">إرسال</button>
</form>
</section>
</main>

<script>
let lang = "ar";
let visitor = "";
const el = id => document.getElementById(id);

function language(l) {
    lang = l;
    document.documentElement.dir = l === "ar" ? "rtl" : "ltr";
    el("title").textContent = l === "ar"
      ? "شركة الصالح لمستحضرات التجميل والمكياج"
      : "Al Saleh Cosmetics and Makeup";
    el("welcome").textContent = l === "ar" ? "أهلاً بيك" : "Welcome";
    el("notice").textContent = l === "ar"
      ? "سيتم تسجيل اسمك ووقت دخولك لإدارة الشركة."
      : "Your name and entry time will be recorded.";
    el("name").placeholder = l === "ar" ? "اسمك" : "Your name";
    el("start").textContent = l === "ar" ? "ابدأ الشات" : "Start chat";
    el("question").placeholder = l === "ar" ? "اكتب سؤالك" : "Your question";
    el("send").textContent = l === "ar" ? "إرسال" : "Send";
}

function msg(t, user=false) {
    const d = document.createElement("div");
    d.className = user ? "msg user" : "msg";
    d.textContent = t;
    el("messages").appendChild(d);
    el("messages").scrollTop = el("messages").scrollHeight;
}

async function enter() {
    visitor = el("name").value.trim();
    if (!visitor) return;
    const r = await fetch("/visit", {
        method: "POST",
        body: new URLSearchParams({name: visitor})
    });
    if (!r.ok) {
        alert("تعذر تسجيل الدخول");
        return;
    }
    el("login").hidden = true;
    el("chat").hidden = false;
    msg(lang === "ar" ? "أهلاً بيك يا " + visitor
                      : "Hello " + visitor);
}

async function ask(e) {
    e.preventDefault();
    let q = el("question").value.trim().toLowerCase();
    if (!q) return;
    msg(q, true);
    el("question").value = "";
    q = q.replace(/[أإآ]/g, "ا");

    const ar = lang === "ar";

    if (/شكر|تسلم|متشكر|thank/.test(q)) {
        msg(ar ? "عفوًا، شركة الصالح في خدمتك في أي وقت."
               : "You're welcome. Al Saleh is here to help anytime.");
    } else if (/اخد معاد|اخذ معاد|موعد|حجز|احجز|appointment|book|تواصل|رقم|phone|contact/.test(q)) {
        msg(ar ? "لحجز موعد أو التواصل اتصل على 01281840414"
               : "Call 01281840414 to contact us or book an appointment.");
    } else if (/وظيف|توظيف|فرص عمل|hiring|job/.test(q)) {
        msg(ar ? "الشركة لا تحتاج إلى موظفين حاليًا."
               : "We are not hiring currently.");
    } else if (/مواعيد|دوام|ساعات|تفتح|بتفتح|hours|open|closing/.test(q)) {
        msg(ar ? "مواعيد العمل من 9 صباحًا إلى 9 مساءً."
               : "Working hours are 9 AM to 9 PM.");
    } else if (/مدير|manager/.test(q)) {
        msg(ar ? "مدير الشركة أ/ صالح السيد."
               : "The manager is Saleh El Sayed.");
    } else if (/صاحب|مالك|owner/.test(q)) {
        msg(ar ? "صاحب الشركة أ/ أحمد سعيد."
               : "The owner is Ahmed Saeed.");
    } else if (/منتج|منتجات|سعر|اسعار|صور|product|price|hush|rose gold|last look/.test(q)) {
        const r = await fetch("/products");
        const items = await r.json();
        for (const item of items) {
            msg(item[0] + "\\n" +
                (ar ? "السعر: " : "Price: ") +
                (item[1] || (ar ? "غير محدد" : "Not set")));
        }
    } else if (/توكيل|مكياج|brand|makeup/.test(q)) {
        msg("BB Rose, might cinema, MN, Sandra, Rose Gold, CoCo Wax, Snour");
    } else {
        msg(ar ? "المعلومة غير متوفرة في بيانات الشركة."
               : "That information is not available.");
    }
}
</script>
</html>
"""

class Server(BaseHTTPRequestHandler):
    def reply(self, content, kind="text/html; charset=utf-8"):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(content.encode("utf-8"))

    def do_GET(self):
        if self.path == "/":
            self.reply(PAGE)

        elif self.path == "/products":
            import json
            rows = DB.execute(
                "SELECT name, price FROM products"
            ).fetchall()
            self.reply(json.dumps(rows), "application/json")

        elif self.path == "/admin":
            self.reply("""
            <html lang="ar" dir="rtl">
            <meta charset="utf-8">
            <h2>لوحة الإدارة</h2>
            <form method="post" action="/admin">
            <input name="token" type="password"
                   placeholder="رمز الإدارة" required>
            <button>دخول</button>
            </form>
            </html>
            """)

        else:
            self.send_error(404)

    def do_POST(self):
        size = int(self.headers.get("Content-Length", "0"))
        if size > 4096:
            self.send_error(400)
            return

        data = parse_qs(self.rfile.read(size).decode())

        if self.path == "/visit":
            name = data.get("name", [""])[0].strip()[:80]
            if not name:
                self.send_error(400)
                return
            DB.execute(
                "INSERT INTO visits VALUES (?, ?)",
                (name, cairo_time())
            )
            DB.commit()
            self.reply("OK", "text/plain")

        elif self.path == "/admin":
            token = data.get("token", [""])[0]
            if not secrets.compare_digest(token, TOKEN):
                self.send_error(403)
                return

            if "product" in data:
                product = data["product"][0]
                price = data.get("price", [""])[0][:40]
                DB.execute(
                    "UPDATE products SET price=? WHERE name=?",
                    (price, product)
                )
                DB.commit()

            html = """
            <html lang="ar" dir="rtl">
            <meta charset="utf-8">
            <body style="font-family:Tahoma;padding:25px">
            <h1>لوحة شركة الصالح</h1>
            <h2>الزيارات</h2>
            """

            for name, time in DB.execute(
                "SELECT name, time FROM visits ORDER BY rowid DESC"
            ):
                html += f"<p>{escape(name)} — {escape(time)}</p>"

            html += "<h2>تعديل أسعار المنتجات</h2>"

            for name, price in DB.execute(
                "SELECT name, price FROM products"
            ):
                html += f"""
                <form method="post" action="/admin">
                <p>{escape(name)}</p>
                <input type="hidden" name="token" value="{TOKEN}">
                <input type="hidden" name="product"
                       value="{escape(name, quote=True)}">
                <input name="price" placeholder="السعر بالجنيه"
                       value="{escape(price, quote=True)}">
                <button>حفظ السعر</button>
                </form>
                """

            html += '<p><a href="/">العودة للشات</a></p></body></html>'
            self.reply(html)

        else:
            self.send_error(404)

    def log_message(self, format, *args):
        pass

print("افتح الموقع: http://localhost:8000")
print("لوحة الإدارة: http://localhost:8000/admin")
print("رمز الإدارة:", TOKEN)

HTTPServer(("127.0.0.1", 8000), Server).serve_forever()