"""Makes the original Taipei Day Trip pages ready for this site, in original/.

Usage: python -m projects.taipei.build_original PATH_TO/Taipei-Day-Trip--DONE
The layout, the styles and the flow are the original ones. What is changed:
- no real sign-in, no Google sign-in, no password reset and no card fields: a visitor never types anything private
- the last Chinese texts are in English, and the names of stations with spaces work in the search
- the pictures come from Wikimedia Commons, with their author and licence
- nothing is loaded from other sites except those pictures
"""
import pathlib
import re
import shutil
import sys

from PIL import Image

src, out = pathlib.Path(sys.argv[1]) / "static", pathlib.Path(__file__).parent / "original"
shutil.rmtree(out, ignore_errors=True)
(out / "static").mkdir(parents=True)
for part in ("css", "js", "pic"):
    shutil.copytree(src / "css_js_folder" / part, out / "static/css_js_folder" / part)
pic, js, css = (out / "static/css_js_folder" / p for p in ("pic", "js", "css"))
Image.open(pic / "101.png").convert("RGB").save(pic / "101.webp", quality=82)
for f in (pic / "101.png", pic / "test.png", js / "google_login.js", js / "loading_simulator.js"):
    f.unlink()


def change(file, *pairs):
    s = file.read_text()
    for a, b in pairs:
        assert a in s, (file.name, a[:70])
        s = s.replace(a, b)
    file.write_text(s)


SIGN_IN = '''<div hidden class="signin-form-div" id="signin-form-div" style="min-height:0;padding-bottom:22px">
 <p class="form-text">User Sign-in</p>
 <button class="log-img-button" id="log-in-img-button" onclick="cancelFormDisplay()"><img src="/tdt/v1/static/css_js_folder/pic/X.png" alt="Close" /></button>
 <form id="signin-form" action="javascript:void(0);" onsubmit="submitSigninForm()">
  <p class="demo-text">The original had accounts with email and Google sign-in. Here one button signs you in as a demo visitor, so you do not enter any personal data.</p>
  <div class="form-group-last"><button type="submit">Continue as demo visitor</button></div>
  <div hidden class="error-catcher" id="error-catcher"></div>
 </form>
</div>
'''
NOTE = ('<div class="copy-note">The original interface from 2024, in English and with new photos. Demo only: nothing is booked or paid. '
        '<a href="/projects/taipei/">Back to the project page</a></div>')
STYLE = '''<link rel="stylesheet" href="/shared/fonts.css"><style>.copy-note{position:relative;z-index:30;background:#448899;color:#fff;font:500 14px/1.45 Inter,system-ui,sans-serif;padding:10px 20px;text-align:center}.copy-note a{color:#fff;text-decoration:underline;white-space:nowrap}
.nav-bar{position:sticky!important;top:0;z-index:20}.without-nav-bar{margin-top:0!important;padding-top:0!important}.demo-text{font:400 15px/1.5 Inter,system-ui,sans-serif;color:#666;margin:4px 0 14px}
.photo-by{font:400 13px/1.5 Inter,system-ui,sans-serif;color:#666;margin:14px 0}.photo-by a,.foot a{color:inherit;text-decoration:underline}.copy-note a,.photo-by a,.foot a{font-size:inherit!important;font-weight:inherit}.photo-by{padding:0 10px}.tpfield{color:#666;font-size:15px;line-height:38px;background:#f5f5f5}</style>'''

for name in ("index", "attraction", "booking", "history_orders", "thankyou"):
    s = (src / f"{name}.html").read_text()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r'\s*<(?:script|link)[^>]*(?:google_login|loading_simulator|nprogress|tappaysdk)[^>]*>(?:</script>)?', "", s)
    s = re.sub(r"<script>.*?</script>", "", s, flags=re.S)
    # the account forms (up to three, one after the other) become one
    form = re.compile(r'\s*<div hidden class="(?:submit-password-form|signin-form-div|signup-form-div)"')
    overlay = '<div id="overlay" hidden onclick="cancelFormDisplay()"></div>'
    assert overlay in s
    while m := form.search(s):
        depth, start = 0, m.start()
        for t in re.finditer(r"<div\b|</div>", s[start:]):
            depth += 1 if t[0] != "</div>" else -1
            if depth == 0:
                s = s[:start] + s[start + t.end():]
                break
    s = s.replace(overlay, overlay + SIGN_IN)
    s = s.replace("</head>", STYLE + "</head>", 1).replace("<body>", "<body>" + NOTE, 1)
    s = re.sub(r"<title>.*?</title>", "<title>Taipei Day Trip</title>", s)
    s = s.replace("COPYRIGHT © 2024 Taipei-Day-Trip", 'COPYRIGHT © 2024 Taipei-Day-Trip · <a href="/tdt/v1/photos">Photo credits</a>')
    if name == "booking":
        for i, shown in (("card-number", "Test card, already filled in"), ("card-expiration-date", "12 / 34"), ("card-ccv", "123")):
            assert f'id="{i}"></div>' in s
            s = s.replace(f'id="{i}"></div>', f'id="{i}">{shown}</div>')
        for i, shown in (("name", "Demo visitor"), ("email", "demo@example.com"), ("tel", "0900 000 000")):
            s, n = re.subn(rf'(id="book-personal-info-place-{i}"[^>]*?)placeholder="[^"]*"', rf'\1value="{shown}" readonly', s)
            assert n == 1
        s = s.replace('type="button" disabled>', 'type="button">').replace("width: 200px", "width: 220px")
    (out / f"{name}.html").write_text(s)

change(css / "index_style.css", ("https://raw.githubusercontent.com/RaphaFang/taipei-day-trip/main/static/css_js_folder/pic/101.png", "../pic/101.webp"))
change(css / "attraction_style.css", ("https://raw.githubusercontent.com/RaphaFang/Taipei-day-trip--DONE/main/static/css_js_folder/pic/date.png", "../pic/date.png"))
change(js / "index_script.js", ("data-keyword=${data[n]}>", 'data-keyword="${data[n]}">'), ("&keyword=${newKeyword}", "&keyword=${encodeURIComponent(newKeyword)}"),
       ("&keyword=${searchedAttrac}", "&keyword=${encodeURIComponent(searchedAttrac)}"), ("&keyword=${nextKeyword}", "&keyword=${encodeURIComponent(nextKeyword)}"),
       ('alt="Attraction Image"', 'alt="${data[n]["photo"]["alt"]}" loading="lazy"'))
change(js / "attraction_script.js", ("${data[\"category\"]} at ${data[\"mrt\"]}", "${data[\"category\"]}${data[\"mrt\"] ? \" at \" + data[\"mrt\"] : \"\"}"),
       ('    <div class="location-title">Attraction address:</div>', '    <p class="photo-by">${photoBy(data.photo)}</p>\n    <div class="location-title">Attraction address:</div>'),
       ('"use strict";', '''"use strict";
const photoBy = (p) =>
  `${p.note ? p.note + " " : ""}Photo: <a href="${p.page}">${p.author}</a>, ` + (p.licence_url ? `<a href="${p.licence_url}">${p.licence}</a>` : p.licence);'''),
       ('  document.getElementById("date").value = today;', '  document.getElementById("date").value = today;\n  document.getElementById("date").min = today;'))
change(js / "before_booking.js", ('  overlay.hidden = false;', '  overlay.hidden = false;\n  document.getElementById("signin-form-div").hidden = false;'),
       ('alert("Facing error booking this trip, please check the submission formate.");', "alert(result.message);"))
change(js / "history_orders_after.js", ("  target.innerHTML = result.map(", '  if (!Array.isArray(result)) {\n    target.innerHTML = "<p style=\'padding:40px\'>There are no orders yet.</p>";\n    return;\n  }\n  target.innerHTML = result.map('))
change(js / "thankyou.js", ("已完成結帳", "Paid (demo)"), ("尚未付款", "Not paid"), ("景點：", "Attraction: "), ("日期：", "Date: "), ("時間：", "Time: "), ("地點：", "Address: "),
       ("聯絡姓名：", "Name: "), ("連絡信箱：", "Email: "), ("手機號碼：", "Phone: "))
# Payment: the original sent card data to TapPay and got a one-time code back. The demo sends no card data.
s = (js / "booking_payment.js").read_text()
a, b = s.index('document.addEventListener("DOMContentLoaded"'), s.index("async function orderPost")
s = s[:a] + '''document.addEventListener("DOMContentLoaded", function () {
  document.getElementById("submit-button").addEventListener("click", () => orderPost("demo"));
});
''' + s[b:]
(js / "booking_payment.js").write_text(s)
# Sign-in: keep the switch between sign-in and sign-out, drop sign-up and password reset
s = (js / "signin_signout_section_TESTING.js").read_text()
for name in ("submitSignUpForm", "signUpInSwitch", "forgetPassword", "sendVerifyToken", "resetPassword", "cancelFormDisplay", "submitSigninForm"):
    s, n = re.subn(rf"(?:async )?function {name}\(\) \{{.*?\n\}}\n", "", s, flags=re.S)
    assert n == 1, name
s, n = re.subn(r'document\.addEventListener\("DOMContentLoaded", function \(\) \{\n  const urlParams.*?\n\}\);\n', "", s, flags=re.S)
assert n == 1
s += '''
async function submitSigninForm() {
  await tokenPut({});
  await tokenGet("Signed in as demo visitor.");
  setTimeout(cancelFormDisplay, 900);
}

function cancelFormDisplay() {
  document.getElementById("signin-form-div").hidden = true;
  document.getElementById("overlay").hidden = true;
  hideErrorCatcher();
}
'''
s = s.replace('      displayLoginMessage(successMessage);\n', '      if (successMessage) displayLoginMessage(successMessage);\n')
(js / "signin_signout_section_TESTING.js").write_text(s)
for f in js.glob("*.js"):
    t = re.sub(r"^\s*console\.log\(.*?\);\n", "", f.read_text(), flags=re.M)
    t = re.sub(r"^\s*//.*\n", "", t, flags=re.M)
    f.write_text(re.sub(r"[ \t]*//[^\n\"'`]*[\u4e00-\u9fff][^\n]*", "", t))
for f in css.glob("*.css"):
    t = re.sub(r"/\*.*?\*/", "", f.read_text(), flags=re.S)
    f.write_text(re.sub(r'"Noto Sans TC"|Noto Sans TC', "Inter", t))  # the letters that this site has, see site/shared/fonts.css
left = [f"{f.name}: {l.strip()[:80]}" for f in out.rglob("*") if f.suffix in (".html", ".js", ".css") for l in f.read_text().split("\n") if re.search(r"[\u4e00-\u9fff]|https?://(?!commons)", l)]
print("Chinese text or outside links left:", left)
