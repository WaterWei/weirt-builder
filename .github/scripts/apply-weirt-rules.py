#!/usr/bin/env python3
"""Apply WeiRT customization rules to a checked-out ZWRT source tree.

All customizations are value-agnostic, idempotent replacement rules, so the
same rules re-apply to newer upstream ZWRT revisions (and therefore their
latest kernel/package configs) at every build. If an upstream change makes
a rule unmatchable, this script fails loudly instead of silently reverting
to the old branding/config.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path


def fail(message: str) -> None:
    print(f"[weirt-rules] ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def replace(root: Path, relpath: str, pattern: str, replacement: str, description: str,
            flags: int = re.MULTILINE, expect: int = 1) -> None:
    path = root / relpath
    if not path.is_file():
        fail(f"{description}: missing file {relpath}")
    text = path.read_text(encoding="utf-8")
    new_text, count = re.subn(pattern, replacement, text, flags=flags)
    if count != expect:
        fail(f"{description}: expected {expect} match(es) in {relpath}, got {count}; upstream layout changed")
    if new_text != text:
        path.write_text(new_text, encoding="utf-8")
    print(f"[weirt-rules] ok: {description} ({relpath}, {count} match)")


def require(root: Path, relpath: str, pattern: str, description: str, flags: int = re.MULTILINE) -> None:
    path = root / relpath
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    if not re.search(pattern, text, flags):
        fail(f"post-check failed: {description} ({relpath})")


def pick_existing(root: Path, candidates: list[str], needle: str, description: str) -> str:
    """Pick the first upstream file that carries the expected content."""
    for relpath in candidates:
        path = root / relpath
        if path.is_file():
            try:
                if needle in path.read_text(encoding="utf-8"):
                    return relpath
            except UnicodeDecodeError:
                pass
    fail(f"{description}: none of {candidates} contains the expected marker")


def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: apply-weirt-rules.py <zwrt-tree>")
    root = Path(sys.argv[1]).resolve()
    if not (root / "Makefile").is_file() or not (root / "package").is_dir():
        fail(f"{root} does not look like a ZWRT source tree")

    # Firmware description shown by LuCI: "$distversion / $luci branch".
    # Drop the revision-code suffix (%C) so it renders exactly "WeiRT 25.12".
    replace(root, "package/base-files/files/etc/openwrt_release",
            r"^DISTRIB_DESCRIPTION=.*$", "DISTRIB_DESCRIPTION='%D %V'",
            "firmware description in /etc/openwrt_release")
    # Upstream moved the real os-release file from /etc/os-release to
    # /usr/lib/os-release (with /etc/os-release becoming a pointer). Accept both.
    os_release = pick_existing(root, [
        "package/base-files/files/usr/lib/os-release",
        "package/base-files/files/etc/os-release",
    ], "OPENWRT_RELEASE=", "os-release template")
    replace(root, os_release,
            r"^OPENWRT_RELEASE=.*$", 'OPENWRT_RELEASE="%D %V"',
            "firmware description in os-release")

    # Design theme top-left brand anchor: replace whatever is inside <a class="brand">...</a>.
    replace(root, "package/fxfall/luci-theme-design/ucode/template/themes/design/header.ut",
            r'(<a\b[^>]*\bclass="[^"]*\bbrand\b[^"]*"[^>]*>).*?(</a>)',
            r'\1WeiRT\2', "LuCI header brand",
            flags=re.MULTILINE | re.DOTALL)

    # Prism defaults: use the bundled sing-box-zte core, managed as a local/custom binary.
    replace(root, "package/fxfall/luci-app-prism/root/etc/config/prism",
            r"^([ \t]*option[ \t]+core_type[ \t]+).*$", r"\1'singbox'",
            "Prism default core_type")
    replace(root, "package/fxfall/luci-app-prism/root/etc/config/prism",
            r"^([ \t]*option[ \t]+core_mode[ \t]+).*$", r"\1'custom'",
            "Prism default core_mode")

    # Default hostname used by config_generate for fresh configurations.
    replace(root, "package/base-files/files/bin/config_generate",
            r"^([ \t]*set[ \t]+system\.@system\[-1\]\.hostname=)'[^']*'[ \t]*$",
            r"\1'WeiRT'", "default system hostname")

    # First-boot hook: existing /etc/config/system is preserved by sysupgrade, so
    # apply the new hostname once after flashing (uci-defaults removes itself).
    hook = root / "files/etc/uci-defaults/99-weirt-hostname"
    hook.parent.mkdir(parents=True, exist_ok=True)
    hook.write_text(
        "#!/bin/sh\n"
        "# WeiRT hostname: also covers configs preserved across sysupgrade.\n"
        "if [ \"$(uci -q get system.@system[0].hostname 2>/dev/null)\" != \"WeiRT\" ]; then\n"
        "\tuci -q set system.@system[0].hostname='WeiRT'\n"
        "\tuci -q commit system\n"
        "\techo WeiRT > /proc/sys/kernel/hostname 2>/dev/null || true\n"
        "fi\n"
        "exit 0\n",
        encoding="utf-8",
    )
    hook.chmod(0o755)
    print("[weirt-rules] ok: first-boot hostname hook (files/etc/uci-defaults/99-weirt-hostname)")

    # Post-checks: make sure the generated/replaced content is what we intended.
    require(root, "package/base-files/files/etc/openwrt_release",
            r"^DISTRIB_DESCRIPTION='%D %V'$", "openwrt_release description")
    require(root, os_release,
            r'^OPENWRT_RELEASE="%D %V"$', "os-release description")
    require(root, "package/fxfall/luci-theme-design/ucode/template/themes/design/header.ut",
            r">WeiRT</a>", "LuCI header brand", flags=re.MULTILINE | re.DOTALL)
    require(root, "package/fxfall/luci-app-prism/root/etc/config/prism",
            r"^[ \t]*option[ \t]+core_type[ \t]+'singbox'", "Prism core_type")
    require(root, "package/fxfall/luci-app-prism/root/etc/config/prism",
            r"^[ \t]*option[ \t]+core_mode[ \t]+'custom'", "Prism core_mode")
    require(root, "package/base-files/files/bin/config_generate",
            r"hostname='WeiRT'", "default system hostname")
    if not (hook.is_file() and (hook.stat().st_mode & 0o111)):
        fail("post-check failed: hostname uci-defaults hook is not executable")
    print("[weirt-rules] all rules applied")


if __name__ == "__main__":
    main()
