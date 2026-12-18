# Mac与 win local path 格式一键转换&打开

## 目录结构 / Structure

```text
renata-skills/
└── skills/
    └── path-switch/     # Path Switch：Windows ↔ Mac 路径互转 + 文档一键转 Markdown（含桌面 App 打包）
```

## 已收录 Skills / Tools

### 1. **Path Switch** — Windows ↔ Mac 路径互转 & 文档转 Markdown
- **位置**：`skills/path-switch/`
- **功能**：
  - 自动识别 Windows（`\`、盘符、`\\server\share`）与 macOS（`/`、`smb://`、`/Volumes/`）路径并一键互转，支持自动识别 macOS 已挂载 SMB 共享
  - 支持自定义前缀映射表（本地 `localStorage` 持久化 + JSON 导入/导出）、自动清理引号/转义与多行批量转换
  - **新增：文档一键转 Markdown（基于 `@firecrawl/anydoc`）**，支持 PDF / Word / PPT / Excel / CSV / EPUB / RTF 拖拽或本地路径转换、路径结果快捷联动、源码/预览切换、一键保存到原目录 `.md` 及扫描件 Hosted OCR 重试
  - Apple Design 风格毛玻璃界面，支持深浅色模式与中英文（ZH/EN）实时切换
  - 桌面模式下支持一键直接调用本地访达 / 资源管理器打开路径

## License

MIT
