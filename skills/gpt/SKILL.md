---
name: gpt
description: >-
  Run tasks directly on the official OpenAI Codex CLI (ChatGPT Plus/Pro
  subscription) via PAL MCP clink, with native Picker-First selection for model,
  reasoning effort, and role, or Fast Path (/gpt model:effort task). Activate
  when the user invokes /gpt.
---

# `/gpt` (Codex CLI via PAL `clink`)

Gọi trực tiếp official `codex` CLI bằng gói ChatGPT Plus/Pro subscription thông qua tool MCP `clink` (full native workspace permissions).

## Steps

1. Đọc `~/.gemini/config/plugins/pal-orchestra/orchestra.yaml` và `~/.pal/catalog.json`.
   - Nếu `binaries.codex.installed` là `false`, báo ngay: `Chưa tìm thấy codex CLI trên máy. Hãy cài đặt và chạy codex login trước.` và dừng.
2. Phân tích input sau `/gpt`:
   - **Fast Path:** Nếu token đầu khớp `<model>`, `<model>:<effort>`, hoặc `<model>:<effort>:<role>` có trong `~/.pal/cli_clients/codex.json` (VD: `/gpt gpt-6.3-astra:xhigh tìm race condition`, `/gpt codex-auto-review:high:codereviewer review diff`), bỏ qua Picker và chuyển thẳng sang bước 4.
   - **Picker-First Path:** Nếu không ghi rõ model/effort và `interactive_picker: true`, gọi `ask_question` với 3 câu hỏi trong 1 lượt (đặt giá trị từ `defaults.codex` trong `orchestra.yaml` lên đầu kèm `(Recommended)`):
     1. **Model Codex:** Lấy tối đa 6 model đầu từ `catalog.codex.models` (VD: `gpt-6.3-astra`, `gpt-6.2-sol`, `gpt-6.2-astra`, `gpt-6-luna`, `codex-auto-review`, `gpt-6.1-sol`).
     2. **Reasoning Effort:** Lấy đúng `efforts` của model đó từ catalog (ưu tiên hiển thị `low`, `medium`, `high`, `xhigh`, `max`, `ultra` và đánh dấu `(Recommended)` cho `defaults.codex.effort`).
     3. **Vai trò:** `default` (hỏi/debug/code chung), `planner` (thiết kế/lập plan), `codereviewer` (soi bug/PR/diff).
3. Nếu chưa có nội dung task (người dùng chỉ gõ `/gpt`), hỏi 1 câu plain text ngắn để lấy yêu cầu.
4. Ánh xạ `role` truyền vào PAL `clink`:
   - Nếu vai trò là `default`: `role = "<model>:<effort>"` (hoặc `"<model>"` nếu Fast Path chỉ ghi tên model).
   - Nếu vai trò là `planner` hoặc `codereviewer`: `role = "<model>:<effort>:<role>"`.
   - Gọi tool MCP `clink` trên server `pal-orchestra_pal` (`call_mcp_tool(ServerName="pal-orchestra_pal", ToolName="clink", Arguments={"cli_name": "codex", "role": "<mapped_role>", "prompt": "<task>", "files": [...đường dẫn tuyệt đối liên quan...]})`).
   - Nếu là lượt hỏi nối tiếp trong cùng phiên (VD: "bảo nó sửa luôn lỗi #1"), truyền kèm `continuation_id` từ lần gọi trước.
5. Trả kết quả gọn gàng, ghi rõ dòng header `Codex (<model> | effort: <effort> | role: <role>)` kèm `continuation_id` để dễ follow-up.
