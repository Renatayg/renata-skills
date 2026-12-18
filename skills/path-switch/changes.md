# Changes — Path Switch v2.1

日期：2026-12-18
范围：`skills/path-switch/`（对应已发布的 https://github.com/Renatayg/renata-skills）
本次修复同时应用到本机 `~/Desktop/PathSwitch.app`。

---

## 问题 / Issue

在窗口里点「打开」或「文档转 MD」时弹出「请通过桌面 PathSwitch.app 打开以使用文档转换」，但顶部徽章仍显示「桌面 App · 本地打开 + 文档转换」，看起来像 APP 打不开。

根因：APP 是「本地 Python 服务（127.0.0.1:18421）+ Chrome --app 窗口」两层结构。

1. 前端 `checkLocalServer()` 只在页面加载时探测一次 `/api/health`，成功后把 `state.canOpenLocal` 置为 `true` 并显示绿色徽章；
2. 服务是临时进程，页面加载后被回收；
3. 点击「打开」时 `fetch("/api/open")` 连接被拒，`catch` 统一落到 `toastNeedApp`；
4. 徽章和能力位没有随服务状态回退，造成状态误导。

附带问题：转换出的路径若对应目录名略有出入（例如「4月·北京·GenAI」实际应为「4月·北京·生成式 AI 大会」），`/api/open` 直接返回 404。

---

## 变更清单 / Changed files

| 文件 | 类型 | 说明 |
|------|------|------|
| `index.html` | 修改 | 可操作的错误提示、15 秒健康复查、服务掉线时徽章与能力位复位 |
| `server.py` | 修改 | `/api/open` 精确路径不存在时回退到最近存在的上级目录 |
| `build-mac-app.sh` | 修改 | 内嵌启动脚本换成自愈版；渲染 plist 到 Resources；版本 2.0 → 2.1 |
| `start-mac.command` | 修改 | 与 App 启动脚本一致的自愈逻辑；日志落盘 |
| `com.local.pathswitch.server.plist.template` | 新增 | LaunchAgent 模板（路径占位符，由脚本渲染，不写死本机绝对路径） |
| `changes.md` | 新增 | 本记录 |
| `README.md` / `SKILL.md` / 根 `README.md` | 修改 | 补充常驻服务、日志、路径回退与文件清单说明 |

`start-win.bat` 未改动（本次问题仅限 macOS 的服务常驻方式）。

---

## 逐项说明 / Details

### index.html
- `toastNeedApp` 中文：「请通过桌面 PathSwitch.app 打开以使用文档转换」→「本地服务未启动，请双击桌面 PathSwitch.app 后重试」；英文同步改为 "Local helper not running. Reopen desktop PathSwitch.app and try again."（三处 `catch` 与 `convertDocument` 守卫共用）。
- `checkLocalServer()`：`res.ok` 为假时进入 `catch`；失败且 `canOpenLocal` 为 `true` 时复位 `canOpenLocal` / `hasAnydoc` / `autoMounts`，徽章改回「纯本地运行」并调用 `updateConversion()`。
- 初始化末尾新增 `setInterval(checkLocalServer, 15000)`。

### server.py
`_handle_open()` 的 macOS 本地路径分支：路径不存在时向上逐级查找最近存在的目录（到 `/` 为止，不打开根目录），找到后 `open` 该目录并返回 `{"ok": true, "fallback": ..., "message": "目标路径不存在，已打开最近的上级目录：..."}`；完全找不到时仍返回原 404。`smb://` / `afp://` 与 Windows / Linux 分支不变。

### 启动脚本（build-mac-app.sh 内嵌 + start-mac.command）
保留原有健康检查与 Chrome 打开逻辑，新增：
- `healthy()` / `wait_healthy()`，等待上限 3–4 秒；
- **launchd 托管**：以 `com.local.pathswitch.server.plist.template` 渲染出实际 plist（`__SERVER_PY__` → `server.py` 绝对路径，`__LOG__` → `~/.pathswitch-server.log`），同步到 `~/Library/LaunchAgents/`；未加载则 `launchctl bootstrap`（失败回退 `load -w`），已加载但不健康则 `kickstart -k`；
- **兜底**：launchd 不可用时 `nohup /usr/bin/python3 server.py` 启动，stdout/stderr 追加到 `~/.pathswitch-server.log`（原为 `/dev/null`，无法排查）；
- `build-mac-app.sh` 把渲染后的 plist 放进 `Contents/Resources/`，`CFBundleVersion` / `CFBundleShortVersionString` 升到 `2.1`。

LaunchAgent 关键字段：`RunAtLoad=true`（登录自启）、`KeepAlive={SuccessfulExit:false}`（只在崩溃时重启；端口被占用时 server.py 正常退出 0，不会重启风暴）、`ThrottleInterval=10`、`ProcessType=Background`、`PATH` 含 `/opt/homebrew/bin`（保证 `npx` / anydoc 可被找到）。

---

## 验证 / Verification

| 项目 | 结果 |
|------|------|
| `bash -n` 两个启动脚本 | 通过 |
| `plutil -lint` 渲染后的 plist | OK |
| 前端 JS `node --check` | 通过 |
| 实跑启动脚本 | exit 0，`/api/health` = `{"ok":true,"os":"mac","anydoc":true}` |
| `/api/mounts` | 自动识别 2 块 SMB 共享 |
| `/api/open` 路径不存在 | `ok:true` + `fallback`，打开最近上级目录 |
| `/api/open` 有效路径 / 完全无效路径 | 「已在本地打开」/ 404「路径不存在…」 |
| `/api/convert`（CSV 冒烟）/ `/api/save-md` | 均成功 |

---

## 升级 / Upgrade

- 已打包过 APP 的用户：重新运行 `./build-mac-app.sh`（会重建 `~/Desktop/PathSwitch.app`，含 v2.1 启动脚本与 plist），然后双击一次 APP；登录项会在下次登录自动生效。
- 用 `start-mac.command` 的用户：直接双击即可，脚本会自动安装登录项。
- 排查：`cat ~/.pathswitch-server.log`、`curl http://127.0.0.1:18421/api/health`。
- 停用登录项：`launchctl bootout gui/$(id -u)/com.local.pathswitch.server` 后删除 `~/Library/LaunchAgents/com.local.pathswitch.server.plist`；直接启动兜底仍可用。
