# BytwX — Báo cáo Audit Icon Theme & Application Branding

> Audit tại **đúng commit ghim** trong `BytwX-OS/config/sources.lock`
> (không audit main rồi suy ra phiên bản ISO):
> - Win11-icon-theme `a5b460a407da143b32f19a503d7fcebb3edf2371` — GPL-3.0
> - Fluent-icon-theme `c8a244f571ef8fb47812bdc9dbce76546cedce69` — GPL-3.0
> - BytwX-Desktop `240476e…` (overlay BytwX + icon app namespaced)
>
> Phân loại trạng thái: **OK** (đã xác minh nguồn) · **REVIEW-VM** (cần xác nhận hình
> ảnh render thật trên VM — không kết luận từ source) · **N/A**.

## 1. Phân loại nguồn từng asset

| Loại asset | Nguồn | Ghi chú |
|---|---|---|
| Icon theme nền | Win11-icon-theme (ghim) + Fluent (dự phòng) | Cài từ clone ghim trong build.sh, KHÔNG commit vào repo |
| Icon app BytwX | `BytwX`/`BytwX-dark` overlay (BytwX-Desktop/icons) — sinh tham số `gen-app-icons.py` | Namespace `bytwx-*`, 21 app × 2 theme |
| Icon upstream app | firefox, thunar, xed, terminal… | Đi kèm gói APT của app — BytwX không can thiệp |
| Logo thương hiệu | `branding/logo/bytwx-logo*` (đen/trắng) + `distributor-logo` + `start-here` | 1 logo 6 thanh lục giác, 2 bản màu |
| Fallback | `hicolor` (có bản copy bytwx-* để fallback đúng cả khi đổi theme) | Chuẩn Freedesktop |

## 2. Coverage đo được tại commit ghim (31 tên icon đang dùng)

| Kết quả | Số lượng | Chi tiết |
|---|---|---|
| Cả Win11 + Fluent đều có | **26** | firefox, system-file-manager, security-high… (danh sách đầy đủ xem script audit) |
| Chỉ Win11 có | **3** | `system-file-manager`, `utilities-terminal`, `preferences-desktop-wallpaper` |
| Cả hai THIẾU | **2** | `user-info`, `avatar-default` — code Center đã có fallback `system-users` (có ✓) |

**Quyết định theme nền**: **giữ Win11** — coverage 29/31, style Windows 11 phù hợp định
hướng BytwX; Fluent (26/31) làm dự phòng trong chuỗi fallback của `bytwx-layout`.
Không thay theme nền vì 1 nhóm icon — không phát hiện icon iOS/mobile từ nguồn
(2 repo đều là icon desktop-style; các icon nghi ngờ đánh dấu REVIEW-VM bên dưới).

## 3. Bảng ánh xạ app → icon (sau refactoring)

| App | Icon= (mới) | Nguồn | Trạng thái |
|---|---|---|---|
| bytwx-center | `bytwx-center` | Overlay BytwX (badge lục giác + sliders) | OK · REVIEW-VM |
| bytwx-security | `bytwx-security` | Overlay (badge + shield) | OK · REVIEW-VM |
| bytwx-update | `bytwx-update` | Overlay (badge + refresh) | OK · REVIEW-VM |
| bytwx-doctor | `bytwx-doctor` | Overlay (badge + wrench) | OK · REVIEW-VM |
| bytwx-restore | `bytwx-restore` | Overlay (badge + restore arrow) | OK · REVIEW-VM |
| bytwx-profile | `bytwx-profile` | Overlay (badge + archive) | OK · REVIEW-VM |
| bytwx-clean | `bytwx-clean` | Overlay (badge + broom) | OK · REVIEW-VM |
| bytwx-info | `bytwx-info` | Overlay (badge + info) | OK · REVIEW-VM |
| bytwx-firstboot (+autostart) | `bytwx-firstboot` | Overlay (badge + flag) | OK · REVIEW-VM |
| bytwx-startup | `bytwx-startup` | Overlay (badge + play) | OK · REVIEW-VM |
| bytwx-uninstaller | `bytwx-uninstaller` | Overlay (badge + uninstall) | OK · REVIEW-VM |
| bytwx-boost | `bytwx-boost` | Overlay (badge + gauge) | OK · REVIEW-VM |
| bytwx-exe-helper | `bytwx-exe-helper` | Overlay (badge + window) | OK · REVIEW-VM |
| bytwx-focus | `bytwx-focus` | Overlay (badge + target) | OK · REVIEW-VM |
| bytwx-ocr | `bytwx-ocr` | Overlay (badge + doc+glass) | OK · REVIEW-VM |
| bytwx-privacy | `bytwx-privacy` | Overlay (badge + lock) | OK · REVIEW-VM |
| bytwx-record-screen | `bytwx-record-screen` | Overlay (badge + rec) | OK · REVIEW-VM |
| bytwx-shortcuts | `bytwx-shortcuts` | Overlay (badge + keyboard) | OK · REVIEW-VM |
| bytwx-snap | `bytwx-snap` | Overlay (badge + tiles) | OK · REVIEW-VM |
| bytwx-widgets | `bytwx-widgets` | Overlay (badge + widgets) | OK · REVIEW-VM |
| bytwx-wifi-qr | `bytwx-wifi-qr` | Overlay (badge + wifi) | OK · REVIEW-VM |
| bytwx-spotlight | `bytwx-focus` (dùng chung glyph kính lúp) | Overlay | OK · REVIEW-VM |
| Cài đặt BytwX (desktop/launcher) | `bytwx-center` | Overlay | OK · REVIEW-VM |
| mintwelcome | `mintwelcome` | Icon upstream Mint — GIỮ NGUYÊN | N/A |

## 4. Icon bên thứ ba & hệ thống

| App | Icon= | Nguồn thực tế | Trạng thái |
|---|---|---|---|
| Firefox | `firefox` | Gói firefox (icon chính thức) | OK — không vẽ lại |
| Thunar | `system-file-manager` | Win11 (✓ tại commit ghim) | OK |
| Xed | `accessories-text-editor` | Win11 (✓) | OK |
| Terminal | `utilities-terminal` | Win11 (✓) | OK |
| Settings Manager | `preferences-system` | Win11 (✓) — app XFCE, KHÔNG phải app BytwX | OK |
| Installer (Live) | `live-installer` | Mint live-installer upstream | OK — REVIEW-VM |
| Máy tính / Thùng rác | `computer` / `user-trash` | Win11 (✓) | OK |
| BytwX First Boot (autostart) | `bytwx-firstboot` | Overlay | OK |

## 5. Kênh đồng bộ & pipeline

```
BytwX-Tools/*/data/*.desktop   (nguồn Icon=)
   └─ sync-from-tools.sh ──► BytwX-Packages/packages/*/usr/share/applications/
BytwX-Desktop/icons/           (overlay BytwX + BytwX-dark + hicolor copy)
BytwX-Desktop/scripts/gen-app-icons.py   (sinh lại SVG khi đổi accent/glyph)
   └─ build.sh chép icons/ → rootfs/usr/share/icons/
      └─ customize.sh: gtk-update-icon-cache + sed IconThemeName
config/sources.lock            (ghim Win11/Fluent commit + Desktop commit)
```

## 6. Việc cần làm tiếp

- [ ] **REVIEW-VM**: chụp ảnh từng app icon trên Start Menu/taskbar ở 16/24/32/48px
      (theo `docs/UI-TEST-CHECKLIST.md` mục C/D) — đánh giá nhận diện ở kích thước nhỏ.
- [ ] Quyết định overlay `BytwX` có cần bản glyph riêng cho dark mode hay dùng chung
      (badge nền xanh hiện đọc tốt trên cả 2 mode — đánh dấu REVIEW-VM).
- [ ] sources.lock: bump Desktop commit lên `240476e…` ở lần build ISO kế tiếp (v0.2.5)
      để đưa overlay + boot splash mới + focus ring vào ISO.
- [ ] Xem xét bổ sung `user-info`/`avatar-default` vào overlay nếu muốn bỏ fallback
      `system-users` ở hàng Tài khoản.
