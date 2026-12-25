---
name: claude
description: >-
  Run tasks directly on the official Claude Code CLI (Claude Pro/Max
  subscription) via PAL MCP clink, with native Picker-First selection for model
  (opus/sonnet/haiku), reasoning effort, and role, or Fast Path. Activate when
  the user invokes /claude.
---

# `/claude` (Claude CLI via PAL `clink`)

Gọi trực tiếp official `claude` CLI bằng gói Claude Pro/Max subscription thông qua tool MCP `clink` (full native workspace permissions).

## Steps

1. Đọc `~/.gemini/config/plugins/pal-orchestra/orchestra.yaml` và `~/.pal/catalog.json`.
   - Nếu `binaries.claude.installed` là `false`, kiểm tra nhanh `which claude`. Nếu vẫn chưa có, in đúng 1 dòng hướng dẫn rồi dừng:
     `Chưa cài claude CLI. Chạy lệnh: curl -fsSL https://claude.ai/install.sh | bash && claude login (sau đó chạy /orchestra-config sync).`
2. Phân tích input sau `/claude`:
   - **Fast Path:** Nếu token đầu khớp `<model>`, `<model>:<effort>`, hoặc `<model>:<effort>:<role>` có trong `~/.pal/cli_clients/claude.json` (VD: `/claude opus:high thiết kế schema`, `/claude sonnet:medium refactor checkout.ts`), bỏ qua Picker và chuyển thẳng sang bước 4.
   - **Picker-First Path:** Nếu không ghi rõ model/effort và `interactive_picker: true`, gọi `ask_question` với 3 câu hỏi trong 1 lượt (đặt giá trị từ `defaults.claude` trong `orchestra.yaml` lên đầu kèm `(Recommended)`):
     1. **Model Claude:** `opus`, `sonnet`, `haiku` (từ `catalog.claude.models`).
     2. **Reasoning Effort:** `low`, `medium`, `high`, `max`.
     3. **Vai trò:** `default` (hỏi/refactor/code chung), `planner` (kiến trúc/lập plan), `codereviewer` (soi bug/PR/diff).
3. Nếu chưa có nội dung task (người dùng chỉ gõ `/claude`), hỏi 1 câu plain text ngắn để lấy yêu cầu.
4. Ánh xạ `role` truyền vào PAL `clink`:
   - Nếu vai trò là `default`: `role = "<model>:<effort>"` (hoặc `"<model>"` nếu Fast Path chỉ ghi tên model).
   - Nếu vai trò là `planner` hoặc `codereviewer`: `role = "<model>:<effort>:<role>"`.
   - Gọi tool MCP `clink` trên server `pal-orchestra_pal` (`call_mcp_tool(ServerName="pal-orchestra_pal", ToolName="clink", Arguments={"cli_name": "claude", "role": "<mapped_role>", "prompt": "<task>", "files": [...đường dẫn tuyệt đối liên quan...]})`).
   - Nếu là lượt hỏi nối tiếp trong cùng phiên, truyền kèm `continuation_id` từ lần gọi trước.
5. Trả kết quả gọn gàng, ghi rõ header `Claude (<model> | effort: <effort> | role: <role>)` kèm `continuation_id`.
   - Lưu ý quota: Không tự lặp gọi Claude nhiều vòng liên tiếp nếu người dùng không yêu cầu.
