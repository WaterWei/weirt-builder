#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""下载 SK-D847N 的最新 WeiRT 固件（从 GitHub Releases）并校验 SHA256。

默认在 WaterWei/weirt-builder 的 Releases 中查找最新一个包含
skyworth_sk-d847n 固件的 Release，下载到 SK-D847N/flash/firmware/。
只依赖 Python 标准库；如遇 GitHub API 限流可设置 GITHUB_TOKEN 环境变量。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DEVICE_TOKEN = "skyworth_sk-d847n"
DEFAULT_REPO = "WaterWei/weirt-builder"


def api(url: str, token: str) -> object:
    req = urllib.request.Request(url, headers={
        "User-Agent": "weirt-builder-fetch",
        "Accept": "application/vnd.github+json",
    })
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            raise SystemExit(f"GitHub API 访问失败（{e.code}），可能触发了限流；请设置 GITHUB_TOKEN 后重试")
        raise SystemExit(f"GitHub API 访问失败：{e}")
    except urllib.error.URLError as e:
        raise SystemExit(f"GitHub 访问失败：{e}")


def choose_release(repo: str, tag: str, token: str) -> dict:
    if tag:
        releases = [api(f"https://api.github.com/repos/{repo}/releases/tags/{urllib.parse.quote(tag, safe='')}", token)]
        requested = True
    else:
        releases = api(f"https://api.github.com/repos/{repo}/releases?per_page=30", token)
        requested = False
    if not isinstance(releases, list):
        releases = [releases]
    for rel in releases:
        names = {a.get("name", "") for a in rel.get("assets", [])}
        has_sys = any(DEVICE_TOKEN in n and n.endswith("-squashfs-sysupgrade.bin") for n in names)
        has_init = any(DEVICE_TOKEN in n and n.endswith("-initramfs.itb") for n in names)
        if has_sys and has_init and "SHA256SUMS" in names:
            return rel
    if requested:
        raise SystemExit(f"Release {tag!r} 中没有找到 {DEVICE_TOKEN} 的 initramfs/sysupgrade 固件")
    raise SystemExit(f"没有找到包含 {DEVICE_TOKEN} 固件的 Release（仓库 {repo}）")


def download(url: str, dest: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "weirt-builder-fetch"})
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(req, timeout=180) as resp, open(tmp, "wb") as out:
        shutil.copyfileobj(resp, out)
    tmp.replace(dest)


def verify(dirpath: Path) -> bool:
    sums = dirpath / "SHA256SUMS"
    if not sums.is_file():
        print("没有找到 SHA256SUMS，跳过校验")
        return True
    ok = True
    for line in sums.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        expected = parts[0].lower()
        name = parts[1].lstrip("*")
        name = name[2:] if name.startswith("./") else name
        path = dirpath / name
        if not path.is_file():
            print(f"MISSING: {name}")
            ok = False
            continue
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        good = actual == expected
        print(f"{'OK' if good else 'FAILED'}: {name}")
        ok = ok and good
    return ok


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--release", default="", help="指定 Release tag；默认取最新含 SK-D847N 固件的 Release")
    ap.add_argument("--repo", default=os.environ.get("WEIRT_BUILDER_REPO", DEFAULT_REPO), help="GitHub 仓库 owner/name")
    ap.add_argument("--dir", default=str(Path(__file__).resolve().parent.parent / "firmware"), help="下载目录")
    args = ap.parse_args()
    token = os.environ.get("GITHUB_TOKEN", "")
    rel = choose_release(args.repo, args.release, token)
    tag = rel.get("tag_name", "")
    print(f"选择 Release：{tag}  {rel.get('name', '')}")
    print(f"页面：{rel.get('html_url', '')}")
    out = Path(args.dir)
    out.mkdir(parents=True, exist_ok=True)
    wanted = []
    for a in rel.get("assets", []):
        n = a.get("name", "")
        if n in ("SHA256SUMS", "build.config") or (DEVICE_TOKEN in n and (n.endswith("-initramfs.itb") or n.endswith("-squashfs-sysupgrade.bin"))):
            wanted.append(a)
    wanted.sort(key=lambda a: 0 if a.get("name") == "SHA256SUMS" else 1)
    for a in wanted:
        dest = out / a["name"]
        print(f"下载 {a['name']} ({a.get('size', '?')} bytes)...")
        download(a["browser_download_url"], dest)
    if not verify(out):
        print("SHA256 校验失败！", file=sys.stderr)
        return 1
    print(f"固件已保存到：{out}")
    print("下一步：\n  ./tools/check_firmware.sh" if out.name == "firmware" else "")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
