# Path Switch

**Local-First Windows ↔ Mac 路径一键互转 & 文档转 Markdown 工具**

A lightweight, local-first utility for converting file and network share paths between Windows and macOS, opening local paths natively, and converting office documents & PDFs to Markdown via `@firecrawl/anydoc` — with a translucent Apple-style UI and bilingual (ZH/EN) support.

## 核心特性 / Features

- **路径一键互转**：自动区分 Windows（`\`、盘符、`\\server\share`）与 macOS（`/`、`smb://`、`/Volumes/`），支持自动识别 macOS 已挂载 SMB 共享、自定义前缀映射表（JSON 导出/导入）与多行批量转换。
- **文档一键转 Markdown（`anydoc`）**：
  - 支持 `.pdf`、`.docx` / `.doc`、`.pptx` / `.ppt`、`.xlsx` / `.xls`、`.csv`、`.epub`、`.rtf`、`.odt` / `.ods` / `.odp` 等格式；
  - 支持**拖拽上传**、**粘贴本地/共享盘路径**，以及在路径转换结果旁点击 **「✦ 转 MD」** 直接联动转换；
  - 支持源码 / 渲染预览切换、一键复制全文、直接保存到原文件同目录 `.md`、下载 `.md`；
  - 遇到纯扫描件 PDF（退出码 3）自动提示一键启用 `--ocr hosted` 重试。
- **Apple Design UI & 中英文切换**：半透明毛玻璃层次、浅色/深色模式自适应、顶部一键切换 `中 / EN`。
- **一键本地打开**：桌面 App / 本地服务模式下，直接调用 macOS 访达（`open`）或 Windows 资源管理器（`os.startfile`）打开路径；目标目录名不完全匹配时自动回退到最近存在的上级目录并提示。
- **本地服务常驻自愈（v2.1）**：macOS 首次启动自动安装 LaunchAgent（`com.local.pathswitch.server`），登录自启、崩溃自动重启；服务掉线时前端每 15 秒复查并把徽章复位为「纯本地运行」，不再出现状态误导。

## 使用方式 / Usage

### 方式 1：纯浏览器离线使用（仅路径转换与复制）
直接双击打开 `index.html` 即可在任何现代浏览器中离线使用。

### 方式 2：桌面模式（支持本地打开 + 文档转 Markdown）
需要本机已安装 Python 3（macOS 自带）；文档转 Markdown 功能需要 Node 20+（自动调用 `npx -y @firecrawl/anydoc`）：

- **macOS**：双击 `start-mac.command`，或运行 `./build-mac-app.sh` 在桌面生成独立的 `PathSwitch.app`。
- **Windows**：双击 `start-win.bat`。

> 本地服务仅监听 `127.0.0.1:18421`，不会暴露到局域网。

### 服务常驻与排查（v2.1）

启动脚本会用 `com.local.pathswitch.server.plist.template` 渲染出本机路径的 LaunchAgent，安装到 `~/Library/LaunchAgents/`：`RunAtLoad` 登录自启、`KeepAlive` 仅在崩溃时重启（端口已占用时正常退出，不会重启风暴）。若 launchd 不可用（如受限沙箱），则回退为 `nohup` 直接启动，两种方式都会把日志写到 `~/.pathswitch-server.log`。

```bash
curl http://127.0.0.1:18421/api/health   # 健康检查
cat ~/.pathswitch-server.log             # 服务日志
# 停用登录项
launchctl bootout gui/$(id -u)/com.local.pathswitch.server
```

若弹出「本地服务未启动，请双击桌面 PathSwitch.app 后重试」，双击一次 APP（或 `start-mac.command`）即可自愈，再刷新页面。完整改动见 [changes.md](changes.md)。

### macOS 首次打开未签名 App 提示说明
如果将打包好的 `PathSwitch.app` 分享给其他 Mac 用户，首次打开时 macOS Gatekeeper 可能会提示「无法验证开发者」。右键点击 `PathSwitch.app` → 选择「打开」，或在终端运行：

```bash
xattr -cr ~/Desktop/PathSwitch.app
```

## License

MIT
