import hashlib
import html
import os
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

FORTUNES = [
    ("大吉", "云开见日，万事顺遂", "想做的事今天就迈出第一步，好运正在路上。"),
    ("大吉", "春风得意，喜气盈门", "适合主动联系重要的人，会有意外惊喜。"),
    ("中吉", "稳中向好，渐入佳境", "按计划推进，不必着急，收获在后半程。"),
    ("中吉", "贵人相助，事半功倍", "开口求助并不丢人，今天适合合作。"),
    ("小吉", "小有收获，心情明朗", "留意身边的小确幸，适合整理和复盘。"),
    ("小吉", "柳暗花明，峰回路转", "卡住的问题换个角度，就会看到出口。"),
    ("平", "风平浪静，守成为上", "不求大起大落，把日常小事做好就是赢。"),
    ("平", "蓄势待发，静候时机", "今天适合学习和储备，明天自有回响。"),
    ("小凶", "宜缓不宜急，谨言慎行", "重要决定先放一放，检查细节再行动。"),
    ("小凶", "小有波折，终能化解", "遇到不顺别硬扛，休息一下再继续。"),
    ("中吉", "心想事成，步步生花", "保持好心情，你的努力会被看见。"),
    ("小吉", "好事将近，耐心等待", "适合许愿和规划，惊喜可能在傍晚。"),
]
COLORS = ["红色", "金色", "绿色", "蓝色", "紫色", "白色", "橙色", "粉色"]
DIRECTIONS = ["东", "南", "西", "北", "东南", "西南", "东北", "西北"]


def daily_fortune(name, day):
    digest = hashlib.sha256((day.isoformat() + "|" + name).encode("utf-8")).hexdigest()
    level, poem, advice = FORTUNES[int(digest[:8], 16) % len(FORTUNES)]
    lucky = int(digest[8:12], 16) % 100
    color = COLORS[int(digest[12:16], 16) % len(COLORS)]
    direction = DIRECTIONS[int(digest[16:20], 16) % len(DIRECTIONS)]
    return level, poem, advice, lucky, color, direction


class Handler(BaseHTTPRequestHandler):
    def send_html(self, body, status=200):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            data = b"ok"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if parsed.path != "/":
            self.send_html("<h1>404</h1>", 404)
            return
        name = parse_qs(parsed.query).get("name", [""])[0].strip()[:30]
        today = datetime.now(timezone(timedelta(hours=8))).date()
        result = ""
        if name:
            level, poem, advice, lucky, color, direction = daily_fortune(name, today)
            result = (
                '<section class="card result">'
                + "<p>" + html.escape(name) + " · " + today.isoformat() + "</p>"
                + '<div class="level">' + level + "</div>"
                + '<p class="poem">' + poem + "</p>"
                + "<p>" + advice + "</p>"
                + '<p class="meta">幸运数字 ' + str(lucky) + " · 幸运色 " + color + " · 吉方 " + direction + "</p>"
                + "<p class='note'>同一昵称同一天结果固定，明天再来抽新签。</p></section>"
            )
        page = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>po3 每日一签</title>
<style>
body{font-family:system-ui,-apple-system,'PingFang SC','Microsoft YaHei',sans-serif;background:#fff7e8;color:#5b2a1a;margin:0;padding:32px 16px;text-align:center}
main{max-width:520px;margin:0 auto}
h1{font-size:40px;margin:8px 0}
.sub{color:#9a6a4f}
.card{background:#fff;border:2px solid #e8b04b;border-radius:20px;padding:24px;margin:24px 0;box-shadow:0 8px 24px rgba(180,110,30,.15)}
input{font-size:18px;padding:12px;border:1px solid #d9b48a;border-radius:12px;width:65%;box-sizing:border-box}
button{font-size:18px;padding:12px 20px;border:0;border-radius:12px;background:#c0392b;color:#fff;cursor:pointer}
.level{font-size:64px;font-weight:800;color:#c0392b;margin:12px 0}
.poem{font-size:22px;font-weight:700}
.meta{color:#9a6a4f}
.note{font-size:14px;color:#b08a6a}
</style>
</head>
<body><main>
<div style="font-size:56px">🧧</div>
<h1>po3 每日一签</h1>
<p class="sub">输入昵称，抽取你今天的签</p>
<form class="card" method="get" action="/">
<input name="name" maxlength="30" placeholder="你的昵称" required value=""" + html.escape(name, quote=True) + """>
<button type="submit">抽签</button>
</form>
""" + result + "</main></body></html>"
        self.send_html(page)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
