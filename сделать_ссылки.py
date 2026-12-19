"""Счётчик переходов «Нет в сети» – собирает страницы-ссылки.

Добавить серию:  python -I сделать_ссылки.py <код> <ссылка_на_серию> [--latest]
  пример: python -I сделать_ссылки.py santa2 https://youtu.be/XXXX --latest
Потом: git add -A && git commit -m "серия <код>" && git push  (сайт обновится через ~1 мин).
Ссылки: myrnyivitalii.github.io/go/<код>/<tt|ig|fb|tg|yt>; без кода (/go/tt) – последняя серия.
Переходы пишутся в Google-таблицу «Нет в сети – счётчик переходов» (личный Google).
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(HERE, "серии.json")
PLATFORMS = {"tt": "tiktok", "ig": "instagram", "fb": "facebook", "tg": "telegram", "yt": "youtube"}
FORM = "https://docs.google.com/forms/d/e/1FAIpQLSe82ZAwIX6QChg-hyfd795e9IkeqDIm2nABz3hvjjwFb1SNCg/formResponse"
F_PLATFORM, F_SERIES = "entry.1915738165", "entry.889258363"

PAGE = """<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Нет в сети – вся серия</title>
<style>body{{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#0d0d0f;color:#eee;font:18px/1.4 system-ui,sans-serif;text-align:center}}a{{color:#ff4d4d}}</style>
</head><body><p>Открываю серию…<br><a id="go" href="{url}">Нажми, если не открылась</a></p>
<script>
(function(){{
  var URL_ = "{url}", P = "{platform}", S = "{series}";
  var test = /[?&]test/.test(location.search);   // ?test – проверка: пишет «…-test», серию не открывает
  if (test) P += "-test";
  var ua = navigator.userAgent || "";
  var bot = navigator.webdriver || /headless|bot|crawl|spider|preview|lighthouse/i.test(ua);  // проверяльщики ссылок не считаем
  if (!/android|iphone|ipad|ipod|mobile/i.test(ua)) P += " (комп)";                       // зрители из TikTok/Instagram – с телефона
  var done = false;
  function go(){{ if (!done && !test) {{ done = true; location.replace(URL_); }} }}
  try {{
    var key = "nvs_" + P + "_" + S, now = Date.now(), last = +localStorage.getItem(key) || 0;
    if (!bot && now - last > 3600000) {{    // один человек – один переход в час
      localStorage.setItem(key, String(now));
      var d = new URLSearchParams(); d.append("{fp}", P); d.append("{fs}", S);
      fetch("{form}", {{method: "POST", mode: "no-cors", body: d, keepalive: true}}).then(go, go);
      setTimeout(go, 1500);
      return;
    }}
  }} catch (e) {{}}
  go();
}})();
</script></body></html>
"""

def write(path, url, platform, series):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(PAGE.format(url=url, platform=platform, series=series, fp=F_PLATFORM, fs=F_SERIES, form=FORM))

def build(cfg):
    latest = cfg["последняя"]
    for code, url in cfg["серии"].items():
        for short, name in PLATFORMS.items():
            write(os.path.join(HERE, code, short, "index.html"), url, name, code)
        write(os.path.join(HERE, code, "index.html"), url, "site", code)
    lu = cfg["серии"][latest]
    for short, name in PLATFORMS.items():
        write(os.path.join(HERE, short, "index.html"), lu, name, latest)
    write(os.path.join(HERE, "index.html"), lu, "site", latest)

if __name__ == "__main__":
    cfg = json.load(open(CFG, encoding="utf-8")) if os.path.exists(CFG) else {"серии": {}, "последняя": None}
    if len(sys.argv) >= 3:
        code, url = sys.argv[1], sys.argv[2]
        cfg["серии"][code] = url
        if "--latest" in sys.argv or not cfg["последняя"]:
            cfg["последняя"] = code
        json.dump(cfg, open(CFG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    build(cfg)
    print("последняя:", cfg["последняя"], "| серии:", ", ".join(cfg["серии"]))
