# BytwX-Desktop

Giao diện BytwX trên XFCE: theme, icon, panel, phím tắt, hình nền, màn hình đăng nhập.

## Cấu trúc

```text
BytwX-Desktop/
├── xfce-settings/          # xfconf chép vào /etc/skel/.config (panel, desktop, xfwm4, xsettings…)
├── layouts/                # 3 bố cục taskbar: win11, win11-docklike, traditional (bytwx-layout)
├── scripts/                # bytwx-layout (bố cục + Sáng/Tối), bytwx-effects, check-panel-xml.py, convert-cursors.py
├── configs/                # bytwx-palette*.css, picom v12 (Nhẹ / Mượt / Kính mờ)
├── icons/BytwX-White|Black/ # theme con trỏ riêng của BytwX (mặc định TRẮNG)
├── lightdm/                # slick-greeter.conf
├── wallpaper/, branding/   # hình nền, logo, splash boot
└── skel/                   # Desktop, Templates cho user mới
```

## Giao diện

- Theme: **`BytwX-Fluent-Light` mặc định** / `BytwX-Fluent-Dark` (build từ Fluent-gtk-theme khi build ISO).
- Icon mặc định: `Win11` / `Win11-dark` (Win11-icon-theme, GPL-3.0) — `Fluent` / `Fluent-dark` làm dự phòng.
- Con trỏ: **`BytwX-White` (mặc định) / `BytwX-Black`** — chuyển từ mẫu `.cur/.ani` do Bytw cung cấp
  bằng `scripts/convert-cursors.py` (có `watch`/`progress` 16 frame động); fallback `Bibata-Modern-Ice`
  (từ `mint-cursor-themes` của ISO — KHÔNG cài `bibata-cursor-theme` vì xung đột file).
- Font: **Be Vietnam Pro** 10 (tiêu đề cửa sổ Bold 10), terminal giữ **JetBrains Mono**.
- Đổi Sáng/Tối: `bytwx-layout light` / `bytwx-layout dark` — đồng bộ theme + icon
  (White/Black theo mode) + `color-scheme` + taskbar + LightDM.
- Hiệu ứng: `bytwx-effects light | smooth | blur` — picom **v12 native animations**
  (appear/disappear 150ms, `unredir-if-possible`); máy ảo KHÔNG tự bật
  (override: `BYTWX_EFFECTS_ALLOW_VM=1`). Blur CHỈ áp terminal/panel/thông báo/Whisker.
- Accessibility: focus ring bằng accent khi điều hướng bàn phím (Tab) + scrollbar mảnh tự mờ.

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

## Quyết định đang chờ Bytw + bằng chứng runtime

- **Taskbar Light Mode**: nền sáng mờ (hiện tại) hay nền tối làm brand element —
  so sánh trong `BytwX-OS/docs/UI-TEST-CHECKLIST.md` (mục Quyết định).
- **Bằng chứng render**: config xanh không đủ — chụp bộ screenshot chuẩn theo
  `BytwX-OS/docs/UI-TEST-CHECKLIST.md` trên VirtualBox rồi lưu vào `docs/screenshots/`.
