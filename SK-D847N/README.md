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

- 步骤文档：`flash/刷机步骤.md`（从校验固件到刷后验证）
- 工具：`flash/tools/`（TFTP 服务、网络准备/恢复、内存版备份、固件校验）
- 本地固件：`flash/firmware/`（旧构建）和 `flash/firmware-maofan/`（`master @ f22099a`，含 WeiRT/Prism 和默认 MaoFan 主题）
- 本地备份：`flash/backup/`（6 个原厂只读分区和整片 256 MiB 原厂备份）
- `flash/tftp/`：U-Boot TFTP 用的 initramfs
- `flash/docs/SK-D847N-可行性评估.md`：可行性评估记录

`flash/firmware*/`、`flash/tftp/`、`flash/backup/` 含固件和备份，体积较大，已在 `.gitignore` 中，不提交到 Git；当前本地目录保留这些文件。需要重新获取固件可从 [Releases](https://github.com/WaterWei/weirt-builder/releases) 下载。

最新含 MaoFan 主题的 SK-D847N 固件：Release `zwrt-sk-d847n-5-1`（`master @ f22099a`），即 `flash/firmware-maofan/`。
