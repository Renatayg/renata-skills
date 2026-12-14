# PathSwitch

**Local-First Windows ↔ Mac 路径一键互转工具**（支持直接打开本地/共享路径）

A lightweight, zero-dependency, local-first utility for converting file and network share paths between Windows and macOS — with one-click copy and native local folder opening.

## 核心特性 / Features

- **零依赖、纯本地运行（Local-First）**：不联网、无追踪，配置和历史记录保存在浏览器 `localStorage`。
- **自动识别方向**：自动区分 Windows（`\`、盘符、`\\server\share`）与 macOS（`/`、`smb://`、`/Volumes/`），也支持手动切换。
- **自定义前缀映射表**：支持 NAS / 共享盘映射（如 `Z:\` ↔ `/Volumes/Share`），按最长前缀优先匹配，支持 JSON 导出/导入以便团队共享。
- **实用输入清理 & 批量转换**：自动去除 Windows 右键复制自带的首尾引号、还原 Mac 终端空格转义（`\ `）、解码 `%20` 与 `file://`，支持多行批量转换。
- **一键本地打开**：在桌面 App / 本地服务模式下，支持直接调用 macOS 访达（`open`）或 Windows 资源管理器（`os.startfile`）打开转换后的路径。

## 使用方式 / Usage

### 方式 1：纯浏览器离线使用（仅转换与复制）
直接双击打开 `index.html` 即可在任何现代浏览器中离线使用。

### 方式 2：桌面模式（支持一键直接打开本地路径）
需要本机已安装 Python 3（macOS 自带）：

- **macOS**：双击 `start-mac.command`，或运行 `./build-mac-app.sh` 在桌面生成独立的 `PathSwitch.app`。
- **Windows**：双击 `start-win.bat`。

> 本地服务仅监听 `127.0.0.1:18421`，不会暴露到局域网。

### macOS 首次打开未签名 App 提示说明
如果将打包好的 `PathSwitch.app` 分享给其他 Mac 用户，首次打开时 macOS Gatekeeper 可能会提示「无法验证开发者」。右键点击 `PathSwitch.app` → 选择「打开」，或在终端运行：

```bash
xattr -cr ~/Desktop/PathSwitch.app
```

## License

MIT
