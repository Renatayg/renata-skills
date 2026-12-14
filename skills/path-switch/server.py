#!/usr/bin/env python3
"""PathSwitch local-first helper server (macOS / Windows / Linux).

Serves index.html on 127.0.0.1:18421 and exposes POST /api/open to open
converted local or network paths in the native file manager.
"""
import http.server
import json
import os
import platform
import socketserver
import subprocess
import sys
from pathlib import Path

HOST = "127.0.0.1"
PORT = 18421
BASE_DIR = Path(__file__).resolve().parent


def current_os() -> str:
    sys_name = platform.system().lower()
    if sys_name == "darwin":
        return "mac"
    if sys_name == "windows":
        return "win"
    return "linux"


class PathSwitchHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def log_message(self, format, *args):
        pass

    def _send_json(self, status_code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/health":
            self._send_json(200, {"ok": True, "os": current_os()})
            return
        if self.path == "/" or self.path.startswith("/?"):
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        if self.path != "/api/open":
            self._send_json(404, {"ok": False, "error": "Not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            data = json.loads(raw.decode("utf-8"))
            target = str(data.get("path", "")).strip()
        except Exception:
            self._send_json(400, {"ok": False, "error": "无效的请求数据"})
            return

        if not target:
            self._send_json(400, {"ok": False, "error": "路径不能为空"})
            return

        os_name = current_os()
        lower = target.lower()

        # macOS
        if os_name == "mac":
            if lower.startswith("smb://") or lower.startswith("afp://"):
                try:
                    subprocess.Popen(["open", target])
                    self._send_json(200, {"ok": True, "message": "正在访达中连接共享路径..."})
                except Exception as e:
                    self._send_json(500, {"ok": False, "error": f"打开失败：{e}"})
                return

            expanded = os.path.expanduser(target)
            if not os.path.exists(expanded):
                self._send_json(404, {"ok": False, "error": "路径不存在，请检查路径或确认共享盘已挂载"})
                return
            try:
                subprocess.Popen(["open", expanded])
                self._send_json(200, {"ok": True, "message": "已在本地打开"})
            except Exception as e:
                self._send_json(500, {"ok": False, "error": f"打开失败：{e}"})
            return

        # Windows
        if os_name == "win":
            if not target.startswith("\\\\") and not os.path.exists(target):
                self._send_json(404, {"ok": False, "error": "路径不存在，请检查路径或映射盘符"})
                return
            try:
                os.startfile(target)  # type: ignore[attr-defined]
                self._send_json(200, {"ok": True, "message": "已在资源管理器中打开"})
            except Exception as e:
                self._send_json(500, {"ok": False, "error": f"打开失败：{e}"})
            return

        # Linux
        expanded = os.path.expanduser(target)
        if not os.path.exists(expanded):
            self._send_json(404, {"ok": False, "error": "路径不存在"})
            return
        try:
            subprocess.Popen(["xdg-open", expanded])
            self._send_json(200, {"ok": True, "message": "已在本地打开"})
        except Exception as e:
            self._send_json(500, {"ok": False, "error": f"打开失败：{e}"})


class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True


def main():
    try:
        with ReusableTCPServer((HOST, PORT), PathSwitchHandler) as httpd:
            httpd.serve_forever()
    except OSError:
        sys.exit(0)


if __name__ == "__main__":
    main()
