# F7005MV3

本目录集中放 ZTE ZXHN F7005MV3 的编译入口和刷写资料。

## 编译

- 快捷触发（推荐）：

  ```bash
  ./F7005MV3/build.sh            # 默认 zwrt_ref=master
  ./F7005MV3/build.sh master     # 可指定分支、标签或提交
  ```

  需要本机安装并登录 GitHub CLI（`gh`）。脚本会调用仓库里的 WeiRT Builder 工作流，device profile 为 `zte_f7005mv3`。
- 也可以在 GitHub 仓库 **Actions → WeiRT Builder → Run workflow** 手动触发，`device` 填 `zte_f7005mv3`，`zwrt_ref` 填 `master`。
- GitHub Actions 要求工作流位于 `.github/workflows/`，所以共享构建逻辑在 `.github/workflows/zwrt-device-build.yml`；本目录的 `build.sh` 是该设备的编译触发入口。
- 产物（在 Actions/Releases 下载）：
  - `immortalwrt-zte-zx279133-zte_f7005mv3-initramfs.itb`
  - `immortalwrt-zte-zx279133-zte_f7005mv3-squashfs-sysupgrade.bin`

## 刷写

`flash/` 下集中了刷写脚本、工具和文档，入口见 [flash/README.md](flash/README.md)。

- 完整教程：`flash/docs/ZTE-ZXHN-F7005MV3-ImmortalWrt-刷机教程.md`
- 开启 telnet：`flash/flash-script/zteonu.py`
- 安装 bootweb / 写 env：`flash/flash-script/bootweb_menu.py`、`bootweb_env.py`、`bootweb_mtdrw.py`、`bootweb_kexec.py`
- `flash/flash-script/boards.py` 已移除其他机型定义，只保留 `F7005MV3`
- `flash/bootweb/` 是 bootweb 源码；`flash/mtdrw/` 是板端 MTD 读写工具源码
- 当前已运行 WeiRT/OpenWrt 时，直接下载新的 sysupgrade 升级即可，不需要再走 telnet/bootweb。

> `flash/flash-script/kexec-kit/Image-diag` 仅用于安装 bootweb/env，不能作为日常固件。
> 刷写前请核对设备型号与镜像，并保留原厂备份；`flash/flash-script/.env`（如创建）含本机凭据，已在 `.gitignore` 中。
