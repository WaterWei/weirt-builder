#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""刷机机型表。

bootweb bootstrap 脚本的机型差异全部收敛到这里：bootweb 位置、env 位置、
U-Boot 指纹、env 模板、登录凭据和写入方式。新增机型时只需要增加一条 Board，
并在 bootweb_menu.py 里复用对应的 write_mode / env_mode。

字段说明（偏移都是整片 NAND 的绝对字节偏移）：
  bootweb_off / bootweb_len   bootweb 在整片 NAND 中的范围
  bootweb_part / part_offset  bootweb 所在 MTD label 及其整片起始偏移
  env_off / env_size          U-Boot env 块
  fp_off / fp_size            U-Boot 指纹窗口（sha256 白名单）
  write_mode                  whole    -> 有 whole flash 时按绝对偏移写，否则 kexec
                              partition-> 通过所在分区节点按分区内偏移写
  env_mode                    linux    -> 脚本读写 env 二进制块
                              uboot    -> 生成 setenv/saveenv 命令；过渡固件可选 fw_setenv
"""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Board:
    key: str
    name: str

    # --- bootweb 在整片 NAND 中的位置 ---
    bootweb_off: int
    bootweb_len: int
    bootweb_part: str
    part_offset: int
    part_size: int

    # --- U-Boot env ---
    env_off: int
    env_size: int

    # --- U-Boot 指纹 ---
    fp_off: int
    fp_size: int

    # --- 镜像与指纹白名单 ---
    image_globs: tuple[str, ...]
    bases: tuple[str, ...]

    # --- env 模板 ---
    bootcmd: str
    bootweb_var: str
    bootkernel_var: str = ""

    # --- 连接凭据 ---
    host: str = "192.168.1.1"
    telnet_user: str = "root"
    telnet_pass: str = "Zte521"
    telnet_su_pass: str = ""
    ssh_user: str = "root"

    # --- 安装方式 ---
    write_mode: str = "whole"
    env_mode: str = "linux"
    # label 找不到时按设备号兜底（例如厂商 /proc/mtd 命名不一致）
    bootweb_dev_hint: str = ""

    # --- kexec 安装（OpenWrt 分区只读时使用）---
    kexec_image: str = ""
    kexec_root: str = ""
    kexec_env: bool = False       # True: 同时写 env；False: 只写 bootweb
    kexec_loader: str = "auto"  # auto=默认, legacy=kexec_load, file=kexec_file_load
    kexec_mem: str = ""           # legacy 模式的内存窗口

    # --- 提示 ---
    reset_help: str = ""

    @property
    def bootweb_rel(self) -> int:
        """bootweb 在所在分区内的偏移。"""
        return self.bootweb_off - self.part_offset

    def image_candidates(self):
        return self.image_globs

    def known_bases(self):
        """环境变量 F7005_BASE_SHA256 可追加本机指纹；其余来自机型表。"""
        extra = os.environ.get("F7005_BASE_SHA256", "").strip()
        return tuple(x for x in ((extra,) + self.bases) if x)


# F7005 系列按具体型号分条（后续如 F7005TV3 单独增加一条），不要合并成
# 一个笼统的 "F7005"，否则分区/镜像混用会很难排查。
F7005MV3 = Board(
    key="f7005mv3",
    name="F7005MV3",
    bootweb_off=0x4C0000,
    bootweb_len=0x40000,
    bootweb_part="others",
    part_offset=0x300000,
    part_size=0x200000,
    env_off=0x280000,
    env_size=0x20000,
    fp_off=0x0,
    fp_size=0x20000,
    image_globs=("bootweb-f7005-ubi.img", "bootweb-f7005*.img", "bootweb*.img"),
    bases=(
        "becab8d8baae720bfd80600863f9272bf2431632aa5245935bc27df861539ae0",  # N19
        "8b8a9c40d6a3834b01900cb551d4c5194e27b226f6a9fb6ed9dee474ae7b4940",  # N22
    ),
    bootcmd=("nand read 0x93000000 0x4c0000 0x40000; bootm 0x93000000; "
             "nand read 0x88000000 0x700000 0x1000000; bootm 0x88000000"),
    bootweb_var="nand read 0x93000000 0x4c0000 0x40000; bootm 0x93000000 serve",
    write_mode="whole",
    env_mode="linux",
    kexec_image="Image-diag",
    kexec_root="initramfs-5p-root",
    kexec_env=True,
    kexec_loader="auto",
    kexec_mem="--mem-min=0x88000000 --mem-max=0x8f700000",
    reset_help=("设备重启、LAN 灯闪烁时按住 Reset 3-4 秒，灯常亮后松开；"
                "电脑设为 192.168.9.2/24，打开 http://192.168.9.1"),
)

# 本目录只处理 F7005MV3（原多机型仓库的其它板卡定义已移除）。
BOARDS = {F7005MV3.key: F7005MV3}

ALIASES = {
    "f7005": "f7005mv3",
    "f7005mv3": "f7005mv3",
    "f7005mv3-cmcc": "f7005mv3",
}

DETECT = {
    "f7005mv3": ("u-boot", "others", "kernel"),
}


def resolve(name: str | None, default: "Board" = F7005MV3) -> "Board":
    if not name:
        return default
    key = ALIASES.get(name.strip().lower())
    if not key:
        raise SystemExit(f"未知机型 {name!r}；可选: {', '.join(BOARDS)}")
    return BOARDS[key]


def detect(labels) -> "Board":
    """本目录只处理 F7005MV3。"""
    return F7005MV3


def is_known_base(board: "Board", sha: str) -> bool:
    return sha.lower() in {x.lower() for x in board.known_bases() if x}
