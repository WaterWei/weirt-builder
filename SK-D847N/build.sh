#!/usr/bin/env bash
# SK-D847N 编译触发脚本：调用仓库的 WeiRT Builder GitHub Actions 工作流。
# 用法: ./SK-D847N/build.sh [zwrt_ref]
set -euo pipefail
DEVICE_PROFILE="skyworth_sk-d847n"
REPO="${WEIRT_BUILDER_REPO:-WaterWei/weirt-builder}"
WORKFLOW="weirt-builder.yml"
if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  echo "用法: $0 [zwrt_ref]"
  echo "在 GitHub Actions 上触发 SK-D847N 编译（默认 zwrt_ref=master）。"
  echo "需要已安装并登录 gh CLI；可用 WEIRT_BUILDER_REPO 覆盖目标仓库。"
  exit 0
fi
ZWRT_REF="${1:-${ZWRT_REF:-master}}"
if ! command -v gh >/dev/null 2>&1; then
  echo "找不到 gh CLI，请先安装并执行 gh auth login。" >&2
  exit 1
fi
gh workflow run "$WORKFLOW" --repo "$REPO" --ref main -f "device=$DEVICE_PROFILE" -f "zwrt_ref=$ZWRT_REF"
echo "已触发 SK-D847N 编译（device=${DEVICE_PROFILE}, zwrt_ref=${ZWRT_REF}）"
echo "查看运行: gh run list --repo $REPO --workflow $WORKFLOW --limit 3"
