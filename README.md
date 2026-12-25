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
- Icon mặc định: `Win11` / `Win11-dark` (Win11-icon-theme, GPL-3.0) — `Fluent` / `Fluent-dark` làm dự phòng. Con trỏ: `Bibata-Modern-Ice` (có sẵn trong gói `mint-cursor-themes` của ISO Mint 27 — KHÔNG cài `bibata-cursor-theme` vì xung đột file).
- Font: **Be Vietnam Pro** 10 (tiêu đề cửa sổ Bold 10), terminal giữ **JetBrains Mono**.
- Đổi Sáng/Tối: `bytwx-layout dark` hoặc `bytwx-layout light`.

## Cách làm việc

- Sửa cấu hình ở đây rồi commit — `BytwX-OS/scripts/build.sh` chép toàn bộ vào rootfs khi build ISO.
- Chỉ dùng ảnh/icon có giấy phép hợp lệ hoặc tự tạo.
- CI kiểm tra: `bash -n`, XML parse, **ngữ nghĩa panel** (mỗi ID trong `plugin-ids` phải có
  đúng 1 khai báo `plugin-N`; cấm `mintwelcome` trong favorites), `py_compile` scripts/,
  theme con trỏ tồn tại, và gitleaks.
- Kiểm tra nhanh trước khi commit:

```bash
bash -n scripts/*
python3 scripts/check-panel-xml.py layouts/*.xml
python3 -m py_compile scripts/*.py
```
