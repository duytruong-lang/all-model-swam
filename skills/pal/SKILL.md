---
name: pal
description: >-
  Master launcher for PAL Orchestra. Opens an interactive native Picker menu
  listing every available function (debate, pipeline, fast-check, custom
  orchestra, single GPT/Codex, single Claude, and config/sync). Activate when
  the user invokes /pal or asks to open the PAL Orchestra menu.
---

# `/pal` (Master Launcher)

Cổng vào duy nhất khi người dùng không nhớ tên lệnh con hoặc tham số.

## Workflow

1. Đọc nhanh `~/.gemini/config/plugins/pal-orchestra/orchestra.yaml` và `~/.pal/catalog.json` (nếu thiếu `catalog.json`, chạy `python3 ~/.gemini/config/plugins/pal-orchestra/scripts/sync-catalog.py` trước).
2. Giữ lại toàn bộ phần text yêu cầu đi kèm sau `/pal` (nếu có) để chuyển tiếp thẳng sang nhánh người dùng chọn.
3. Gọi `ask_question` mở **Master Menu Picker** (1 câu hỏi single-select, đặt mục đầu tiên theo `orchestrator.mode` hoặc mặc định với `(Recommended)`):
   - `(Recommended) Họp hội đồng 3 hãng (debate): Gemini + Codex + Claude phản biện`
   - `Chạy dây chuyền 3 chặng (pipeline): Claude Plan -> Gemini Code -> Codex Review`
   - `Kiểm tra chéo nhanh (fast-check): Review tiết kiệm quota`
   - `Tự chọn đội hình (custom): Tick chọn tổ hợp Model & Effort`
   - `Gọi riêng GPT (Codex CLI): ChatGPT Plus/Pro subscription`
   - `Gọi riêng Claude (Claude CLI): Claude Pro/Max subscription`
   - `Cấu hình & Đồng bộ (/orchestra-config): Xem, sync model, đổi default`
4. Sau khi người dùng chọn:
   - Chuyển tiếp ngay sang đúng quy trình tương ứng (`skills/orchestra/SKILL.md`, `skills/gpt/SKILL.md`, `skills/claude/SKILL.md`, hoặc `skills/orchestra-config/SKILL.md`), mang theo nguyên văn yêu cầu của người dùng (nếu có).
   - Nếu người dùng chưa gõ yêu cầu cho các nhánh chạy task (debate/pipeline/fast-check/custom/gpt/claude), hỏi ngắn 1 câu plain text để lấy nội dung task rồi mới gọi `clink`.
