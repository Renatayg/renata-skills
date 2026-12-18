#!/usr/bin/env python3
"""PathSwitch local-first helper server (macOS / Windows / Linux).

Serves index.html on 127.0.0.1:18421 and exposes:
- GET  /api/health   : service status, host OS, and anydoc CLI availability
- GET  /api/mounts   : auto-detected SMB/AFP mounts on macOS
- POST /api/open     : open converted local or network paths in native file manager
- POST /api/convert  : convert local file or uploaded file to Markdown via @firecrawl/anydoc
- POST /api/save-md  : save converted Markdown next to the original local file
"""
import base64
import http.server
import json
import os
import platform
import re
import shutil
import socketserver
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

HOST = "127.0.0.1"
PORT = 18421
BASE_DIR = Path(__file__).resolve().parent

SUPPORTED_DOC_EXTS = {
    ".doc", ".docx", ".docm", ".odt", ".rtf", ".epub", ".pdf",
    ".ppt", ".pps", ".pot", ".pptx", ".pptm", ".ppsx", ".ppsm", ".odp",
    ".xls", ".xlsx", ".xlsm", ".xlsb", ".ods", ".csv",
}


def current_os() -> str:
    sys_name = platform.system().lower()
    if sys_name == "darwin":
        return "mac"
    if sys_name == "windows":
        return "win"
    return "linux"


def build_env() -> dict:
    """Ensure Homebrew / usr/local Node paths are present when launched from .app."""
    env = os.environ.copy()
    extra = ["/opt/homebrew/bin", "/usr/local/bin", os.path.expanduser("~/.nvm/current/bin")]
    cur_path = env.get("PATH", "")
    parts = [p for p in cur_path.split(os.pathsep) if p]
    for p in extra:
        if p not in parts and os.path.isdir(p):
            parts.insert(0, p)
    env["PATH"] = os.pathsep.join(parts)
    return env


def find_npx():
    env = build_env()
    return shutil.which("npx", path=env.get("PATH"))


def get_mounted_shares():
    """Detect mounted SMB/AFP network shares on macOS via `mount`."""
    if current_os() != "mac":
        return []
    mounts = []
    try:
        out = subprocess.check_output(["mount"], text=True, stderr=subprocess.DEVNULL)
        for line in out.splitlines():
            m = re.match(r"^//(.+?)\s+on\s+(/Volumes/.+?)\s+\((smbfs|afpfs)\b", line)
            if not m:
                continue
            remote_raw, mount_point, _fstype = m.group(1), m.group(2), m.group(3)
            if "@" in remote_raw:
                remote_raw = remote_raw.split("@", 1)[1]
            decoded = urllib.parse.unquote(remote_raw).strip("/")
            win_unc = "\\\\" + decoded.replace("/", "\\")
            mounts.append({
                "win": win_unc,
                "mac": mount_point,
                "note": "自动识别 SMB",
                "enabled": True,
                "auto": True,
            })
    except Exception:
        pass
    return mounts


def run_anydoc(file_path: str, use_ocr: bool = False):
    npx_bin = find_npx()
    if not npx_bin:
        return {
            "ok": False,
            "status": 500,
            "error": "未找到 npx（需要 Node 20+），请先安装 Node.js",
            "errorEn": "npx not found (Node 20+ required). Please install Node.js.",
        }

    cmd = [npx_bin, "-y", "@firecrawl/anydoc", file_path]
    if use_ocr:
        cmd.extend(["--ocr", "hosted"])

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            env=build_env(),
            timeout=180,
        )
    except subprocess.TimeoutExpired:
        return {
            "ok": False,
            "status": 504,
            "error": "转换超时（超过 180 秒），请稍后重试或检查文件大小",
            "errorEn": "Conversion timed out (>180s). Please try again.",
        }
    except Exception as e:
        return {
            "ok": False,
            "status": 500,
            "error": f"调用 anydoc 失败：{e}",
            "errorEn": f"Failed to run anydoc: {e}",
        }

    if proc.returncode == 0:
        md = proc.stdout or ""
        return {
            "ok": True,
            "status": 200,
            "markdown": md,
            "charCount": len(md),
        }
    if proc.returncode == 3:
        return {
            "ok": False,
            "status": 422,
            "needsOcr": True,
            "error": "检测到扫描件或纯图片 PDF，需要启用 OCR 才能提取文字",
            "errorEn": "Scanned or image-only PDF detected. Enable hosted OCR to extract text.",
        }

    err_msg = (proc.stderr or proc.stdout or "").strip()
    return {
        "ok": False,
        "status": 400,
        "error": err_msg or f"转换失败（退出码 {proc.returncode}）",
        "errorEn": err_msg or f"Conversion failed (exit code {proc.returncode})",
    }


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

    def _read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        if self.path == "/api/health":
            self._send_json(200, {
                "ok": True,
                "os": current_os(),
                "anydoc": find_npx() is not None,
            })
            return
        if self.path == "/api/mounts":
            self._send_json(200, {"ok": True, "mounts": get_mounted_shares()})
            return
        if self.path == "/" or self.path.startswith("/?"):
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        if self.path == "/api/open":
            self._handle_open()
            return
        if self.path == "/api/convert":
            self._handle_convert()
            return
        if self.path == "/api/save-md":
            self._handle_save_md()
            return
        self._send_json(404, {"ok": False, "error": "Not found"})

    def _handle_open(self):
        try:
            data = self._read_json()
            target = str(data.get("path", "")).strip()
        except Exception:
            self._send_json(400, {"ok": False, "error": "无效的请求数据"})
            return

        if not target:
            self._send_json(400, {"ok": False, "error": "路径不能为空"})
            return

        os_name = current_os()
        lower = target.lower()

        if os_name == "mac":
            if lower.startswith("smb://") or lower.startswith("afp://"):
                try:
                    subprocess.Popen(["open", target])
                    self._send_json(200, {"ok": True, "message": "正在访达中连接共享路径..."})
                except Exception as e:
                    self._send_json(500, {"ok": False, "error": f"打开失败：{e}"})
                return

            expanded = os.path.expanduser(target)
            fallback = None
            if not os.path.exists(expanded):
                # The converted path may point to a slightly different folder name
                # (e.g. renamed event folder). Open the nearest existing parent so
                # the user still lands in the right place instead of a dead error.
                cur = os.path.dirname(expanded.rstrip("/")) or "/"
                while cur and cur != "/" and not os.path.isdir(cur):
                    parent = os.path.dirname(cur)
                    if parent == cur:
                        break
                    cur = parent
                if cur and cur != "/" and os.path.isdir(cur):
                    fallback = cur
                else:
                    self._send_json(404, {"ok": False, "error": "路径不存在，请检查路径或确认共享盘已挂载"})
                    return
            to_open = fallback if fallback else expanded
            try:
                subprocess.Popen(["open", to_open])
                if fallback:
                    self._send_json(200, {
                        "ok": True,
                        "fallback": fallback,
                        "message": f"目标路径不存在，已打开最近的上级目录：{fallback}",
                    })
                else:
                    self._send_json(200, {"ok": True, "message": "已在本地打开"})
            except Exception as e:
                self._send_json(500, {"ok": False, "error": f"打开失败：{e}"})
            return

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

        expanded = os.path.expanduser(target)
        if not os.path.exists(expanded):
            self._send_json(404, {"ok": False, "error": "路径不存在"})
            return
        try:
            subprocess.Popen(["xdg-open", expanded])
            self._send_json(200, {"ok": True, "message": "已在本地打开"})
        except Exception as e:
            self._send_json(500, {"ok": False, "error": f"打开失败：{e}"})

    def _handle_convert(self):
        try:
            data = self._read_json()
        except Exception:
            self._send_json(400, {"ok": False, "error": "无效的请求数据", "errorEn": "Invalid request payload"})
            return

        use_ocr = bool(data.get("ocr", False))
        local_path = str(data.get("path", "")).strip()
        file_name = str(data.get("fileName", "")).strip()
        file_b64 = data.get("fileBase64")

        # Mode A: Convert by local path
        if local_path:
            if (local_path.startswith('"') and local_path.endswith('"')) or (
                local_path.startswith("'") and local_path.endswith("'")
            ):
                local_path = local_path[1:-1].strip()
            expanded = os.path.expanduser(local_path)
            if not os.path.isfile(expanded):
                self._send_json(404, {
                    "ok": False,
                    "error": "文件不存在或不是有效文件，请检查路径",
                    "errorEn": "File not found or invalid path.",
                })
                return
            result = run_anydoc(expanded, use_ocr=use_ocr)
            status = result.pop("status", 200)
            result["fileName"] = os.path.basename(expanded)
            result["sourcePath"] = expanded
            self._send_json(status, result)
            return

        # Mode B: Convert uploaded file (base64)
        if file_b64 and file_name:
            safe_name = os.path.basename(file_name)
            suffix = Path(safe_name).suffix or ".bin"
            tmp_path = None
            try:
                raw_bytes = base64.b64decode(file_b64)
                with tempfile.NamedTemporaryFile(prefix="pathswitch_", suffix=suffix, delete=False) as tf:
                    tf.write(raw_bytes)
                    tmp_path = tf.name
                result = run_anydoc(tmp_path, use_ocr=use_ocr)
                status = result.pop("status", 200)
                result["fileName"] = safe_name
                result["sourcePath"] = ""
                self._send_json(status, result)
            except Exception as e:
                self._send_json(400, {
                    "ok": False,
                    "error": f"解析上传文件失败：{e}",
                    "errorEn": f"Failed to decode uploaded file: {e}",
                })
            finally:
                if tmp_path and os.path.exists(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except OSError:
                        pass
            return

        self._send_json(400, {
            "ok": False,
            "error": "请提供本地文件路径或上传文件",
            "errorEn": "Please provide a local file path or upload a file.",
        })

    def _handle_save_md(self):
        try:
            data = self._read_json()
            source_path = str(data.get("sourcePath", "")).strip()
            markdown = str(data.get("markdown", ""))
        except Exception:
            self._send_json(400, {"ok": False, "error": "无效的请求数据", "errorEn": "Invalid request payload"})
            return

        if not source_path:
            self._send_json(400, {
                "ok": False,
                "error": "无原文件路径，请使用浏览器下载 .md 文件",
                "errorEn": "No original file path. Please use browser download instead.",
            })
            return

        src = Path(os.path.expanduser(source_path))
        if not src.parent.exists():
            self._send_json(404, {
                "ok": False,
                "error": "原目录不存在",
                "errorEn": "Original directory does not exist.",
            })
            return

        out_path = src.with_suffix(".md")
        try:
            out_path.write_text(markdown, encoding="utf-8")
            self._send_json(200, {
                "ok": True,
                "savedPath": str(out_path),
                "message": f"已保存到 {out_path.name}",
                "messageEn": f"Saved to {out_path.name}",
            })
        except Exception as e:
            self._send_json(500, {
                "ok": False,
                "error": f"保存失败：{e}",
                "errorEn": f"Save failed: {e}",
            })


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    try:
        with ReusableTCPServer((HOST, PORT), PathSwitchHandler) as httpd:
            httpd.serve_forever()
    except OSError:
        sys.exit(0)


if __name__ == "__main__":
    main()
