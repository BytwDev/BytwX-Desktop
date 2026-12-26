#!/usr/bin/env python3
# Kiểm tra NGỮ NGHĨA file layout taskbar của BytwX (chạy trong CI Desktop):
#   1. Mỗi ID trong plugin-ids phải có ĐÚNG 1 khai báo plugin-N — và ngược lại.
#   2. favorites không được còn mintwelcome.desktop (đã gỡ khỏi bộ BytwX).
# Lưu ý: giá trị xfconf nằm ở ATTRIBUTE value= (phần tử <value type="int" value="9"/>),
# KHÔNG phải text của phần tử — sai chỗ này là check bắt oan mọi thứ.
import sys

import xml.etree.ElementTree as ET


def check(path: str) -> list[str]:
    errs = []
    root = ET.parse(path).getroot()
    pid = next((p for p in root.iter("property") if p.get("name") == "plugin-ids"), None)
    ids = [v.get("value") for v in pid.findall("value")] if pid is not None else []
    declared = [p.get("name") for p in root.iter("property")
                if (p.get("name") or "").startswith("plugin-")
                and (p.get("type") or "") == "string"]
    missing = [i for i in ids if f"plugin-{i}" not in declared]
    if missing:
        errs.append(f"plugin-ids chứa nhưng không khai báo: {missing}")
    dup = sorted({n for n in declared if declared.count(n) > 1})
    if dup:
        errs.append(f"khai báo plugin trùng lặp: {dup}")
    orphan = [n for n in declared if n.split("-")[-1] not in ids]
    if orphan:
        errs.append(f"khai báo plugin không có trong plugin-ids: {orphan}")
    if any(v.get("value") == "mintwelcome.desktop" for v in root.iter("value")):
        errs.append("favorites vẫn còn mintwelcome.desktop — đã gỡ khỏi bộ BytwX")
    return errs


def main(argv: list[str]) -> int:
    fail = 0
    for path in argv[1:]:
        errs = check(path)
        if errs:
            for e in errs:
                print(f"::error::{path}: {e}")
            fail = 1
        else:
            print(f"OK: {path}")
    return fail


if __name__ == "__main__":
    sys.exit(main(sys.argv))
