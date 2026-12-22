# BytwX-Desktop

> Phần "nhìn" của BytwX: cấu hình XFCE, panel, wallpaper, màn hình đăng nhập LightDM.
> Repo này **chỉ chứa cấu hình & tài nguyên** — mã nguồn công cụ nằm ở `BytwX-Tools`, patch đóng gói `.deb` nằm ở `BytwX-Packages`.

## Cấu trúc

```text
BytwX-Desktop/
├── xfce-settings/   # BẢN SAO của ~/.config — khi build chép vào /etc/skel/.config VÀ ~/.config của user live đã có trong squashfs
│   └── xfce4/xfconf/xfce-perchannel-xml/
│       ├── xfce4-panel.xml     # layout panel BytwX + icon nút Whisker 'bytwx-logo'
│       └── xfce4-desktop.xml   # nền desktop mặc định = bytwx-wallpaper.png (Zoomed, monitor0..3)
├── branding/logo/   # logo BytwX gốc + PNG nền trong 32-1024px (chép vào /usr/share/backgrounds/bytwx)
├── wallpaper/       # bytwx-wallpaper.png 1920x1080 (desktop + màn hình đăng nhập)
├── lightdm/         # slick-greeter.conf (đã trỏ logo + wallpaper BytwX)
├── themes/          # bản patch theme — CHỈ khi đổi màu (bản gốc cài từ APT)
├── icons/           # hicolor/*/apps/bytwx-logo.png → nút menu Whisker (icon 'bytwx-logo')
└── vendor/          # bản clone gốc linuxmint/* (gitignored — KHÔNG commit)
```

**Quy ước quan trọng:** `xfce-settings/` phản chiếu cấu trúc `~/.config` — file đặt ở
`xfce-settings/xfce4/xfconf/...` sẽ tới đúng `~/.config/xfce4/xfconf/...` của:
- user mới tạo sau này (qua `/etc/skel/.config`);
- user live đã có sẵn trong squashfs của ISO Mint (vd `/home/mint`) — `build.sh` chép đè
  và `chown` về đúng chủ của home đó, để phiên LIVE cũng dùng panel + nền BytwX ngay.

Workflow tùy biến: chỉnh XFCE trong máy ảo → copy file từ `~/.config` máy ảo vào đây → commit.
Lưu ý: file `xfce4-panel.xml` và `xfce4-desktop.xml` thay thế toàn bộ cấu hình cùng tên của user
hiện có (không merge từng khóa), nên khi thêm tùy biến mới hãy giữ lại các khóa đang có.

## Nguồn tham chiếu (thư mục `vendor/`)

| Thư mục đích | Clone gốc tham chiếu | Dùng làm gì |
|---|---|---|
| `xfce-settings/` | `vendor/mint-themes` | Lấy cấu hình XFCE mặc định của Mint làm điểm khởi đầu, rồi chỉnh theo BytwX |
| `lightdm/` | `vendor/mint-l-theme`, `vendor/slick-greeter` | Theme + cấu hình màn hình đăng nhập slick-greeter |
| `themes/`, `icons/` | `vendor/mint-themes`, `vendor/mint-y-icons` | Chỉ chạm khi đổi màu/logo — v0.x cài bản gốc từ kho APT |
| `themes/`, `icons/` (bổ sung) | `vendor/mint-x-icons`, `vendor/mint-l-icons`, `vendor/mint-cursor-themes` | Icon Mint-X/Mint-L + theme con trỏ — tải sẵn để đối chiếu khi rebrand |

- `vendor/` chứa các bản clone `--depth 1` từ `github.com/linuxmint/*`, **bị gitignore** để giữ repo nhẹ (ràng buộc số 10 của `agents.md`).
- Cập nhật bản gốc: `git -C vendor/mint-themes pull` (tương tự với repo khác).
- **CẢNH BÁO Windows:** bộ icon (`mint-y-icons`, `mint-x-icons`...) có nhiều cặp file trùng tên khác nhau về CHỮ HOA/thường (`Blender.png` vs `blender.png`) — trên Windows chỉ còn 1 file trong mỗi cặp. Vì vậy **không bao giờ build/đóng gói icon từ thư mục `vendor/` trên Windows** — mọi patch icon phải build trên Linux/Actions (qua `BytwX-Packages`).

## Quy trình đề xuất

1. Boot ISO v0.1 trên VirtualBox → tùy chỉnh XFCE (panel, theme, wallpaper) ngay trong máy ảo.
2. Xuất cấu hình từ `~/.config/xfce4/xfconf/xfce-perchannel-xml/` trong máy ảo.
3. Copy vào `xfce-settings/` → commit → `BytwX-OS` sẽ chép vào `overlay/etc/skel/` để mọi user mới nhận giao diện BytwX.
