---
name: orchestra-config
description: >-
  View, sync, and update PAL Orchestra configuration (orchestra.yaml) and local
  model catalog (~/.pal/catalog.json) using native Picker menus or Fast Path
  subcommands (show, sync, set). Activate when the user invokes
  /orchestra-config.
---

# `/orchestra-config` (Quản trị & Đồng bộ Cấu hình)

Quản lý toàn bộ cấu hình của `pal-orchestra` ngay trong chat Antigravity mà không cần mở file sửa tay.

## Paths
- Config: `~/.gemini/config/plugins/pal-orchestra/orchestra.yaml`
- Sync script: `~/.gemini/config/plugins/pal-orchestra/scripts/sync-catalog.py`
- Catalog: `~/.pal/catalog.json`

## Steps

1. Phân tích tham số sau `/orchestra-config`:
   - `show`: Đọc `orchestra.yaml` + `catalog.json` và in bảng gọn gồm: Orchestrator Mode, Interactive Picker, Default Codex (model/effort/role), Default Claude (model/effort/role), Task Routing, Presets, và trạng thái cài đặt binary `codex` / `claude`.
   - `sync`: Chạy `python3 ~/.gemini/config/plugins/pal-orchestra/scripts/sync-catalog.py`, báo số model/role đã đồng bộ và trạng thái binary.
   - `set <mô tả tự nhiên>`: Cập nhật đúng trường tương ứng trong `orchestra.yaml`, validate YAML bằng `python3`, chạy lại `sync-catalog.py` nếu có thay đổi liên quan model/binary, và in diff gọn.
   - **Không có tham số (Picker-First Path):** Gọi `ask_question` mở **Config Picker**:
     - `(Recommended) Xem cấu hình hiện tại (show)`
     - `Đồng bộ model mới từ Codex cache (sync)`
     - `Đổi Orchestrator Mode (hub-and-spoke / pipeline / debate / manual)`
     - `Đổi Default Codex Model & Effort`
     - `Đổi Default Claude Model & Effort`
     - `Bật/Tắt Picker mặc định (interactive_picker)`
2. Với các lựa chọn đổi cấu hình, dùng thêm 1 lượt `ask_question` liệt kê giá trị hợp lệ từ `catalog.json` / `orchestra.yaml` rồi dùng `edit_file` cập nhật `orchestra.yaml` và xác nhận lại bằng bảng ngắn.
