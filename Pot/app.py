#!/usr/bin/env python3
import json
import os
import re
import shutil
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote

ERROR = '<p class="error" role="alert">帐号密码错误</p>'
PAYLOAD_DIR = os.environ.get("PAYLOAD_DIR", "/data")
PAYLOAD_NAME = os.path.basename(os.environ.get("PAYLOAD_NAME", "StudentsDataTools"))
DOWNLOAD_NAME = "数据批量上传客户端(Linux端)"
ROBOTS = "User-agent: *\nDisallow: /download\n"
API_PREFIX = "/api"
API_MSG = "请使用客户端访问"

PAGE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>学生数据管理后台</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh; display: flex; align-items: center; justify-content: center;
    font-family: "Microsoft YaHei", "PingFang SC", system-ui, sans-serif;
    background: linear-gradient(135deg, #1e3c72, #2a5298);
  }
  .card {
    width: 340px; padding: 36px 32px; border-radius: 12px; background: #fff;
    box-shadow: 0 12px 40px rgba(0, 0, 0, .3);
  }
  h1 { margin: 0 0 24px; font-size: 21px; color: #1e3c72; text-align: center; }
  .error {
    margin: 0 0 18px; padding: 9px 12px; border-radius: 6px; font-size: 13px;
    color: #b3261e; background: #fdecea; border: 1px solid #f6c4c0;
  }
  label { display: block; margin-bottom: 14px; font-size: 13px; color: #555; }
  input {
    width: 100%; margin-top: 6px; padding: 10px 12px; border: 1px solid #ccd2dd;
    border-radius: 6px; font-size: 14px; outline: none;
  }
  input:focus { border-color: #2a5298; box-shadow: 0 0 0 2px rgba(42, 82, 152, .15); }
  button {
    width: 100%; margin-top: 8px; padding: 11px; border: 0; border-radius: 6px;
    font-size: 15px; letter-spacing: 4px; color: #fff; background: #1e3c72; cursor: pointer;
  }
  button:hover { background: #2a5298; }
</style>
</head>
<body>
<main class="card">
  <h1>学生数据管理后台</h1>
  <!--error-->
  <form method="post" action="/login">
    <label>用户名<input name="username" autocomplete="username" required autofocus></label>
    <label>密码<input type="password" name="password" autocomplete="current-password" required></label>
    <button type="submit">登 录</button>
  </form>
</main>
</body>
</html>
"""

DOWNLOAD_PAGE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>数据批量上传客户端下载</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh; display: flex; align-items: center; justify-content: center;
    padding: 24px 16px;
    font-family: "Microsoft YaHei", "PingFang SC", system-ui, sans-serif;
    background: linear-gradient(135deg, #1e3c72, #2a5298);
  }
  .card {
    width: 560px; max-width: 100%; border-radius: 12px; background: #fff;
    box-shadow: 0 12px 40px rgba(0, 0, 0, .3); overflow: hidden;
  }
  .warn {
    padding: 16px 20px; text-align: center; color: #fff; background: #c62828;
    border-bottom: 4px solid #8e1c1c;
  }
  .warn strong {
    display: block; font-size: 19px; letter-spacing: 6px;
  }
  .body { padding: 26px 32px 32px; }
  h1 { margin: 0 0 24px; font-size: 20px; color: #1e3c72; text-align: center; }
  .os { display: flex; gap: 14px; }
  .item {
    flex: 1; padding: 18px 12px 16px; border: 1px solid #dde3ec; border-radius: 10px;
    text-align: center; background: #f7f9fc;
  }
  .item .name { margin-bottom: 12px; font-size: 15px; font-weight: 600; color: #333; }
  .item .ver { display: block; margin-top: 8px; font-size: 11px; color: #9aa3b2; }
  .btn {
    display: block; padding: 9px 0; border-radius: 6px; font-size: 13px; text-decoration: none;
  }
  a.btn { color: #fff; background: #1e3c72; }
  a.btn:hover { background: #2a5298; }
  .todo { color: #9aa3b2; background: #e8ecf3; cursor: not-allowed; }
</style>
</head>
<body>
<main class="card">
  <div class="warn">
    <strong>禁止外传 · 内部使用</strong>
  </div>
  <div class="body">
    <h1>数据批量上传客户端</h1>
    <div class="os">
      <div class="item">
        <div class="name">Windows</div>
        <span class="btn todo">暂未开发</span>
        <span class="ver">Coming soon</span>
      </div>
      <div class="item">
        <div class="name">macOS</div>
        <span class="btn todo">暂未开发</span>
        <span class="ver">Coming soon</span>
      </div>
      <div class="item">
        <div class="name">Linux</div>
        <a class="btn" href="/download/linux">立即下载</a>
        <span class="ver">v1.0</span>
      </div>
    </div>
  </div>
</main>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    server_version = "StudentAdmin/1.0"

    def do_GET(self):
        path = self._path()
        if self._is_api():
            self._api()
        elif path in ("/", "/login", "/index.html"):
            self._send(200, PAGE)
        elif path == "/download":
            print("download page visited", flush=True)
            self._send(200, DOWNLOAD_PAGE)
        elif path == "/download/linux":
            self._send_payload()
        elif path == "/robots.txt":
            self._send(200, ROBOTS, "text/plain; charset=utf-8")
        else:
            self._send(404, "<h1>404 Not Found</h1>")

    def do_POST(self):
        if self._is_api():
            self._api()
            return
        length = int(self.headers.get("Content-Length") or 0)
        form = parse_qs(self.rfile.read(length).decode("utf-8", "replace"))
        print(f"login attempt: {form.get('username', [''])[0]!r} -> rejected", flush=True)
        self._send(200, PAGE.replace("<!--error-->", ERROR))

    def _other_method(self):
        if self._is_api():
            self._api()
        else:
            self.send_error(501, f"Unsupported method ({self.command!r})")

    do_PUT = do_DELETE = do_PATCH = do_OPTIONS = do_HEAD = _other_method

    def _path(self):
        return re.sub(r"/{2,}", "/", self.path.split("?", 1)[0])

    def _is_api(self):
        path = self._path()
        return path == API_PREFIX or path.startswith(API_PREFIX + "/")

    def _api(self):
        print(f"api access: {self.command} {self.path}", flush=True)
        self._send_json({"msg": API_MSG})

    def _send_json(self, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _send_payload(self):
        path = os.path.join(PAYLOAD_DIR, PAYLOAD_NAME)
        try:
            fp = open(path, "rb")
        except OSError:
            self._send(404, "<h1>404 Not Found</h1>")
            return
        with fp:
            print(f"payload download: {path}", flush=True)
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header(
                "Content-Disposition",
                f'attachment; filename="download"; filename*=UTF-8\'\'{quote(DOWNLOAD_NAME)}',
            )
            self.send_header("Content-Length", str(os.fstat(fp.fileno()).st_size))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            shutil.copyfileobj(fp, self.wfile)

    def _send(self, code, body, content_type="text/html; charset=utf-8"):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"listening on 0.0.0.0:{port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
