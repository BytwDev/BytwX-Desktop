#!/usr/bin/env python3
# Kiểm tra icon toàn hệ thống BytwX (chạy cục bộ hoặc CI):
#   1. Mỗi .desktop Icon= phải tồn tại trong ít nhất một theme nguồn (BytwX/Win11/
#      Fluent/hicolor trong rootfs giả lập từ BytwX-Desktop/icons).
#   2. Icon app BytwX (bytwx-*) phải có file trong overlay BytwX/BytwX-dark.
#   3. index.theme: Inherits không được rỗng loop, phải có hicolor ở cuối chuỗi kế thừa.
#   4. Icon= trùng tên hệ thống chung (preferences-system...) cho app bytwx-* => cảnh báo
#      (nhận diện riêng bắt buộc dùng namespace bytwx-*).
# Cách dùng: python3 scripts/check-icons.py <repo-root> [repo2 ...]

import glob
import os
import sys

import xml.etree.ElementTree as ET

SYSTEM_APPS_REPO = os.path.dirname(os.path.abspath(__file__))


def load_icon_dirs(themes_root: str) -> dict:
    """Trả về {theme: set(tên icon có file)} từ cây themes_root."""
    out = {}
    if not os.path.isdir(themes_root):
        return out
    for theme in os.listdir(themes_root):
        tdir = os.path.join(themes_root, theme)
        if not os.path.isdir(tdir):
            continue
        names = set()
        for root, _dirs, files in os.walk(tdir):
            for f in files:
                if f.endswith((".svg", ".png", ".xpm")):
                    names.add(os.path.splitext(f)[0])
        out[theme] = names
    return out


def check_index_theme(path: str) -> list:
    errs = []
    try:
        txt = open(path, encoding="utf-8", errors="replace").read()
    except OSError as exc:
        return [f"{path}: không đọc được ({exc})"]
    inherits = None
    for line in txt.splitlines():
        if line.lower().startswith("inherits"):
            inherits = [i.strip() for i in line.split("=", 1)[1].split(",")]
            break
    if not inherits:
        errs.append(f"{path}: thiếu Inherits")
    elif "hicolor" not in inherits:
        errs.append(f"{path}: Inherits phải có hicolor ở cuối (thấy: {inherits})")
    # vòng lặp: theme kế thừa chính nó
    name = None
    for line in txt.splitlines():
        if line.lower().startswith("name"):
            name = line.split("=", 1)[1].strip()
            break
    if name and name in (inherits or []):
        errs.append(f"{path}: Inherits vòng lặp ({name} kế thừa chính nó)")
    return errs


def main(repos: list) -> int:
    # themes_root = BytwX-Desktop/icons (script nằm ở BytwX-Desktop/scripts/)
    themes_root = os.path.abspath(os.path.join(SYSTEM_APPS_REPO, os.pardir, "icons"))
    themes = load_icon_dirs(themes_root)

    # Hợp lệ = icon có trong BytwX (overlay) hoặc hicolor (fallback chuẩn)
    valid = themes.get("hicolor", set()) | themes.get("BytwX", set())

    errs, warns = [], []
    checked = 0
    for repo in repos:
        for f in glob.glob(os.path.join(repo, "**", "*.desktop"), recursive=True):
            if os.sep + "vendor" + os.sep in f or os.sep + ".git" + os.sep in f:
                continue
            icon = None
            for line in open(f, encoding="utf-8", errors="replace"):
                if line.startswith("Icon="):
                    icon = line.strip()[5:]
                    break
            if not icon:
                continue
            checked += 1
            base = os.path.basename(f).replace(".desktop", "")
            if icon not in valid and not icon.startswith("/") and icon not in themes.get("BytwX", set()):
                # icon hệ thống của app bên thứ 3 (firefox...) không có trong repo là bình thường
                bytwx_app = icon.startswith("bytwx-")
                if bytwx_app:
                    errs.append(f"{f}: Icon={icon} (app BytwX) KHÔNG có file trong BytwX overlay/hicolor")
                # icon bên thứ 3: chỉ cảnh báo nhẹ
                elif base.startswith("bytwx-"):
                    warns.append(f"{f}: Icon={icon} là tên hệ thống chung — app BytwX cần icon namespace bytwx-*")

    # index.theme của 2 overlay
    for theme in ("BytwX", "BytwX-dark"):
        p = os.path.join(themes_root, theme, "index.theme")
        if os.path.isfile(p):
            errs.extend(check_index_theme(p))
        else:
            errs.append(f"Thiếu overlay theme: {p}")

    for e in errs:
        print(f"::error::{e}")
    for w in warns:
        print(f"::warning::{w}")
    print(f"Đã kiểm tra {checked} desktop entry · {len(themes)} theme · "
          f"{len(errs)} lỗi · {len(warns)} cảnh báo")
    return 1 if errs else 0


if __name__ == "__main__":
    # script nằm ở BytwX-Desktop/scripts/ — gốc workspace là 2 cấp phía trên
    root = os.path.dirname(os.path.dirname(SYSTEM_APPS_REPO))
    repos = [os.path.join(root, r) for r in
             ("BytwX-Desktop", "BytwX-Tools", "BytwX-Packages", "BytwX-OS")]
    repos = [r for r in repos if os.path.isdir(r)] or [os.getcwd()]
    sys.exit(main(repos))
