# ZWRT F7005MV3 固件自动编译

用 GitHub Actions 编译 [fxfall/ZWRT](https://github.com/fxfall/ZWRT) 的 **ZTE ZXHN F7005MV3（`zte_f7005mv3`）** 固件。

## 产物

| 文件 | 用途 |
| --- | --- |
| `immortalwrt-zte-zx279133-zte_f7005mv3-initramfs.itb` | TTL + TFTP 内存引导包（首次刷机） |
| `immortalwrt-zte-zx279133-zte_f7005mv3-squashfs-sysupgrade.bin` | 持久化系统包（在内存版中刷入，后续 LuCI 升级） |
| `SHA256SUMS` | 固件校验值，刷机前请核对 |

刷机步骤与 U-Boot 环境变量设置见 [ZWRT 官方 TTL 刷机教程](https://github.com/fxfall/ZWRT/blob/next/docs/flashing/ttl-flash-f7005mv3.md)。

## 怎么触发编译

1. 打开本仓库 **Actions → Build ZWRT F7005MV3 Firmware → Run workflow**。
2. `zwrt_ref` 默认为 `next`，需要测试其他分支或提交时填入对应引用。
3. 编译成功后，固件同时出现在该次运行的 **Artifacts** 和仓库的 **Releases** 中。

修改 `.github/workflows/build-zte-f7005mv3.yml` 并推送到 `main` 也会触发一次编译。

## 编译配置

工作流只选一个机型，使用 ZWRT 官方 3 行最小配置加 `CONFIG_CCACHE=y`，并由设备定义自动带上 LuCI、`luci-app-zte-pon`、NPU/PON 驱动等默认包。启用了 ccache 与 `dl/` 缓存以加快重复编译。

本地参考源码已浅克隆在上一级目录的 `ZWRT/`（不纳入本仓库）。
