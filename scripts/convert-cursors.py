#!/usr/bin/env python3
# Chuyển bộ chuột Windows (.cur/.ani) thành theme Xcursor cho Linux.
#   py scripts/convert-cursors.py <thư-mục-nguồn> <tên-theme> <thư-mục-đích-icons>
# Nguồn: mẫu chuột do Bytw cung cấp (Desktop\cursor\light = trắng, dark = đen).
# Xuất:  <icons>/<tên-theme>/index.theme + cursors/<tên X> (định dạng Xcur chuẩn libXcursor).

import io
import os
import shutil
import struct
import sys

from PIL import Image  # Pillow

# Windows cursor name (không đuôi) -> danh sách tên X đích (tên chính đứng đầu,
# còn lại là alias: GHI FILE THẬT copy của tên chính — symlink không đáng tin trên
# Windows; file trùng lặp thì mọi toolkit đều đọc được).
MAPPING = [
    ("arrow",       ["left_ptr", "arrow", "top_left_arrow", "default"]),
    ("help",        ["question_arrow", "help"]),
    ("ibeam",       ["xterm", "ibeam"]),
    ("crosshair",   ["crosshair", "cross", "tcross"]),
    ("no",          ["forbidden", "not-allowed", "crossed_circle", "dnd-no-drop"]),
    ("wait",        ["watch", "wait"]),
    ("appstarting", ["progress", "left_ptr_watch", "half-busy"]),
    ("sizeall",     ["move", "fleur", "dnd-move", "dnd-copy", "grabbing"]),
    ("sizenwse",    ["bd_double_arrow", "nwse-resize", "top_right_corner",
                     "bottom_left_corner"]),
    ("sizenesw",    ["fd_double_arrow", "nesw-resize", "top_left_corner",
                     "bottom_right_corner"]),
    ("sizewe",      ["h_double_arrow", "sb_h_double_arrow", "ew-resize", "right_side",
                     "left_side", "col-resize", "split_h"]),
    ("sizens",      ["v_double_arrow", "sb_v_double_arrow", "ns-resize", "top_side",
                     "bottom_side", "row-resize", "split_v"]),
    ("uparrow",     ["up-arrow", "based_arrow_up"]),
    ("nwpen",       ["pencil", "draft"]),
    ("hand",        ["hand2", "hand1", "pointing_hand", "grab"]),
    ("person",      ["person"]),
]


# ---------------------------------------------------------------- .cur / .ani parsing
def parse_cur(raw: bytes):
    """Trả về (PIL RGBA, xhot, yhot) từ 1 file .cur/.ico."""
    if len(raw) < 22 or struct.unpack_from("<H", raw, 0)[0] != 0:
        raise ValueError("Không phải file CUR/ICO")
    count = struct.unpack_from("<H", raw, 4)[0]
    if count < 1:
        raise ValueError("CUR không có ảnh")
    xhot, yhot = struct.unpack_from("<HH", raw, 10)
    im = Image.open(io.BytesIO(raw)).convert("RGBA")
    # .cur 32px nhưng dir có thể ghi w=h=0 (256): lấy kích thước thực từ PIL
    return im, int(xhot), int(yhot)


def parse_ani(raw: bytes):
    """RIFF/ACON -> [(PIL RGBA, xhot, yhot, delay_ms), ...]."""
    if raw[:4] != b"RIFF" or raw[8:12] != b"ACON":
        raise ValueError("Không phải file ANI")
    pos = 12
    jif_rate = 10          # mặc định ~166ms nếu thiếu anih
    rates = None
    frames = []
    while pos + 8 <= len(raw):
        cid, size = raw[pos:pos + 4], struct.unpack_from("<I", raw, pos + 4)[0]
        data = raw[pos + 8:pos + 8 + size]
        if cid == b"anih" and len(data) >= 32:
            jif_rate = struct.unpack_from("<I", data, 28)[0] or jif_rate
        elif cid == b"rate ":
            n = size // 4
            rates = [struct.unpack_from("<I", data, i * 4)[0] for i in range(n)]
        elif cid == b"LIST" and data[:4] == b"fram":
            ipos = 4
            while ipos + 8 <= len(data):
                icid, isize = data[ipos:ipos + 4], struct.unpack_from("<I", data, ipos + 4)[0]
                if icid == b"icon":
                    im, xh, yh = parse_cur(data[ipos + 8:ipos + 8 + isize])
                    frames.append((im, xh, yh))
                ipos += 8 + isize + (isize & 1)
        pos += 8 + size + (size & 1)
    out = []
    for i, (im, xh, yh) in enumerate(frames):
        jif = rates[i] if rates and i < len(rates) else jif_rate
        out.append((im, xh, yh, max(10, int(round(jif * 1000.0 / 60.0)))))
    return out


# ---------------------------------------------------------------- Xcursor writing
# Magic phải là ASCII "Xcur" (58 63 75 72) trên đĩa — libXcursor từ chối mọi giá trị khác.
XCURSOR_MAGIC = b"Xcur"
TOC_IMAGE = 0xFFFD0002


def write_xcursor(path: str, frames) -> None:
    """frames: [(w,h,xhot,yhot,delay_ms,rgba_bytes_ARGB_LE)] — ghi đúng định dạng libXcursor:
    file header 16B (magic, header=16, version=65536, ntoc) + TOC 12B/mục + chunk ảnh:
    ChunkHeader 16B (header=36, type, subtype=nominal, version=1) + ImageHeader 20B
    (width, height, xhot, yhot, delay-ms) + pixels CARD32 0xAARRGGBB little-endian."""
    frames = sorted(frames, key=lambda f: max(f[0], f[1]))
    offset = 16 + 12 * len(frames)
    toc = b""
    chunks = b""
    for (w, h, xh, yh, delay, px) in frames:
        nominal = max(w, h)
        toc += struct.pack("<III", TOC_IMAGE, nominal, offset)
        chunk = struct.pack("<IIII", 36, TOC_IMAGE, nominal, 1)
        chunk += struct.pack("<IIIII", w, h, xh, yh, delay)
        chunk += px
        chunks += chunk
        offset += len(chunk)
    data = struct.pack("<4sIII", XCURSOR_MAGIC, 16, 65536, len(frames)) + toc + chunks
    with open(path, "wb") as fh:
        fh.write(data)


def rgba_to_argb_le(im: Image.Image) -> bytes:
    """PIL RGBA (R,G,B,A per byte) -> pixels CARD32 0xAARRGGBB little-endian (B,G,R,A trên đĩa)."""
    out = bytearray()
    for r, g, b, a in im.getdata():
        out += struct.pack("<I", (a << 24) | (r << 16) | (g << 8) | b)
    return bytes(out)


# ---------------------------------------------------------------- main
def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    src, theme, icons_dir = sys.argv[1:4]
    dst = os.path.join(icons_dir, theme, "cursors")
    os.makedirs(dst, exist_ok=True)
    alias_pairs = []   # (alias, tên chính)
    for win_name, x_names in MAPPING:
        for ext in (".cur", ".ani"):
            f = os.path.join(src, win_name + ext)
            if not os.path.isfile(f):
                continue
            raw = open(f, "rb").read()
            try:
                if ext == ".cur":
                    im, xh, yh = parse_cur(raw)
                    frames = [(im, xh, yh, 50)]
                else:
                    frames = parse_ani(raw)
                if not frames:
                    continue
                primary = x_names[0]
                payloads = []
                for im, xh, yh, delay in frames:
                    payloads.append((im.width, im.height, xh, yh, delay,
                                     rgba_to_argb_le(im)))
                write_xcursor(os.path.join(dst, primary), payloads)
                alias_pairs.extend((a, primary) for a in x_names[1:])
                print(f"  {win_name}{ext} -> {primary} "
                      f"({len(payloads)} frame, {payloads[0][0]}px)")
            except Exception as exc:  # noqa: BLE001
                print(f"  [!] bỏ qua {win_name}{ext}: {exc}")
            break
    # Alias = file thật copy của tên chính (đáng tin trên mọi filesystem)
    for a, primary in alias_pairs:
        lpath = os.path.join(dst, a)
        if not os.path.lexists(lpath):
            shutil.copyfile(os.path.join(dst, primary), lpath)
    inherits = {"BytwX-White": "Bibata-Modern-Ice",
                "BytwX-Black": "Bibata-Modern-Black"}.get(theme, "Adwaita")
    with open(os.path.join(icons_dir, theme, "index.theme"), "w", encoding="utf-8") as fh:
        fh.write(f"[Icon Theme]\nName={theme}\n"
                 f"Comment=BytwX cursor theme (chuyển từ mẫu .cur/.ani do Bytw cung cấp)\n"
                 f"Inherits={inherits}\n")
    print(f"Xong: {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
