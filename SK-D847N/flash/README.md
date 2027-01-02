# SK-D847N TTL 刷机准备包

请从 [刷机步骤.md](刷机步骤.md) 开始，按顺序逐条执行。

## 目录

- `firmware/`：从 GitHub Actions 下载的 SK-D847N 固件、`SHA256SUMS`、`build.config`
- `tftp/`：U-Boot `tftpboot` 使用的 `initramfs.itb`
- `tools/`：TFTP 服务、Mac 网络准备/恢复、内存版备份、固件校验脚本
- `backup/`：刷机前 6 个原厂只读分区的备份存放处
- `docs/`：可行性评估记录
- `刷机步骤.md`：从校验固件到刷后验证的逐步说明

## 快速检查

```bash
./tools/check_firmware.sh
```

## 注意

- 只适用于创维 Skyworth SK-D847N（中国移动版，ZX279133）。
- 不要刷 F7005MV3/SG350H 的镜像或 bootweb。
- TTL 接线只用 TX/RX/GND，3.3V，不要接 VCC。
- 6 个只读分区（boot、others、parameter tags、usercfg、middleware、wlan）严禁擦写。
- 本目录的固件由 [GitHub Actions run 52666966417](https://github.com/WaterWei/weirt-builder/actions/runs/52666966417) 构建（`next @ 0202a35`），发布在 [zwrt-sk-d847n-1-1](https://github.com/WaterWei/weirt-builder/releases/tag/zwrt-sk-d847n-1-1)。

## 新固件（2027-01-02，含 MaoFan 默认主题）

- `firmware-maofan/`：由共享工作流构建的 `master @ f22099a` 版本（Release `zwrt-sk-d847n-5-1`），包含 WeiRT/Prism，并默认启用 MaoFan 主题。
- 文件：`immortalwrt-zte-zx279133-skyworth_sk-d847n-initramfs.itb`、`...-squashfs-sysupgrade.bin`、`build.config`、`SHA256SUMS`。
- 已核对 rootfs：包含 `luci-theme-maofan`、`luci-app-maofan`、`maofan-data`、`maofan-stun` 和 `/etc/uci-defaults/98-maofan-default-theme`。

## 实机结果

- 2027-01-01 已通过 TTL + TFTP 成功刷入持久化 ZWRT：`ZWRT 25.12-SNAPSHOT r0-0202a35` / `Linux 7.3.10`，`/overlay` 可用 151.1 MiB。
- 刷前备份在 `backup/`：6 个只读分区（`SHA256SUMS`）和整片 256 MiB 原厂备份 `stock_full_mtd0-8.bin`（`stock_full_mtd0-8.sha256`）。
- 完整过程与实机日志见 `刷机步骤.md` 第 11 节。

