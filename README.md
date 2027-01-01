# ZWRT F7005MV3 / SK-D847N 固件自动编译

用 GitHub Actions 编译 [fxfall/ZWRT](https://github.com/fxfall/ZWRT) 的 **ZTE ZXHN F7005MV3（`zte_f7005mv3`）** 和 **创维 Skyworth SK-D847N（`skyworth_sk-d847n`）** 固件。

两个机型共用同一个可复用工作流 `.github/workflows/zwrt-device-build.yml`：主机依赖、Node.js 24、ccache 与 `dl/` 缓存、Prism `sing-box-zte` 打包、WeiRT 替换规则、配置校验、编译、产物收集和 Release 发布逻辑都只维护一份；两个入口工作流只传入各自的机型参数。

## 支持机型

| 机型 | profile | Actions 入口 | 产物前缀 | 刷机教程 |
| --- | --- | --- | --- | --- |
| ZTE ZXHN F7005MV3 | `zte_f7005mv3` | Build ZWRT F7005MV3 Firmware | `immortalwrt-zte-zx279133-zte_f7005mv3` | [ttl-flash-f7005mv3.md](https://github.com/fxfall/ZWRT/blob/master/docs/flashing/ttl-flash-f7005mv3.md) |
| Skyworth SK-D847N | `skyworth_sk-d847n` | Build ZWRT SK-D847N Firmware | `immortalwrt-zte-zx279133-skyworth_sk-d847n` | [ttl-flash-sk-d847n.md](https://github.com/fxfall/ZWRT/blob/master/docs/flashing/ttl-flash-sk-d847n.md) |

## 产物

每次运行产出（文件名中的 `<device>` 为 `zte_f7005mv3` 或 `skyworth_sk-d847n`）：

| 文件 | 用途 |
| --- | --- |
| `immortalwrt-zte-zx279133-<device>-initramfs.itb` | TTL + TFTP 内存引导包（首次刷机） |
| `immortalwrt-zte-zx279133-<device>-squashfs-sysupgrade.bin` | 持久化系统包（在内存版中刷入，后续 LuCI 升级） |
| `SHA256SUMS` | 固件校验值，刷机前请核对 |

刷机步骤见上表各机型的 ZWRT 官方 TTL 教程；SK-D847N 的本地实机步骤和备份说明在 `sk-d847n-ttl/` 目录。

## 怎么触发编译

1. 打开本仓库 **Actions**，按机型选择 **Build ZWRT F7005MV3 Firmware** 或 **Build ZWRT SK-D847N Firmware** → **Run workflow**。
2. `zwrt_ref` 默认为 `master`，需要测试其他分支或提交时填入对应引用。
3. 编译成功后，固件同时出现在该次运行的 **Artifacts** 和仓库的 **Releases** 中。

修改 `.github/workflows/build-zte-f7005mv3.yml`、共享工作流 `.github/workflows/zwrt-device-build.yml` 或 `.github/scripts/apply-weirt-rules.py` 并推送到 `main` 会触发 F7005MV3 编译；SK-D847N 通过 Actions 手动触发。

## 编译配置

两个机型都通过共享工作流编译；每次运行只选一个机型（由入口传入的 `device` 决定），使用 ZWRT 官方 3 行最小配置加 `CONFIG_CCACHE=y` 和同一套 WeiRT/Prism 选项，并由设备定义自动带上 LuCI、`luci-app-zte-pon`、NPU/PON 驱动等默认包。启用了 ccache 与 `dl/` 缓存以加快重复编译；构建机的 Node.js 环境通过 `actions/setup-node@v4` 固定为 Node.js 24，并在构建前校验主版本号。

固件内置 **Prism**（ZWRT 源码自带的 `luci-app-prism`，负责 nftables 透明代理、Fake-IP、`npu_tun` 硬件直通与 BTTL SEC/kTLS 编排）和 **sing-box-zte** 定制核心：构建时从 `v62p7w24s9-pixel/sing-box-zte` 的 `v1.14.8-zxsec.2` 下载 arm64 静态二进制，校验 SHA256 后放入固件 `/etc/prism/core/sing-box`，并把 Prism 默认配置改为 `core_type='singbox'`、`core_mode='custom'`。同时显式编入 `kmod-nft-tproxy`、`kmod-nft-socket`、`kmod-nft-nat`、`kmod-nnp`（`master` 分支的 NPU TUN 模块；旧 `next` 分支名为 `kmod-npu-tun`）、`kmod-tun`；不再需要 PassWall 2、Xray、ChinaDNS-NG 及任何第三方 PassWall 源码 feed。

Prism 默认配置保持关闭（`enabled='0'`），`dataplane_mode='tun'`、`tun_stack='system'`、`npu_offload=1`、`sec_offload=1`、`ktls_tx=1`，Fake-IP 为 `198.18.0.0/15` / `fc00::/18`。刷入后在 LuCI **服务 → Prism** 中添加 sing-box JSON 配置/节点并启用即可。

默认主题：固件内置 **MaoFan（猫点饭）** 主题 **v1.3.6**，包含 `luci-theme-maofan`、`luci-app-maofan`、`maofan-data`、`maofan-stun` 四个包；构建时固定从 `huladabang/luci-theme-maofan` 的 `v1.3.6` 标签复制到 `package/maofan/`。首次启动由 `files/etc/uci-defaults/98-maofan-default-theme` 把 `luci.main.mediaurlbase` 设为 `/luci-static/maofan`，所以刷机后默认显示 MaoFan 主题；需要换回其他主题可在 LuCI 里修改。`nlbwmon` 未默认加入（主题会在未安装时使用 conntrack 统计）。

工作流默认跟随上游 `master` 最新代码，不绑定旧提交；所有 WeiRT 定制都在 checkout 之后由 `.github/scripts/apply-weirt-rules.py` 以幂等替换规则重新应用，因此每次同步上游后都会以最新的 ZWRT 内核和软件源配置重新构建。上游结构变化导致某条规则匹配不上时，构建会直接报错，不会静默回退。内核模块（`kmod-nft-tproxy` 等）和 Prism 随新固件一起编译/打包。

品牌与版本：系统默认 hostname 设为 **WeiRT**（`config_generate` 默认值，加上首次启动的 `uci-defaults` 迁移规则，保留配置刷机也会改过来）；网页左上角品牌名固定显示 **WeiRT**（Design 主题 `header.ut`，不依赖 hostname 迁移是否已执行）；固件描述设为 `WeiRT 25.12`（`CONFIG_VERSION_DIST`/`CONFIG_VERSION_NUMBER`，并从 `/etc/openwrt_release`、`/etc/os-release` 中去掉修订号后缀），所以 LuCI 状态页的“固件版本”显示为 `WeiRT 25.12 / LuCI openwrt-25.12 branch`。

本地参考源码已浅克隆在上一级目录的 `ZWRT/`（不纳入本仓库）。
