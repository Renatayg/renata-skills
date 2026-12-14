---
name: path-switch
description: Local-first Windows ↔ macOS path converter with custom prefix mapping and native local folder opening.
---

# PathSwitch Skill

用于在 Windows 与 macOS 之间一键互转本地路径及 NAS/SMB 共享路径，并支持通过本地服务直接调用访达（Finder）或资源管理器（Explorer）打开目标路径。

## 包含文件
- `index.html`：单文件离线前端界面（可直接双击浏览器运行）
- `server.py`：跨平台轻量本地服务（仅监听 `127.0.0.1:18421`）
- `start-mac.command` / `start-win.bat`：双端一键启动脚本
- `build-mac-app.sh`：一键生成 macOS 桌面独立 `PathSwitch.app`

## 使用方式
- **仅转换与复制**：直接打开 `index.html`。
- **支持一键打开本地路径**：macOS 双击 `start-mac.command`（或运行 `./build-mac-app.sh`），Windows 双击 `start-win.bat`。
