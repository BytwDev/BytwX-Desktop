# BytwX-Desktop

Giao diện BytwX trên XFCE: theme, icon, panel, phím tắt, hình nền, màn hình đăng nhập.

## Cấu trúc

```text
BytwX-Desktop/
├── xfce-settings/          # xfconf chép vào /etc/skel/.config (panel, desktop, xfwm4, xsettings…)
├── layouts/                # 3 bố cục taskbar: win11, win11-docklike, traditional (bytwx-layout)
├── scripts/                # bytwx-layout (đổi bố cục + Sáng/Tối), bytwx-effects, bytwx-desktop-fallback
├── configs/                # bytwx-palette*.css, picom (preset Nhẹ / Mượt / Kính mờ)
├── lightdm/                # slick-greeter.conf
├── wallpaper/, branding/   # hình nền, logo, splash boot
└── skel/                   # Desktop, Templates cho user mới
```

## Giao diện

- Theme: `BytwX-Fluent-Dark` / `BytwX-Fluent-Light` (build từ Fluent-gtk-theme khi build ISO).
- Icon: `Fluent-dark` / `Fluent`. Con trỏ: `Bibata-Modern-Ice` (gói `bibata-cursor-theme`, GPL-3.0).
- Font: **Be Vietnam Pro** 10 (tiêu đề cửa sổ Bold 10), terminal giữ **JetBrains Mono**.
- Đổi Sáng/Tối: `bytwx-layout dark` hoặc `bytwx-layout light`.

## Cách làm việc

- Sửa cấu hình ở đây rồi commit — `BytwX-OS/scripts/build.sh` chép toàn bộ vào rootfs khi build ISO.
- Chỉ dùng ảnh/icon có giấy phép hợp lệ hoặc tự tạo.
- Kiểm tra XML sau khi sửa:

```bash
python3 -c "import xml.etree.ElementTree as ET; ET.parse('xfce-settings/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml')"
```
