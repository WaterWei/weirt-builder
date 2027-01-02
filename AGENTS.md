# AGENTS.md — WeiRT Builder

本仓库用于通过 GitHub Actions 构建 WeiRT 固件，并保存各设备的刷写脚本与文档。

## 首要规则

- 先读 `README.md` 和对应设备目录的 `README.md` / `flash/` 文档。
- 设备 profile：`F7005MV3` → `zte_f7005mv3`；`SK-D847N` → `skyworth_sk-d847n`。
- 不要把 `F7005MV3` 与 `SK-D847N` 的固件、bootweb 或刷机脚本混用。
- 写 flash（`sysupgrade`、`flash_erase`、`nandwrite`、写 bootweb/env）、重启或断电前，必须得到用户明确确认。
- 不提交、不删除、不上传 `firmware/`、`firmware-maofan/`、`tftp/`、`backup/`、`backups/`、`.env` 或 `__pycache__/`；它们已在 `.gitignore` 中。原厂备份只保留在本地。

## 常用任务

### 触发并等待编译

- `SK-D847N`：`./SK-D847N/build.sh [zwrt_ref]`（默认 `master`）
- `F7005MV3`：`./F7005MV3/build.sh [zwrt_ref]`
- 需要 `gh` CLI 且已登录。查看状态：
  ```bash
  gh run list --workflow weirt-builder.yml --limit 3
  gh run view <run-id> --log-failed
  ```
- 失败时定位到具体步骤并如实报告，不要伪造成功。

### 获取固件

- `SK-D847N`：`cd SK-D847N/flash && python3 tools/fetch_firmware.py [--release TAG]`，然后 `./tools/check_firmware.sh`。脚本会自动下载并校验 SHA256。
- `F7005MV3`：从 GitHub Actions Artifacts 或 Releases 下载 `immortalwrt-zte-zx279133-zte_f7005mv3-*`，用 `SHA256SUMS` 校验。
- 固件与备份是本地文件，不要提交到 Git。

### 协助刷机

- `SK-D847N`：按 `SK-D847N/flash/刷机步骤.md` 执行。
- `F7005MV3`：按 `F7005MV3/flash/README.md` 和 `flash/docs/ZTE-ZXHN-F7005MV3-ImmortalWrt-刷机教程.md` 执行。
- 每次写入前，先向用户展示：设备型号、固件 SHA256、将执行的命令、备份位置和回退方式，等待确认。
- 保留串口日志；不要执行 `saveenv`，除非用户明确要求。

## 构建说明

- 共享构建工作流：`.github/workflows/zwrt-device-build.yml`。
- 手动入口：`.github/workflows/weirt-builder.yml`，输入 `device` 和 `zwrt_ref`。
- 每次构建自动使用 `huladabang/luci-theme-maofan` 的最新版本 tag；所有设备共用 WeiRT/Prism/MaoFan 配置。
- 修改工作流或定制规则前先说明原因；不要无必要地改上游或删除本地参考目录（`ZWRT/`、`zte133-flash/`）。
