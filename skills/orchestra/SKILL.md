---
name: orchestra
description: >-
  Coordinate multi-model workflows across Gemini Native, Codex CLI (ChatGPT
  subscription), and Claude CLI (Claude Pro subscription) using PAL MCP clink.
  Supports debate, pipeline, fast-check, and custom modes with native Picker and
  update_steps checklist. Activate when the user invokes /orchestra.
---

# `/orchestra` (Multi-Model Orchestrator)

Điều phối **Gemini Native + Codex CLI + Claude CLI** qua PAL `clink` với live checklist `update_steps`.

## Steps

1. Đọc `~/.gemini/config/plugins/pal-orchestra/orchestra.yaml` và `~/.pal/catalog.json`.
2. Xác định chế độ (preset):
   - **Fast Path:** Nếu từ đầu tiên sau `/orchestra` là `debate`, `pipeline`, `fast-check`, hoặc `custom`, dùng luôn chế độ đó.
   - **Picker-First Path:** Nếu không ghi rõ chế độ, gọi `ask_question` chọn 1 trong 4:
     - `(Recommended) debate: 3 model phân tích độc lập -> phản biện điểm trái chiều -> Lead chốt`
     - `pipeline: Claude lập Plan -> Gemini code -> Codex review diff`
     - `fast-check: Review chéo nhanh, tiết kiệm quota subscription`
     - `custom: Tự tick chọn tổ hợp Model & Effort`
3. Nếu chọn `custom`, gọi thêm 1 `ask_question` với `is_multi_select: true` để người dùng tick chọn các thành viên tham gia (lấy từ Gemini Native + model chủ lực Codex + Claude từ `catalog.json`), kèm câu hỏi chọn mức effort mặc định cho phiên custom nếu cần.
4. Nếu chưa có nội dung task, hỏi ngắn 1 câu plain text.
5. Kiểm tra binary sẵn sàng từ `catalog.json`:
   - Nếu `claude` chưa cài (`binaries.claude.installed == false`), thông báo ngắn 1 dòng rằng nhánh Claude tạm thời bỏ qua (kèm lệnh `curl -fsSL https://claude.ai/install.sh | bash && claude login`) và tiếp tục chạy các model sẵn có (Gemini + Codex) thay vì dừng hỏng cả phiên.
6. Khởi tạo **`update_steps`** tương ứng với chế độ đang chạy, sau đó thực thi:
   - **`debate` / `fast-check` / `custom` (song song):**
     - Tự phân tích góc nhìn của Gemini Native (cầm workspace).
     - Gọi **song song** `call_mcp_tool(ServerName="pal-orchestra_pal", ToolName="clink", ...)` cho từng participant ngoài (truyền `files` bằng đường dẫn tuyệt đối, không paste nội dung dài).
     - Đánh dấu từng bước xong trong `update_steps`.
     - Xuất **Bảng tổng hợp**: cột `Khía cạnh | Gemini (Native) | Codex (...) | Claude (...)`, tách rõ **Điểm đồng thuận**, **Điểm trái chiều**, và **Đề xuất chốt** từ Gemini Lead. Chờ người dùng duyệt trước khi sửa code lớn.
   - **`pipeline` (tuần tự 3 chặng):**
     - Chặng 1 (`plan`): Gọi actor plan (mặc định `claude:opus:high` với role `planner`; fallback sang `codex:gpt-6.3-astra:high:planner` hoặc Gemini Native nếu Claude chưa cài).
     - Chặng 2 (`implement`): Gemini Native thực thi code trực tiếp trong workspace và chạy kiểm thử.
     - Chặng 3 (`review`): Gọi actor review (mặc định `codex:gpt-6.3-astra:high:codereviewer`) soi diff & edge cases.
     - Tổng hợp kết quả cả 3 chặng, vá lỗi nếu có phát hiện quan trọng, và hoàn tất `update_steps`.
