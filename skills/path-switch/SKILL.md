---
name: Path Switch
description: Local-first Windows ↔ macOS path converter and document-to-Markdown tool (powered by @firecrawl/anydoc), with custom prefix mapping, auto SMB detection, native folder opening, and ZH/EN UI.
---

# Path Switch

用于在 Windows 与 macOS 之间一键互转本地路径及 NAS/SMB 共享路径，并内置基于 `@firecrawl/anydoc` 的文档转 Markdown 功能，支持通过本地服务直接调用访达（Finder）或资源管理器（Explorer）打开目标路径，以及将 PDF / Word / PPT / Excel / CSV / EPUB / RTF 等文档一键转换为 Markdown。

## 核心能力
- **路径一键互转**：自动识别 Windows 与 macOS 路径，支持自动识别本机已挂载 SMB 共享、自定义前缀映射表、批量转换与本地直接打开。
- **文档一键转 Markdown（anydoc）**：支持拖拽上传文件或粘贴本地/共享盘路径转换；在路径转换结果中识别到文档后缀时自动提供「转 MD」快捷入口；支持源码/预览切换、一键复制、保存到原目录 `.md` 以及扫描件 Hosted OCR 重试。
- **中英文切换 & Apple Design 界面**：支持中/英文实时切换、毛玻璃材质与深浅色模式自适应。

## 包含文件
- `index.html`：单文件前端界面（Apple Design 风格、中英切换）
- `server.py`：跨平台轻量本地服务（仅监听 `127.0.0.1:18421`，提供 `/api/open`、`/api/mounts`、`/api/convert`、`/api/save-md`）
- `start-mac.command` / `start-win.bat`：双端一键启动脚本
- `build-mac-app.sh`：一键生成 macOS 桌面独立 `PathSwitch.app`

## 使用方式
- **仅路径转换与复制**：直接打开 `index.html`。
- **完整模式（本地打开 + 文档转 Markdown）**：macOS 双击 `start-mac.command`（或运行 `./build-mac-app.sh`），Windows 双击 `start-win.bat`（文档转 Markdown 需要本机 Node 20+）。
