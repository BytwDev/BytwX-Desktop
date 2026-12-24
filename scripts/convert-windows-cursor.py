#!/usr/bin/env python3
# language: Python 3 (Pillow) · file: BytwX-Desktop/scripts/convert-windows-cursor.py
# Chuyển bộ con trỏ Windows (.cur / .ani) sang theme XCursor chuẩn Linux (X11/XFCE).
#
# Ví dụ:
#   python3 scripts/convert-windows-cursor.py \
#       --zip ~/cursor-concept-3-free.zip --variant dark --name BytwX-Cursor-Dark \
#       --out cursors
#
# Vì sao cần script này: Windows lưu con trỏ trong file .cur (DIB/PNG) và .ani (RIFF nhiều khung),
# còn Linux/X11 dùng định dạng Xcursor ("Xcur": TOC + các ảnh ARGB tiền nhân alpha).
# Script sinh đủ file ảnh (24/32/48/64 px), giữ hotspot + thời lượng khung .ani, rồi
# sao chép ra các tên chuẩn (default, left_ptr, text, wait, size_*...) để mọi toolkit nhận.
#
# Yêu cầu: Python 3 + Pillow (PIL).  Zip gốc không bị sửa; chỉ đọc.

import argparse
import io
import os
import shutil
import struct
import sys
import tempfile
import zipfile

try:
    from PIL import Image
except ImportError:
    print("Thiếu Pillow (PIL). Cài: python3 -m pip install pillow", file=sys.stderr)
    raise SystemExit(2)

XCURSOR_MAGIC = 0x72756358  # "Xcur" little-endian
XCURSOR_FILE_VERSION = 0x00010000
XCURSOR_IMAGE_TYPE = 0xFFFD0002
XCURSOR_IMAGE_VERSION = 1
NOMINAL_SIZES = (24, 32, 48, 64)

# Tên nguồn (trong zip, không đuôi) -> danh sách tên chuẩn X11 cần có
# Mọi tên chuẩn Freedesktop mà GTK/Qt/Electron/Firefox/Chromium có thể hỏi tới.
# Thiếu một cái là app đó tự vẽ con trỏ mặc định của nó (lệch kiểu Windows) —
# vì vậy các bí danh copy/alias/cell/context-menu/zoom-in/zoom-out/vertical-text/
# dnd-copy/dnd-link/dnd-ask/grab/grabbing/not-allowed/col-resize/row-resize/nwse-resize/
# nesw-resize đều phải có file thật trong cursors/.
CURSOR_MAP = {
    "arrow": ["default", "left_ptr", "arrow", "top_left_arrow", "left-arrow",
              "copy", "cell", "context-menu", "zoom-in", "zoom-out", "alias", "dnd-copy"],
    "hand": ["pointer", "hand1", "hand2", "pointing_hand", "dnd-link"],
    "ibeam": ["text", "xterm", "ibeam", "vertical-text"],
    "crosshair": ["crosshair", "cross", "tcross"],
    "help": ["help", "question_arrow", "left_ptr_help", "whats_this", "dnd-ask"],
    "no": ["not-allowed", "forbidden", "crossed_circle", "no-drop", "dnd_no_drop"],
    "nwpen": ["pencil", "draft", "draft_large", "draft_small"],
    "person": ["person"],
    "pin": ["pin"],
    "sizeall": ["move", "size_all", "fleur", "all-scroll", "pointer-move", "dnd-move",
                "grab", "grabbing", "openhand", "closedhand"],
    "sizenesw": ["nesw-resize", "ne-resize", "sw-resize", "size_bdiag"],
    "sizenwse": ["nwse-resize", "nw-resize", "se-resize", "size_fdiag"],
    "sizens": ["ns-resize", "n-resize", "s-resize", "size_ver", "sb_v_double_arrow",
               "row-resize", "split_v", "v_double_arrow"],
    "sizewe": ["ew-resize", "e-resize", "w-resize", "size_hor", "sb_h_double_arrow",
               "col-resize", "split_h", "h_double_arrow"],
    "uparrow": ["up-arrow", "up_arrow", "center_ptr"],
    "wait": ["wait", "watch"],
    "appstarting": ["left_ptr_watch", "progress", "appstarting"],
}

# Kế thừa GIỐNG NHAU ở cả cursor.theme và index.theme (X11 đọc cursor.theme,
# GTK/portal đọc index.theme — lệch nhau từng gây quay về con trỏ mặc định).
# Bibata chỉ là dự phòng khi thiếu tên lạ; Adwaita luôn có trên Ubuntu/Mint.
CURSOR_INHERITS = "Bibata-Modern-Ice,Adwaita"


def parse_cur(blob: bytes):
    """Trả về [(PIL RGBA, (hotspot_x, hotspot_y))] từ file .cur (có thể nhiều kích thước)."""
    if len(blob) < 6:
        raise ValueError("file .cur quá ngắn")
    _reserved, kind, count = struct.unpack_from("<HHH", blob, 0)
    if kind != 2:
        raise ValueError(f"không phải .cur (type={kind})")
    frames = []
    for i in range(count):
        off_dir = 6 + i * 16
        if off_dir + 16 > len(blob):
            break
        w, h, _colors, _res, hx, hy, size, offset = struct.unpack_from("<BBBBHHII", blob, off_dir)
        if offset + size > len(blob):
            continue
        data = blob[offset:offset + size]
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            img = Image.open(io.BytesIO(data)).convert("RGBA")
            if w and h and img.size != (w, h):
                img = img.resize((w, h), Image.Resampling.LANCZOS)
            frames.append((img, (hx, hy)))
            continue
        # DIB: BITMAPINFOHEADER (40 byte) + bảng màu (nếu <= 8bpp) + XOR bitmap + AND mask
        if len(data) < 40:
            continue
        hdr_size = struct.unpack_from("<I", data, 0)[0]
        bi_w, bi_h, _planes, bpp, compression = struct.unpack_from("<iiHHI", data, 4)
        width = abs(bi_w)
        height = abs(bi_h) // 2  # .cur lưu XOR + AND nên biHeight = 2 * chiều cao thật
        if width <= 0 or height <= 0:
            continue
        palette_entries = struct.unpack_from("<I", data, 32)[0]
        if bpp <= 8 and palette_entries == 0:
            palette_entries = 1 << bpp
        pix_off = hdr_size + palette_entries * 4
        row_size = ((width * bpp + 31) // 32) * 4
        if pix_off + row_size * height > len(data):
            continue
        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        px = img.load()
        for row in range(height):
            src_row = height - 1 - row  # DIB lưu từ dưới lên
            base = pix_off + src_row * row_size
            for x in range(width):
                if bpp == 32:
                    b, g, r, a = data[base + x * 4:base + x * 4 + 4]
                elif bpp == 24:
                    b, g, r = data[base + x * 3:base + x * 3 + 3]
                    a = 255
                else:
                    raise ValueError(f"độ sâu màu {bpp}bpp chưa hỗ trợ")
                px[x, row] = (r, g, b, a)
        # Một số .cur 32bpp để alpha = 0 toàn bộ và dùng AND mask; khi đó lấy mask làm alpha
        alpha_min, alpha_max = img.getchannel("A").getextrema()
        mask_off = pix_off + row_size * height
        mask_row = ((width + 31) // 32) * 4
        if alpha_max == 0 and mask_off + mask_row * height <= len(data):
            for row in range(height):
                src_row = height - 1 - row
                base = mask_off + src_row * mask_row
                for x in range(width):
                    bit = (data[base + x // 8] >> (7 - (x % 8))) & 1
                    r, g, b, _a = px[x, row]
                    px[x, row] = (r, g, b, 0 if bit else 255)
        frames.append((img, (hx, hy)))
    if not frames:
        raise ValueError("không đọc được khung ảnh nào từ .cur")
    return frames


def parse_ani(blob: bytes):
    """Trả về [(PIL RGBA, (hx,hy), delay_ms)] từ file .ani (RIFF ACON)."""
    if blob[:4] != b"RIFF" or blob[8:12] != b"ACON":
        raise ValueError("không phải .ani (RIFF/ACON)")
    pos = 12
    frames = []
    rates = []
    default_jiffies = 4
    while pos + 8 <= len(blob):
        cid = blob[pos:pos + 4]
        size = struct.unpack_from("<I", blob, pos + 4)[0]
        chunk = blob[pos + 8:pos + 8 + size]
        pos += 8 + size + (size & 1)
        if cid == b"anih" and len(chunk) >= 36:
            fields = struct.unpack_from("<9I", chunk, 0)
            default_jiffies = fields[7] or 4
        elif cid == b"rate":
            rates = list(struct.unpack_from("<%dI" % (len(chunk) // 4), chunk, 0))
        elif cid == b"LIST" and chunk[:4] == b"fram":
            p = 4
            while p + 8 <= len(chunk):
                sid = chunk[p:p + 4]
                ssize = struct.unpack_from("<I", chunk, p + 4)[0]
                sub = chunk[p + 8:p + 8 + ssize]
                p += 8 + ssize + (ssize & 1)
                if sid == b"icon":
                    for img, hot in parse_cur(sub):
                        frames.append((img, hot))
    if not frames:
        raise ValueError("không đọc được khung .ani")
    result = []
    for i, (img, hot) in enumerate(frames):
        jiffies = rates[i] if i < len(rates) and rates[i] > 0 else default_jiffies
        delay_ms = max(1, int(round(jiffies * 1000.0 / 60.0)))
        result.append((img, hot, delay_ms))
    return result


def premultiply_bytes(img: Image.Image) -> bytes:
    """Xcursor lưu pixel ARGB tiền nhân alpha, mỗi pixel là uint32 little-endian."""
    rgba = img.convert("RGBA")
    raw = rgba.tobytes()  # R,G,B,A cho từng pixel — không dùng getdata() (đã deprecated ở Pillow 14)
    out = bytearray(len(raw))
    for i in range(0, len(raw), 4):
        r, g, b, a = raw[i], raw[i + 1], raw[i + 2], raw[i + 3]
        if a:
            struct.pack_into("<I", out, i, (a << 24) | ((r * a // 255) << 16) |
                             ((g * a // 255) << 8) | (b * a // 255))
    return bytes(out)


def build_xcursor(images) -> bytes:
    """images: [(nominal, PIL RGBA, hx, hy, delay_ms)] -> nội dung file Xcursor."""
    entries = []
    for nominal, img, hx, hy, delay in images:
        w, h = img.size
        hx = max(0, min(w - 1, int(round(hx))))
        hy = max(0, min(h - 1, int(round(hy))))
        pixels = premultiply_bytes(img)
        chunk = struct.pack("<IIIIIIIII", 36, XCURSOR_IMAGE_TYPE, nominal,
                             XCURSOR_IMAGE_VERSION, w, h, hx, hy, int(delay))
        entries.append((nominal, chunk + pixels))
    # Ảnh trong TOC phải xếp theo nominal size tăng dần; cùng size giữ thứ tự khung animation
    entries.sort(key=lambda e: e[0])
    n = len(entries)
    toc_size = 12 * n
    pos = 16 + toc_size
    toc = bytearray()
    body = bytearray()
    for nominal, chunk in entries:
        toc += struct.pack("<III", XCURSOR_IMAGE_TYPE, nominal, pos)
        body += chunk
        pos += len(chunk)
    header = struct.pack("<4sIII", b"Xcur", 16, XCURSOR_FILE_VERSION, n)
    return header + bytes(toc) + bytes(body)


def make_images(frames, sizes=NOMINAL_SIZES):
    """frames: [(PIL RGBA, (hx,hy), delay_ms)] -> ảnh cho từng nominal size."""
    out = []
    base_w, base_h = frames[0][0].size
    for size in sizes:
        for img, (hx, hy), delay in frames:
            if img.size == (base_w, base_h) and (size == base_w) and img.size[0] == img.size[1] == size:
                resized = img
                sx = sy = 1.0
            elif img.size[0] == img.size[1] == size:
                resized = img
                sx = sy = 1.0
            else:
                # giữ tỉ lệ gốc của từng khung, đưa cạnh lớn nhất về nominal size
                ratio = size / float(max(img.size))
                new_size = (max(1, int(round(img.size[0] * ratio))),
                            max(1, int(round(img.size[1] * ratio))))
                resized = img.resize(new_size, Image.Resampling.LANCZOS)
                sx = new_size[0] / float(img.size[0])
                sy = new_size[1] / float(img.size[1])
            out.append((size, resized, hx * sx, hy * sy, delay))
    return out


def parse_xcursor(blob: bytes):
    """Đọc lại file Xcursor để tự kiểm tra (header, TOC, kích thước, hotspot, delay)."""
    if len(blob) < 16:
        raise ValueError("Xcursor quá ngắn")
    magic, header_size, version, ntoc = struct.unpack_from("<4sIII", blob, 0)
    if magic != b"Xcur" or header_size != 16 or version != XCURSOR_FILE_VERSION:
        raise ValueError("header Xcursor sai")
    images = []
    for i in range(ntoc):
        typ, subtype, pos = struct.unpack_from("<III", blob, header_size + i * 12)
        if typ != XCURSOR_IMAGE_TYPE:
            continue
        hsize, itype, isub, iver, w, h, xh, yh, delay = struct.unpack_from("<IIIIIIIII", blob, pos)
        if hsize != 36 or itype != XCURSOR_IMAGE_TYPE or iver != 1 or isub != subtype:
            raise ValueError("chunk ảnh Xcursor sai")
        if pos + 36 + w * h * 4 > len(blob):
            raise ValueError("chunk ảnh Xcursor bị cắt cụt")
        images.append((subtype, w, h, xh, yh, delay))
    if not images:
        raise ValueError("Xcursor không có ảnh")
    return images


def find_source_members(zf: zipfile.ZipFile, variant: str):
    prefix = None
    for name in zf.namelist():
        low = name.lower()
        if f"/{variant.lower()}/" in low.replace("\\", "/"):
            prefix = name.rsplit("/", 1)[0] + "/"
            break
    if prefix is None:
        raise ValueError(f"không thấy thư mục biến thể '{variant}' trong zip")
    members = {}
    for name in zf.namelist():
        if not name.startswith(prefix) or name.endswith("/"):
            continue
        base = os.path.splitext(os.path.basename(name))[0].lower()
        ext = os.path.splitext(name)[1].lower()
        if ext in (".cur", ".ani"):
            members[base] = name
    return members


def convert_theme(zip_path: str, variant: str, name: str, out_root: str):
    theme_dir = os.path.join(out_root, name)
    cursors_dir = os.path.join(theme_dir, "cursors")
    if os.path.isdir(theme_dir):
        shutil.rmtree(theme_dir)
    os.makedirs(cursors_dir, exist_ok=True)

    with zipfile.ZipFile(zip_path) as zf:
        members = find_source_members(zf, variant)
        missing = [src for src in CURSOR_MAP if src not in members]
        if missing:
            raise ValueError("zip thiếu con trỏ nguồn: " + ", ".join(missing))
        # 1) Dựng file đích cho từng tên chuẩn, không dùng symlink để Windows/Linux đều đọc được
        for src, aliases in CURSOR_MAP.items():
            raw = zf.read(members[src])
            if members[src].lower().endswith(".ani"):
                frames = parse_ani(raw)
            else:
                frames = [(img, hot, 40) for img, hot in parse_cur(raw)]
            blob = build_xcursor(make_images(frames))
            info = parse_xcursor(blob)
            # tên nguồn cũng được giữ lại (một số theme/app tham chiếu tên này)
            targets = [src] + [a for a in aliases if a != src]
            for target in targets:
                with open(os.path.join(cursors_dir, target), "wb") as fh:
                    fh.write(blob)
            print(f"  {src:11s} -> {len(targets):2d} tên · {len(info):3d} ảnh · "
                  f"{len(blob) / 1024:.1f} KiB (hotspot {frames[0][1]}, {len(frames)} khung)")

    with open(os.path.join(theme_dir, "cursor.theme"), "w", encoding="utf-8") as fh:
        fh.write(f"[Icon Theme]\nName={name}\nInherits={CURSOR_INHERITS}\n")
    with open(os.path.join(theme_dir, "index.theme"), "w", encoding="utf-8") as fh:
        fh.write(f"[Icon Theme]\nName={name}\nComment=Chuyển từ bộ con trỏ Windows của Bytw "
                 f"({variant}) sang XCursor\nInherits={CURSOR_INHERITS}\n")
    print(f"Đã tạo {theme_dir}: {len(os.listdir(cursors_dir))} file con trỏ")


def main() -> int:
    ap = argparse.ArgumentParser(description="Chuyển .cur/.ani Windows sang theme XCursor Linux")
    ap.add_argument("--zip", required=True, help="đường dẫn file zip bộ con trỏ Windows")
    ap.add_argument("--variant", default="dark", choices=("dark", "light"))
    ap.add_argument("--name", default="BytwX-Cursor-Dark")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "cursors"),
                    help="thư mục gốc chứa theme (mặc định: BytwX-Desktop/cursors)")
    args = ap.parse_args()
    if not os.path.isfile(args.zip):
        print(f"Không thấy file zip: {args.zip}", file=sys.stderr)
        return 2
    out_root = os.path.abspath(args.out)
    os.makedirs(out_root, exist_ok=True)
    try:
        convert_theme(args.zip, args.variant, args.name, out_root)
    except Exception as exc:
        print(f"LỖI chuyển con trỏ: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
