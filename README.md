# Renata's Skills & Tools

Renata 专属的 Local-First 实用工具与 Agent Skills 开源仓库。

## 目录结构 / Structure

```text
renata-skills/
└── skills/
    └── path-switch/     # Windows ↔ Mac 本地与共享路径一键互转工具（含桌面 App 打包）
```

## 已收录 Skills / Tools

### 1. `path-switch` — Windows ↔ Mac 路径一键互转
- **位置**：`skills/path-switch/`
- **功能**：
  - 自动识别 Windows（`\`、盘符、`\\server\share`）与 macOS（`/`、`smb://`、`/Volumes/`）路径并一键互转
  - 支持自定义前缀映射表（本地 `localStorage` 持久化 + JSON 导入/导出）
  - 自动清理引号、空格转义与 URL 编码，支持多行批量转换
  - 桌面模式下支持一键直接调用本地访达 / 资源管理器打开路径

## License

MIT
