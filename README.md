# WeiRT Builder

用 GitHub Actions 构建基于 [fxfall/ZWRT](https://github.com/fxfall/ZWRT) 的 WeiRT 固件，并集中存放各设备的刷机脚本。

- 支持设备：`F7005MV3`（profile `zte_f7005mv3`）、`SK-D847N`（profile `skyworth_sk-d847n`）
- 固件内置：WeiRT 品牌与默认配置、Prism + sing-box-zte、MaoFan 主题（自动使用最新版本 tag）
- 产物：`initramfs`（首次 TTL/TFTP 引导）和 `squashfs-sysupgrade`（持久化/日常升级），发布到 Actions Artifacts 和 Releases

## 快速开始

### 1. 编译

需要本机已安装并登录 GitHub CLI（`gh auth login`）。

```bash
./F7005MV3/build.sh          # 默认 zwrt_ref=master
./SK-D847N/build.sh          # 可加分支/标签，如 ./SK-D847N/build.sh master
```

也可以打开 GitHub 仓库的 **Actions → WeiRT Builder → Run workflow**，手动选择 `device` 和 `zwrt_ref`。

### 2. 下载固件

`SK-D847N` 可以直接从 Releases 自动下载最新匹配固件并校验：

```bash
cd SK-D847N/flash
python3 tools/fetch_firmware.py
./tools/check_firmware.sh
```

指定版本用 `python3 tools/fetch_firmware.py --release <tag>`。`F7005MV3` 请从对应 Actions 运行的 Artifacts 或 Releases 下载 `immortalwrt-zte-zx279133-zte_f7005mv3-*`。

### 3. 刷机

| 设备 | 入口 |
| --- | --- |
| F7005MV3 | [F7005MV3/flash/README.md](F7005MV3/flash/README.md)，完整教程在 `flash/docs/` |
| SK-D847N | [SK-D847N/flash/刷机步骤.md](SK-D847N/flash/刷机步骤.md) |

刷机前请先读对应文档，确认设备 profile 与固件一致，并保留原厂备份。下载的固件、原厂备份、临时目录和 `.env` 都只保留在本地，已由 `.gitignore` 排除，不会提交。

## 用 Agent 自动化

仓库根目录的 [AGENTS.md](AGENTS.md) 是给 Agent 的操作规范。任何能执行终端命令的 Agent（如 DSH、Claude Code、Codex 等）都可以按下面的方式使用本项目。

**建议分工**

- Agent 可直接做：触发编译、等待 Actions、下载并校验固件、只读检查设备、整理日志。
- 需要先得到人工确认：写 flash、擦除分区、修改 U-Boot env、重启或断电。
- 永远不要提交或上传固件、原厂备份、`.env` 等本机文件。

**提示词 1：自动构建并交付固件（不刷机）**

```text
你在 WeiRT Builder 仓库里工作，先阅读 README.md 和 AGENTS.md。
1. 运行 ./SK-D847N/build.sh（或 ./F7005MV3/build.sh）；用 gh run list / gh run view 等待最新一次
   WeiRT Builder 运行完成；失败时读取失败日志并总结原因。
2. 成功后进入 SK-D847N/flash，运行 python3 tools/fetch_firmware.py，再运行 ./tools/check_firmware.sh。
3. 把 Release 链接、固件路径、SHA256 校验结果和本次使用的 MaoFan 主题 tag 告诉我。
不要自动刷机，不要提交固件、备份或 .env。
```

**提示词 2：在已接好 TTL/网线的 SK-D847N 上协助刷机**

```text
阅读 SK-D847N/flash/刷机步骤.md 和 AGENTS.md。先做只读检查（串口、网络、固件校验）并把计划列给我。
每次写 flash、擦除分区、修改 U-Boot env 或重启前，必须停下来征求我的确认；全程保留串口日志。
本地原厂备份在 SK-D847N/flash/backup/，不要上传到 Git，不要删除。
```

## 目录

| 路径 | 内容 |
| --- | --- |
| `F7005MV3/` | 该设备的 `build.sh` 和 `flash/` 刷写脚本/文档 |
| `SK-D847N/` | 该设备的 `build.sh` 和 `flash/` 刷机步骤/工具/本地备份 |
| `.github/workflows/` | `WeiRT Builder` 编译入口与共享工作流 |
| `.github/scripts/` | WeiRT 定制规则 |
| `AGENTS.md` | 给 Agent 的项目操作规范 |

> GitHub Actions 要求工作流位于 `.github/workflows/`，所以各设备的 `build.sh` 是编译触发脚本，实际构建逻辑由两个工作流共享。本地参考目录 `ZWRT/`、`zte133-flash/` 以及固件、备份、临时目录和 `.env` 均不纳入 Git。
