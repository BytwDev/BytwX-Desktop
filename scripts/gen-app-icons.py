#!/usr/bin/env python3
# Sinh bộ icon app BytwX (namespace bytwx-*) dạng SVG — phong cách thống nhất:
#   huy hiệu lục giác bo (nhãn hiệu BytwX) + glyph trắng nét tròn, lưới 100×100.
# Đây là sinh tham số (không phải vẽ tay từng file): mọi icon cùng tỷ lệ, stroke,
# màu — đổi accent một chỗ là cả bộ đổi theo.
# Kết quả ghi vào: icons/BytwX/scalable/apps/ + icons/BytwX-dark/scalable/apps/
#   (theme overlay: BytwX Inherits=Win11,hicolor · BytwX-dark Inherits=Win11-dark,hicolor)

import os
import sys

ACCENT = "#0067C0"       # Fluent Light accent (brand)
ACCENT_DARK = "#3B82C4"  # viền tối hơn một chút cho chiều sâu
ACCENT_DARK_MODE = "#4AA3E0"  # bản dark mode nền #202020

# Glyph lib: mỗi glyph là danh sách phần tử SVG (stroke trắng, không fill)
# Tọa độ trong viewBox 100×100, vùng vẽ an toàn 22..78.


def g_sliders():
    out = []
    for i, y in enumerate((34, 50, 66)):
        out.append(f'<line x1="26" y1="{y}" x2="74" y2="{y}"/>')
        cx = (38, 62, 50)[i]
        out.append(f'<circle cx="{cx}" cy="{y}" r="7" fill="white" stroke="none"/>')
    return out


def g_shield():
    return ['<path d="M50 24 L70 32 V48 C70 62 61 71 50 76 C39 71 30 62 30 48 V32 Z"/>',
            '<path d="M42 49 L48 56 L59 42"/>']


def g_refresh():
    return ['<path d="M68 42 A22 22 0 1 0 72 58"/>',
            '<path d="M68 30 L68 44 L54 44"/>']


def g_wrench():
    return ['<circle cx="62" cy="38" r="11"/>',
            '<line x1="54" y1="46" x2="34" y2="66"/>',
            '<circle cx="62" cy="38" r="4" fill="white" stroke="none"/>']


def g_restore():
    return ['<path d="M36 40 A20 20 0 1 1 32 54"/>',
            '<path d="M36 28 L36 42 L22 42"/>',
            '<line x1="50" y1="42" x2="50" y2="52"/>',
            '<path d="M50 52 L58 58"/>']


def g_archive():
    return ['<rect x="28" y="30" width="44" height="10" rx="2"/>',
            '<path d="M32 40 V68 A4 4 0 0 0 36 72 H64 A4 4 0 0 0 68 68 V40"/>',
            '<line x1="44" y1="50" x2="56" y2="50"/>']


def g_broom():
    return ['<line x1="64" y1="26" x2="46" y2="50"/>',
            '<path d="M44 48 L34 66 L52 70 Z"/>',
            '<line x1="36" y1="74" x2="50" y2="76"/>']


def g_info():
    return ['<circle cx="50" cy="50" r="24"/>',
            '<circle cx="50" cy="38" r="3" fill="white" stroke="none"/>',
            '<line x1="50" y1="46" x2="50" y2="64"/>']


def g_flag():
    return ['<line x1="36" y1="24" x2="36" y2="76"/>',
            '<path d="M36 28 H68 L58 40 L68 52 H36"/>']


def g_startapp():
    return ['<circle cx="50" cy="50" r="24"/>',
            '<path d="M44 38 L62 50 L44 62 Z" fill="white" stroke="none"/>']


def g_uninstall():
    return ['<rect x="32" y="34" width="36" height="36" rx="4"/>',
            '<line x1="40" y1="26" x2="60" y2="26"/>',
            '<line x1="42" y1="46" x2="58" y2="58"/>',
            '<line x1="58" y1="46" x2="42" y2="58"/>']


def g_boost():
    return ['<path d="M28 62 A24 24 0 1 1 72 62"/>',
            '<line x1="50" y1="62" x2="62" y2="44"/>',
            '<circle cx="50" cy="62" r="4" fill="white" stroke="none"/>']


def g_exehelper():
    return ['<rect x="26" y="30" width="48" height="34" rx="3"/>',
            '<line x1="26" y1="38" x2="74" y2="38"/>',
            '<path d="M50 48 V64 M50 64 L44 58 M50 64 L56 58"/>']


def g_focus():
    return ['<circle cx="50" cy="50" r="22"/>',
            '<circle cx="50" cy="50" r="4" fill="white" stroke="none"/>',
            '<line x1="50" y1="20" x2="50" y2="30"/>',
            '<line x1="50" y1="70" x2="50" y2="80"/>',
            '<line x1="20" y1="50" x2="30" y2="50"/>',
            '<line x1="70" y1="50" x2="80" y2="50"/>']


def g_ocr():
    return ['<rect x="28" y="26" width="36" height="44" rx="3"/>',
            '<line x1="36" y1="38" x2="56" y2="38"/>',
            '<line x1="36" y1="48" x2="52" y2="48"/>',
            '<circle cx="58" cy="60" r="9"/>',
            '<line x1="65" y1="67" x2="74" y2="76"/>']


def g_lock():
    return ['<rect x="32" y="46" width="36" height="28" rx="5"/>',
            '<path d="M38 46 V38 A12 12 0 0 1 62 38 V46"/>',
            '<circle cx="50" cy="58" r="4" fill="white" stroke="none"/>']


def g_recordscreen():
    return ['<rect x="26" y="30" width="48" height="34" rx="4"/>',
            '<line x1="40" y1="72" x2="60" y2="72"/>',
            '<line x1="50" y1="64" x2="50" y2="72"/>',
            '<circle cx="50" cy="47" r="8" fill="white" stroke="none"/>']


def g_shortcuts():
    return ['<rect x="24" y="38" width="52" height="26" rx="4"/>',
            '<line x1="32" y1="46" x2="36" y2="46"/><line x1="40" y1="46" x2="44" y2="46"/>',
            '<line x1="48" y1="46" x2="52" y2="46"/><line x1="56" y1="46" x2="60" y2="46"/>',
            '<line x1="40" y1="56" x2="60" y2="56"/>']


def g_snap():
    return ['<rect x="26" y="26" width="22" height="22" rx="3"/>',
            '<rect x="52" y="26" width="22" height="22" rx="3"/>',
            '<rect x="26" y="52" width="22" height="22" rx="3"/>',
            '<rect x="52" y="52" width="22" height="22" rx="3"/>',
            '<line x1="63" y1="30" x2="63" y2="40"/>',
            '<line x1="58" y1="35" x2="68" y2="35"/>']


def g_widgets():
    return ['<rect x="28" y="28" width="20" height="20" rx="4"/>',
            '<rect x="52" y="28" width="20" height="20" rx="4"/>',
            '<rect x="28" y="52" width="20" height="20" rx="4"/>',
            '<path d="M52 52 H72 V72 H52 Z"/>',
            '<line x1="56" y1="62" x2="68" y2="62"/>']


def g_wifiqr():
    return ['<path d="M32 46 A26 26 0 0 1 68 46"/>',
            '<path d="M38 54 A18 18 0 0 1 62 54"/>',
            '<circle cx="50" cy="64" r="3" fill="white" stroke="none"/>',
            '<rect x="64" y="62" width="10" height="10" fill="white" stroke="none"/>']


def g_update2():
    return g_refresh()


APPS = {
    "bytwx-center":      g_sliders,
    "bytwx-security":    g_shield,
    "bytwx-update":      g_refresh,
    "bytwx-doctor":      g_wrench,
    "bytwx-restore":     g_restore,
    "bytwx-profile":     g_archive,
    "bytwx-clean":       g_broom,
    "bytwx-info":        g_info,
    "bytwx-firstboot":   g_flag,
    "bytwx-startup":     g_startapp,
    "bytwx-uninstaller": g_uninstall,
    "bytwx-boost":       g_boost,
    "bytwx-exe-helper":  g_exehelper,
    "bytwx-focus":       g_focus,
    "bytwx-ocr":         g_ocr,
    "bytwx-privacy":     g_lock,
    "bytwx-record-screen": g_recordscreen,
    "bytwx-shortcuts":   g_shortcuts,
    "bytwx-snap":        g_snap,
    "bytwx-widgets":     g_widgets,
    "bytwx-wifi-qr":     g_wifiqr,
}

HEX = ("M50 4 L88 26 V74 L50 96 L12 74 V26 Z")


def hex_svg(accent, edge, glyph_elems):
    glyph = "\n    ".join(glyph_elems)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{accent}"/>
      <stop offset="1" stop-color="{edge}"/>
    </linearGradient>
  </defs>
  <path d="{HEX}" fill="url(#bg)"/>
  <g stroke="white" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none">
    {glyph}
  </g>
</svg>
"""


def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    icons = os.path.join(base, "icons")
    made = 0
    for theme, accent, edge in (
        ("BytwX", ACCENT, ACCENT_DARK),
        ("BytwX-dark", ACCENT_DARK_MODE, ACCENT),
    ):
        d = os.path.join(icons, theme, "scalable", "apps")
        os.makedirs(d, exist_ok=True)
        for name, glyph_fn in APPS.items():
            with open(os.path.join(d, f"{name}.svg"), "w", encoding="utf-8") as fh:
                fh.write(hex_svg(accent, edge, glyph_fn()))
            made += 1
    print(f"Đã sinh {made} icon app ({len(APPS)} app × 2 theme: BytwX, BytwX-dark)")


if __name__ == "__main__":
    sys.exit(main())
