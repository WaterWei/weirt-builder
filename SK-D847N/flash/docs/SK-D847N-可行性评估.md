# Skyworth SK-D847N（创维，中国移动版）可行性评估

- 测试时间：2026-12-30
- 测试设备：`192.168.1.1`（本机 `en13` 网卡，源地址 `192.168.1.2`）
- 对比基线：本仓库 F7005MV3 / SG350H 的 `zteonu.py` 开 telnet + bootweb bootstrap 流程；上游 ZWRT 的 `skyworth_sk-d847n` 支持
- 测试方式：仅 HTTP 只读探测 + 默认超管登录 Web；**未写 flash、未改设备配置、未重启**
- 参考：上游 `ZWRT/docs/flashing/ttl-flash-sk-d847n.md`（已实机验证 2 台）、`skyworth_sk-d847n.mk`、`zx279133-skyworth-sk-d847n.dts`

## 一、结论摘要

| 问题 | 结论 |
| --- | --- |
| 能否用本仓库 `zteonu.py` 开 telnet | **不能**。`zteonu.py` 依赖的 `webFac` / `webFacEntry` 工厂模式端点返回 404；经典 `telnet.gch` 端点也 404；8080 是另一个 Jetty JSON 服务（任意路径 200 + `no_cmd_match`），不是 ZTE 工厂模式 |
| 能否用本仓库 bootweb / bootstrap 流程 | **不能直接使用**。`boards.py`、`bootweb` 布局表、指纹白名单、FDT 校验都只有 F7005MV3 / SG350H；SG350H 的 bootweb 镜像绑定 SG350H 的 U-Boot 指纹与本机设备树，SK-D847N 不在白名单。且现固件没有 telnet/SSH 入口，无法走 bootstrap |
| 能否刷机 | **能**，但要走上游 ZWRT 为 SK-D847N 单独实现的 **TTL + TFTP** 路径（`skyworth_sk-d847n` 镜像）。上游文档记录已实机验证 2 台 |
| 这版固件还能从 Web 开 telnet 吗 | **不能**（本机软件版本 V2.0.0，编译时间 2025-07-02 10:25）。老版 V2.0 固件的 `hidden_version_switch.html` 隐藏页在此固件返回 404 / 空壳，已无开 telnet 控件 |
| 需要什么调整 | 不要用 F7005MV3/SG350H 的 bootweb 包或固件去刷，也不要依赖 `zteonu.py`；直接采用上游 ZWRT 的 SK-D847N TTL 流程。若坚持免 TTL 的 bootweb 路线，需要新增 SK-D847N 机型定义/布局/FDT 校验/U-Boot 指纹与 vendor 适配，工作量和风险都明显更高 |

## 二、设备实测

| 项目 | 实测值 |
| --- | --- |
| 型号/运营商 | Skyworth SK-D847N（中国移动，Web 标题 `SK-D847N`） |
| SoC / 存储 | ZX279133（与 F7005MV3 同芯片）；512 MiB DDR / 256 MiB SPI-NAND（上游 DTS/文档） |
| 硬件 / 软件版本 | 硬件 V2.0，软件 V2.0.0 |
| 编译时间 / BOOT | 2025-07-02 10:25 / 2.0.0 |
| Web 服务器 | Skyworth Mini web server（404 页脚 `skyworthdigital.com`） |
| 开放端口 | 80、8080；23（telnet）、22（SSH）、443、8443 关闭，21 关闭 |
| 默认超管 | `CMCCAdmin` / `aDm8H%MdA` 可登录 Web（POST 后 302 到 `/start.ghtml`） |
| telnet 凭据（若日后开启） | `root` / `Pon521`（注意不是 F7005 的 `Zte521`） |

### 重要环境坑

这台 Mac 上有两个同网段网卡：`en0`（192.168.1.104）连的是**已刷好的 F7005MV3**，`en13`（192.168.1.2）才是待测 SK-D847N；系统默认路由走 `en0`。本次所有针对 SK-D847N 的探测都显式 `--interface en13`（或源地址绑定 `192.168.1.2`）。后续用 `zteonu.py` 或 TFTP 时也必须确保走 `en13`，否则会操作到旧 F7005MV3。

## 三、为什么本仓库方法不成立

### 3.1 `zteonu.py` 工厂模式

- 代码依赖 `POST /webFac` 和 `POST /webFacEntry`（`SendSq.gch`、`RequestFactoryMode.gch`、`SendSq.gch?rand=...` 等）。
- 实测 SK-D847N 上这两个路径的 POST 均返回 **404 Not Found**（Skyworth Mini web server）。
- 实测通过绑定 `en13` 的本地转发运行 `zteonu.py --ip 127.0.0.1 --http-port 18081 --user CMCCAdmin --pass 'aDm8H%MdA' telnet`，输出：
  - `[reset] status=404`
  - `[sendSq] status=404 body='<...404 Not Found...Mini web server...skyworthdigital.com...>'`
  - 抛 `RuntimeError: unknown SendSq response: ... 404 Not Found`
- `--adapt` 流程走同一组 `webFac`/`webFacEntry` 端点，端点不存在，同样不成立。
- 经典 ZTE 开 telnet 接口 `/telnet.gch`（包括 `/usr=...&psw=...&cmd=1&telnet.gch` 写法）实测均返回 404。
- 8080 端口是 `Server: Jetty(x)` 的 JSON 服务，对任意路径都返回 `200 no_cmd_match`（如 `/webFac`、`/hidden_version_switch.html` 都如此），不是 ZTE 工厂模式入口；不能把 `zteonu.py` 指向 8080。

### 3.2 Web 隐藏页

- 超管登录后 `/hidden_version_switch.html` 仍返回 **404**。
- 通过框架入口 `getpage.gch?pid=1002&nextpage=hidden_version_switch.gch` 返回 76,357 字节的通用框架页，`grep -i telnet` 为 0，页面中没有版本切换/Telnet 表单。
- `getpage.gch?pid=1002&nextpage=tele_sec_tserver_t.gch` 同样是 76,354 字节空壳，无 Telnet 控件。
- 菜单中的 86 个管理页面里，`telnet` 字样仅出现在 `sec_sc_t.gch` 的防火墙服务列表 checkbox（`name=\"telnet\"`，用途是放行/阻断 WAN 访问 TELNET 服务），不是启动 telnetd 的开关。
- 结论：这版 2025-07-02 固件已移除老版 Web 的隐藏开 telnet 页面；telnet 23 端口确认关闭。社区帖也显示 2024-05 / 2024-10 等老版本可用 `hidden_version_switch.html`，2025 新版本被修正。
- 不推荐网上“清 NAND 分区/三清”开 telnet 的办法：可能丢 SN/校准数据，且与刷机无关。

### 3.3 bootweb / bootstrap

- `boards.py` 只有 `F7005MV3` 和 `SG350H` 两条；`BOARDS`、`ALIASES`、`DETECT` 都没有 SK-D847N。
- `bootweb/src/layout.c` 只有 `BW_LAYOUT_F7005` / `BW_LAYOUT_SG350H`；没有 SK-D847N 布局。
- SG350H bootweb 虽同样放在 `others` 尾 `0x47C0000`、目标 `kernel1@0x2200000`（32 MiB）看起来接近，但：
  - bootweb 镜像编译时绑定 SG350H 的 U-Boot 指纹白名单（本机 SK-D847N 的 U-Boot 为 `2021.01-svn294285`，指纹未知，且目前拿不到）；
  - FDT 校验只认 SG350H 的设备树；
  - 需要 telnet/SSH 才能执行 bootstrap 写 `others`/env；本机当前无 telnet/SSH 入口。
- F7005 方案更不能用：其目标布局为 `kernel 16 MiB @0x700000` + `ubi 233 MiB @0x1700000`，会覆盖本机的 `wlan`（Wi-Fi/光校准）、`usercfg`、`middleware` 等原厂只读分区。
- 最重要的是：**SK-D847N 上游方案根本不需要 bootweb、也不需要修改 U-Boot env**（见下节）。

## 四、正确路线：上游 ZWRT `skyworth_sk-d847n`（TTL + TFTP）

- 本地源码：`ZWRT/target/linux/zte/image/boards/community/skyworth_sk-d847n.mk`、`ZWRT/target/linux/zte/files/arch/arm64/boot/dts/zte/zx279133-skyworth-sk-d847n.dts`、`ZWRT/docs/flashing/ttl-flash-sk-d847n.md`。
- 硬件：ZX279133（双核 A53）、512 MiB DDR、256 MiB SPI-NAND、10G PON、1×2.5G RTL8221B + 3×1G、双 USB 3.1、双路 MT7916AN Wi-Fi 6。

### 4.1 分区布局（DTS）

| 分区/节点 | 起始 | 大小 | 说明 |
| --- | --- | --- | --- |
| `boot` | `0x00000000` | 2 MiB | 原厂 U-Boot，**只读，严禁擦写** |
| `ubiconcat0`（原 `kernel0`） | `0x00200000` | 32 MiB | 回收为动态 UBI 的一段 |
| `kernel1` | `0x02200000` | 32 MiB | FIT 内核槽（`#conf@133`） |
| `others` | `0x04200000` | 6 MiB | 原厂扩展区（`BootImageNum`/`ethaddr`），**只读** |
| `parameter tags` | `0x04800000` | 4 MiB | MAC/SN/光口/出厂校准，**只读** |
| `usercfg` | `0x04c00000` | 8 MiB | 原厂配置与校准备份，**只读** |
| `middleware` | `0x05400000` | 4 MiB | 原厂中间件/备份，**只读** |
| `wlan` | `0x05800000` | 4 MiB | Wi-Fi 与光校准数据，**只读** |
| `ubiconcat1`（phoneapp/osgi/plugin_data/awifi） | `0x05c00000` | 164 MiB | 动态 UBI 的第二段 |

- 动态 UBI 合计 32 + 164 = **196 MiB**；启动由原厂 `zxboot` 判断 `kernel0` 已被格式化为 UBI（`UBI#`）后自动跳过，直接引导 `kernel1` 的 FIT（`#conf@133`），**无需改 U-Boot 环境变量**。
- 六个只读原厂/校准分区（`boot`、`others`、`parameter tags`、`usercfg`、`middleware`、`wlan`）严禁擦除或覆盖。

### 4.2 TTL + TFTP 刷机步骤（摘自上游文档）

1. 3.3V USB-TTL 接 `TX/RX/GND`（**不要接 VCC**），`115200 8N1`，流控 None；电脑网线接光猫 LAN 口，静态 IP `192.168.1.100/24`，启动 TFTP 服务端并放行 UDP 69。
2. 上电时连续按回车/空格/`Ctrl+C` 进 U-Boot 命令行，执行：
   ```text
   setenv ipaddr 192.168.1.1
   setenv serverip 192.168.1.100
   tftpboot 0x88000000 immortalwrt-zte-zx279133-skyworth_sk-d847n-initramfs.itb
   bootm 0x88000000#conf@133
   ```
3. 进入内存版 ZWRT（`http://192.168.1.1`，`root` 无密码）后，先备份 6 个原厂只读分区（`boot`、`others`、`parameter tags`、`usercfg`、`middleware`、`wlan`）。
4. 刷入正式持久化固件（LuCI：“系统 → 备份与升级”，取消勾选“保留配置”；或 SSH）：
   ```bash
   sysupgrade -n /tmp/immortalwrt-zte-zx279133-skyworth_sk-d847n-squashfs-sysupgrade.bin
   ```
5. 重启后原厂 `zxboot` 自动跳过 UBI 化的 `kernel0`，从 `kernel1`（`conf@133`）引导正式系统。

> 上游文档还给出“已开原厂 telnet 且 `BootImageNum=0x00000000`”时的免拆写法：把 `initramfs.itb` 封 480 字节厂商头写 `mtd3`；但本机当前没有 telnet，且该路径要求 `BootImageNum=0`，本次未验证。

### 4.3 编译侧调整

- 本地 `ZWRT` 源码已经包含 `skyworth_sk-d847n` 的 profile/DTS，可直接编。
- 但根目录的 GitHub Actions 工作流 `.github/workflows/build-zte-f7005mv3.yml` 固定只编译 `zte_f7005mv3`（`IMAGE_PREFIX=immortalwrt-zte-zx279133-zte_f7005mv3`、`CONFIG_TARGET_zte_zx279133_DEVICE_zte_f7005mv3=y`、产物匹配与发布名称也都是 F7005MV3）。
- 要产出 SK-D847N 固件，需要新增/参数化工作流：
  - 目标改为 `CONFIG_TARGET_zte_zx279133_DEVICE_skyworth_sk-d847n=y`；
  - `IMAGE_PREFIX` 改为 `immortalwrt-zte-zx279133-skyworth_sk-d847n`；
  - 产物 glob 与 Release/Artifacts 命名换成 `skyworth_sk-d847n`，刷机教程链接换成 `ttl-flash-sk-d847n.md`；
  - 若保留本仓库的 WeiRT/Prism 定制，同样会被带进 SK-D847N 构建（是否适用需另行确认）。
- 本地工作区目前没有 SK-D847N 的 `initramfs.itb` / `squashfs-sysupgrade.bin` 构建产物（只有 SG350H 的过渡镜像），TTL 刷机前需要先编译出这两个文件。

## 五、如果要让本仓库支持 SK-D847N（不推荐，除非必须免 TTL）

- 需要在 `boards.py` 增加机型条目（bootweb 槽、env 位置、U-Boot 指纹、镜像名、凭据等）；
- 需要在 bootweb 增加 `BW_LAYOUT_SK_D847N`、FDT 校验与分区表、设备名匹配，并编入 SK-D847N 的 U-Boot 指纹（需先读出 `boot` 分区前 128 KiB 的 SHA256）；
- 需要适配 `adapter/vendor_ram.c` 到该 U-Boot（或改用上游 `zeboot` 路线）；
- 而且当前固件没有 telnet/SSH，bootstrap 本身没有入口；不先解决 telnet 就无法用这套流程。
- 结论：上游已提供经过 2 台实机验证的无 env 修改 TTL 路线，**不建议**为了跳过 TTL 去移植 bootweb。

## 六、可复现的探测命令（要点）

```bash
# 强制从 en13 网卡访问新设备（默认路由会打到 en0 的 F7005MV3）
curl --interface en13 -i http://192.168.1.1/

# 工厂模式端点探测（均 404）
curl --interface en13 -A 'python-requests/2.31.0' --data-binary 'SendSq.gch' http://192.168.1.1/webFac
curl --interface en13 -A 'python-requests/2.31.0' --data-binary 'SendSq.gch' http://192.168.1.1/webFacEntry

# 经典 ZTE 开 telnet 接口（404）
curl --interface en13 'http://192.168.1.1/telnet.gch'

# 隐藏页（超管登录后仍 404；getpage 入口只返回无 telnet 内容的框架页）
curl --interface en13 'http://192.168.1.1/hidden_version_switch.html'
curl --interface en13 'http://192.168.1.1/getpage.gch?pid=1002&nextpage=hidden_version_switch.gch'

# 8080（Jetty，对所有路径返回 200 no_cmd_match）
curl --interface en13 -i http://192.168.1.1:8080/
```

本次测试未对设备做任何写入操作，未刷机。TTL 实际刷机需要先接 USB-TTL（本次机器上没有可用的 USB-TTL 适配器；`/dev/cu.G15` 是数位板，不是串口）。
