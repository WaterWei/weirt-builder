# F7005MV3 刷写工具包

本目录是从 `zte133-flash` 中抽取的 F7005MV3 刷写资料，目录结构与原仓库一致，只保留 F7005MV3 所需资产；`flash-script/boards.py` 已改为仅支持 F7005MV3，SG350H 的诊断镜像等未包含。

## 目录

| 路径 | 说明 |
| --- | --- |
| `docs/ZTE-ZXHN-F7005MV3-ImmortalWrt-刷机教程.md` | 完整 TTL/initramfs 刷机教程 |
| `docs/` 其他文档 | bootweb 对齐/评审/任务记录、UART 说明 |
| `flash-script/zteonu.py` | 通过原厂 Web/工厂模式开启 telnet |
| `flash-script/bootweb_menu.py` | bootstrap：安装 bootweb 并设置启动参数（原厂 telnet / OpenWrt SSH） |
| `flash-script/bootweb_env.py` | U-Boot env 读写/备份 |
| `flash-script/bootweb_mtdrw.py` | telnet/SSH + mtdrw 底层读写 |
| `flash-script/bootweb_kexec.py` | OpenWrt 5 分区时通过 kexec 写 bootweb/env |
| `flash-script/f7005/bootweb-f7005-ubi.img` | F7005MV3 bootweb 镜像 |
| `flash-script/kexec-kit/` | kexec 工具与 F7005MV3 `Image-diag` 诊断内核 |
| `flash-script/mtdrw` | 板端静态 aarch64 mtdrw |
| `bootweb/` | bootweb 源码/文档 |
| `mtdrw/` | mtdrw 源码/构建脚本 |

## 快速流程

1. 原厂系统：如 telnet 未开，在 `flash-script/` 下用 `zteonu.py` 开启（账号/密码/MAC 按你的设备填写）：

   ```bash
   cd F7005MV3/flash/flash-script
   python3 zteonu.py --ip 192.168.1.1 --user <用户> --pass '<密码>' --mac <ONU MAC> --adapt
   ```

   然后运行 `python3 bootweb_menu.py`，按菜单选择 `F7005MV3` 与连接方式，安装 bootweb 并写入 env；之后访问 bootweb 的 `http://192.168.9.1` 刷固件（详情见教程）。
2. 已经运行 WeiRT/OpenWrt：在 LuCI 或 SSH 里用该 Release 的 `sysupgrade.bin` 升级即可，不需要 TTL。
3. 兜底：TTL + TFTP initramfs，详见 `docs/ZTE-ZXHN-F7005MV3-ImmortalWrt-刷机教程.md` 和 `tftp_server.py`。

## 注意

- `kexec-kit/Image-diag` 仅用于安装流程，不是日常固件。
- 不要刷入其他机型的镜像或 bootweb。
- 脚本/工具按 F7005MV3 的 `others` 尾部 `0x4C0000`、env `0x280000` 等参数工作；请先核对设备。
- 本仓库没有包含你机器的备份文件；原厂全片备份/TTL 兜底见教程。
