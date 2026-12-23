# BytwX-Desktop

> Phần "nhìn" của BytwX: giao diện **Fluent tối kiểu Windows 11** (theme, icon, taskbar, menu Whisker, con trỏ), cấu hình XFCE, nền desktop và màn hình đăng nhập LightDM.
> Repo này **chỉ chứa cấu hình & tài nguyên** — mã nguồn công cụ nằm ở `BytwX-Tools`, patch đóng gói `.deb` nằm ở `BytwX-Packages`.

## Cấu trúc

```text
BytwX-Desktop/
├── xfce-settings/      # BẢN SAO của ~/.config → chép vào /etc/skel/.config VÀ ~/.config các home đã có (live /home/mint)
│   ├── autostart/      # bytwx-desktop-fallback.desktop (đặt nền theo monitor thật + an toàn compositor)
│   └── xfce4/
│       ├── xfconf/xfce-perchannel-xml/
│       │   ├── xfce4-panel.xml            # = layouts/win11.xml (taskbar dưới 44px, icon-only)
│       │   ├── xfce4-desktop.xml          # nền bytwx-wallpaper.png (Zoomed, monitor0..3)
│       │   ├── xfwm4.xml                  # theme BytwX-Fluent-Dark, nút O|HMC, compositor bật
│       │   ├── xsettings.xml              # BytwX-Fluent-Dark · Fluent-dark · BytwX-Cursor-Dark · Inter 10
│       │   ├── xfce4-keyboard-shortcuts.xml
│       │   └── xfce4-notifyd.xml          # thông báo BytwX (tối, 6 giây, icon 48)
│       ├── panel/launcher-3/              # 9 .desktop pin sẵn trên taskbar (browser, files, terminal, ...)
│       ├── panel/docklike-3.rc            # ghim app cho bố cục win11-docklike (khi có docklike)
│       └── terminal/terminalrc            # nền đen #0c0d10, chữ trắng, JetBrains Mono 11
├── layouts/            # 3 bố cục panel cho `bytwx-layout` → /usr/share/bytwx/layouts/
│   ├── win11.xml           # mặc định: 1 whisker · launcher(lõi Win11) · tasklist icon-only · systray · đồng hồ
│   ├── win11-docklike.xml  # như trên nhưng dùng xfce4-docklike-plugin (chỉ dùng khi đã cài docklike)
│   └── traditional.xml     # panel trên 34px, tasklist có nhãn, pager (kiểu Mint XFCE)
├── scripts/            # cài vào /usr/local/bin bởi BytwX-OS/scripts/build.sh
│   ├── bytwx-layout       # đổi taskbar (win11|docklike|traditional) + sáng/tối (dark|light) + status
│   ├── bytwx-effects      # bật/tắt hiệu ứng picom (tự tắt compositor xfwm4 khi bật picom) + status
│   ├── bytwx-desktop-fallback  # đặt nền theo tên monitor thật + giữ đúng 1 compositor
│   └── convert-windows-cursor.py  # công cụ chuyển bộ con trỏ Windows (.zip) → XCursor (chạy tay khi cập nhật)
├── configs/picom.conf  # cấu hình picom tối giản cho máy ít RAM → /etc/xdg/bytwx/picom.conf
├── cursors/            # BytwX-Cursor-Dark (mặc định) + BytwX-Cursor-Light — 81 file, 24/32/48/64px
├── lightdm/            # slick-greeter.conf (theme Fluent, logo + wallpaper + con trỏ BytwX)
├── themes/             # bản patch theme (chỉ khi đổi màu) — Fluent gốc build trên CI
├── icons/              # hicolor/*/apps/bytwx-logo.png, distributor-logo, start-here... → nút Whisker + logo BytwX
├── branding/logo/      # logo BytwX gốc + PNG nền 32–1024px
├── wallpaper/          # bytwx-wallpaper.png 1920x1080 (desktop + màn hình đăng nhập)
└── vendor/             # bản clone gốc linuxmint/* (gitignored — KHÔNG commit)
```

## Giao diện Fluent (build trên CI, không commit theme vào Git)

| Thành phần | Nguồn / cách tạo | Tên cài trong rootfs |
|---|---|---|
| Theme GTK + xfwm4 | `vinceliuice/Fluent-gtk-theme` → `install.sh -n Fluent -c dark light -s standard` | `Fluent-Dark`, `Fluent-Light` + symlink `BytwX-Fluent-Dark`, `BytwX-Fluent-Light` |
| Icon | `vinceliuice/Fluent-icon-theme` → `install.sh standard` (bỏ `Fluent-light` cho gọn) | `Fluent-dark` (mặc định), `Fluent` (bản sáng) |
| Con trỏ | Chuyển từ bộ con trỏ Windows 11 của Bytw (`cursor-concept-3-free.zip`) bằng `scripts/convert-windows-cursor.py` | `BytwX-Cursor-Dark`, `BytwX-Cursor-Light` |
| Font | Gói APT `fonts-inter`, `fonts-jetbrains-mono`, `fonts-noto-color-emoji` | Inter 10 / JetBrains Mono 10 |
| GTK4 / libadwaita | `customize.sh` tạo symlink `~/.config/gtk-4.0/{assets,gtk.css,gtk-dark.css}` | trỏ tới `gtk-4.0/` của theme |

- Không dùng cờ `-l/--libadwaita` của `Fluent-gtk-theme` (cờ đó chỉ ghi vào `$HOME` lúc build); `BytwX-OS/scripts/customize.sh` tự tạo symlink cho `/etc/skel` và mọi home.
- `icons/hicolor` của BytwX (`bytwx-logo`, `distributor-logo`, `start-here`, `xfce4-logo`, `linuxmint-logo*`) được `customize.sh` chép đè vào `Fluent-dark`/`Fluent` để logo BytwX thắng icon trùng tên của Fluent.
- Thiếu theme/icon Fluent trên CI ⇒ **DỪNG BUILD** (không âm thầm quay về Adwaita).

## Bố cục taskbar (`bytwx-layout`)

| Lệnh | Panel | Ghi chú |
|---|---|---|
| `bytwx-layout win11` | `layouts/win11.xml` | Mặc định: panel dưới 44px, icon-only, bo tròn, tối; Whisker menu 560×600 kiểu Start; 9 app ghim |
| `bytwx-layout docklike` | `layouts/win11-docklike.xml` | Cần `xfce4-docklike-plugin`; nếu thiếu sẽ **cảnh báo** và dùng `win11` |
| `bytwx-layout traditional` | `layouts/traditional.xml` | Panel trên 34px, tasklist có nhãn, pager, đồng hồ `%H:%M - %d/%m/%Y` |
| `bytwx-layout dark` / `light` | — | Đổi `BytwX-Fluent-Dark` ↔ `BytwX-Fluent-Light` (light báo lỗi rõ nếu chưa có theme sáng), icon `Fluent-dark` ↔ `Fluent` |
| `bytwx-layout status` | — | Xem bố cục, theme, icon, docklike hiện tại |

- Trước khi ghi đè `xfce4-panel.xml`, `bytwx-layout` luôn sao lưu `.bak-YYYYmmdd-HHMMSS`.
- Không cần root — chỉ sửa `~/.config` của người dùng hiện tại; đổi xong tự `xfce4-panel --restart` (nếu đang trong phiên X).
- Phím tắt: `Super+Space` Whisker, `Super+E` file, `Super+Shift+S` Flameshot, `Super+Shift+O` OCR, `Super+V` clipboard, `Alt+Space` Spotlight, `Super+Mũi tên` chia cửa sổ (xfwm4 tile), `Super+/` bảng phím tắt, `Super+L` khóa máy, `Ctrl+Alt+T` terminal. Lựa chọn phím nằm trong `xfce-settings/.../xfce4-keyboard-shortcuts.xml`; chuột flat + bàn phím repeat 250ms/40 lần-giây trong `pointers.xml` + `keyboard.xml`.

## Hiệu ứng — 3 preset (`bytwx-effects`)

| Lệnh | Preset | Chi tiết |
|---|---|---|
| `bytwx-effects light` | **Nhẹ** (VirtualBox / game / pin yếu) | Compositor xfwm4 gốc — 0 lag, tối ưu FPS |
| `bytwx-effects smooth` | **Mượt** (mặc định máy thật) | picom: bo góc 10 + bóng mềm + fade + animations (zoom mở/đóng, slide workspace) — không blur |
| `bytwx-effects blur` | **Kính mờ** (đẹp tối đa) | Mượt + dual_kawase blur cho terminal / Whisker / notifyd / taskbar (tốn GPU hơn) |
| `bytwx-effects on` / `off` | tương thích bản cũ | `on` = smooth, `off` = light |
| `bytwx-effects status` | — | Preset hiện tại + phiên bản picom (animations cần picom v12+) |

- Cấu hình: `configs/picom/{smooth,blur}{,-compat}.conf` → cài vào `/etc/xdg/bytwx/picom/`; script tự dùng bản `-compat` (bỏ animations) khi `picom --version < 12` hoặc picom từ chối cấu hình — tốc độ vàng 120–180 ms, không dùng hiệu ứng 300–400 ms.
- Preset được lưu ở `~/.config/bytwx/effects.preset`; autostart `bytwx-picom.desktop` chỉ tạo khi chọn smooth/blur.
- `bytwx-desktop-fallback` đọc preset: smooth/blur + có picom ⇒ tắt compositor xfwm4; light hoặc picom thiếu/chết ⇒ bật compositor xfwm4 (chỉ **một** compositor chạy).
- customize.sh nối thêm khối CSS có marker vào `gtk.css` của Fluent-Dark/Light: hover/gạt nút chuyển màu mượt + đường gạch chỉ báo cửa sổ đang mở trên taskbar kiểu Win 11.

## Thunar — menu chuột phải (`xfce-settings/Thunar/uca.xml`)

`Open Terminal Here` · `Quét virus (ClamAV)` · `Mở bằng VS Code` · `Nén ảnh sang WebP` / `Chuyển ảnh sang JPG` · `Xem dung lượng` · `Sao chép đường dẫn` · `Gửi qua Wi-Fi (LocalSend)` · `Nén .zip` / `Nén .7z` — mọi hành động gọi `bytwx-thunar-actions` (gói `bytwx-extras`); thiếu công cụ nền thì bắn thông báo hướng dẫn, không văng lỗi.

## Con trỏ BytwX (chuyển từ bộ con trỏ Windows của Bytw)

- Nguồn: `cursor-concept-3-free.zip` (bộ con trỏ Windows 11 của Bytw). 17 file nguồn được ánh xạ sang 81 tên XCursor chuẩn (`default/left_ptr/arrow`, `pointer/hand`, `text/ibeam`, `crosshair`, `help`, `not-allowed`, `pencil`, `person`, `pin`, `move/grab`, các cặp resize, `wait/watch` + 16 khung `progress`), kích thước 24/32/48/64, giữ nguyên hotspot + delay.
- `cursor.theme`: `Inherits=Bibata-Modern-Ice,Adwaita`; biến thể tối (`BytwX-Cursor-Dark`) là mặc định.
- Chuyển lại khi có bộ con trỏ mới: `python3 scripts/convert-windows-cursor.py <file.zip> cursors` (cần Pillow), rồi commit `cursors/`.

## Quy ước quan trọng

`xfce-settings/` phản chiếu cấu trúc `~/.config` — file đặt ở `xfce-settings/xfce4/xfconf/...` sẽ tải đúng `~/.config/xfce4/xfconf/...` của:
- user mới tạo sau này (qua `/etc/skel/.config`);
- user live đã có sẵn trong squashfs của ISO Mint (vd `/home/mint`) — `build.sh` chép đè và `chown` về đúng chủ của home đó, để phiên LIVE cũng dùng panel + nền + theme BytwX ngay.

Workflow tùy biến: chỉnh XFCE trong máy ảo → copy file từ `~/.config` máy ảo vào đây → commit. Lưu ý: các file trong `xfconf/xfce-perchannel-xml/` thay thế toàn bộ cấu hình cùng tên của user hiện có (không merge từng khóa), nên khi thêm tùy biến mới hãy giữ lại các khóa đang có.

## Nguồn tham chiếu (thư mục `vendor/`)

| Thư mục đích | Clone gốc tham chiếu | Dùng làm gì |
|---|---|---|
| `xfce-settings/` | `vendor/mint-themes` | Lấy cấu hình XFCE mặc định của Mint làm điểm khởi đầu, rồi chỉnh theo BytwX |
| `lightdm/` | `vendor/mint-l-theme`, `vendor/slick-greeter` | Theme + cấu hình màn hình đăng nhập slick-greeter |
| `themes/`, `icons/` | `vendor/mint-themes`, `vendor/mint-y-icons`, `vendor/mint-x-icons`, `vendor/mint-l-icons` | Chỉ chạm khi đổi màu/logo — theme gốc Fluent build trên CI |
| `cursors/` | `vendor/mint-cursor-themes` | Đối chiếu cấu trúc XCursor |

- `vendor/` chứa các bản clone `--depth 1` từ `github.com/linuxmint/*`, **bị gitignore** để giữ repo nhỏ (ràng buộc số 10 của `AGENTS.md`).
- Cập nhật bản gốc: `git -C vendor/mint-themes pull` (tương tự với repo khác).
- **CẢNH BÁO Windows:** bộ icon (`mint-y-icons`, `mint-x-icons`...) có nhiều cặp file trùng tên khác nhau về CHỮ HOA/thường (`Blender.png` vs `blender.png`) — trên Windows chỉ còn 1 file trong mỗi cặp. Vì vậy **không bao giờ build/đóng gói icon từ thư mục `vendor/` trên Windows** — mọi patch icon phải build trên Linux/Actions (qua `BytwX-Packages`).

## Quy trình đề xuất

1. Boot ISO BytwX trên VirtualBox → tùy chỉnh XFCE (panel, theme, wallpaper) ngay trong máy ảo.
2. Xuất cấu hình từ `~/.config/xfce4/xfconf/xfce-perchannel-xml/` trong máy ảo.
3. Copy vào `xfce-settings/` → commit → `BytwX-OS` sẽ chép vào `/etc/skel/.config` để mọi user mới nhận giao diện BytwX.
