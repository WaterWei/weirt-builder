# SK-D847N

本目录集中放 Skyworth SK-D847N 的编译入口和刷写资料。

## 编译

- 快捷触发（推荐）：

  ```bash
  ./SK-D847N/build.sh            # 默认 zwrt_ref=master
  ./SK-D847N/build.sh master     # 可指定分支、标签或提交
  ```

  需要本机安装并登录 GitHub CLI（`gh`）。脚本会调用仓库里的 WeiRT Builder 工作流，device profile 为 `skyworth_sk-d847n`。
- 也可以在 GitHub 仓库 **Actions → WeiRT Builder → Run workflow** 手动触发，`device` 填 `skyworth_sk-d847n`，`zwrt_ref` 填 `master`。
- GitHub Actions 要求工作流位于 `.github/workflows/`，所以共享构建逻辑在 `.github/workflows/zwrt-device-build.yml`；本目录的 `build.sh` 是该设备的编译触发入口。
- 产物（在 Actions/Releases 下载）：
  - `immortalwrt-zte-zx279133-skyworth_sk-d847n-initramfs.itb`
  - `immortalwrt-zte-zx279133-skyworth_sk-d847n-squashfs-sysupgrade.bin`

## 刷写

刷机资料在 `flash/`：

- 步骤文档：`flash/刷机步骤.md`（从下载/校验固件到刷后验证）
- 工具：`flash/tools/`（TFTP 服务、网络准备/恢复、内存版备份、固件校验、`fetch_firmware.py`）
- 固件：不随仓库保存；运行 `python3 flash/tools/fetch_firmware.py` 会从 [Releases](https://github.com/WaterWei/weirt-builder/releases) 下载最新 SK-D847N 固件到 `flash/firmware/` 并校验 SHA256（当前最新含 MaoFan 默认主题的构建为 `zwrt-sk-d847n-5-1`）
- 本地备份：`flash/backup/`（6 个原厂只读分区和整片 256 MiB 原厂备份，仅本地保留，不可从 Release 下载）
- `flash/docs/SK-D847N-可行性评估.md`：可行性评估记录

`flash/backup/` 里的原厂备份必须本地保留（约 284M），已在 `.gitignore` 中，不提交到 Git；`flash/firmware/`、`flash/tftp/` 是刷机时按需生成的目录，同样不提交到 Git。重新获取固件运行 `python3 flash/tools/fetch_firmware.py` 即可。
