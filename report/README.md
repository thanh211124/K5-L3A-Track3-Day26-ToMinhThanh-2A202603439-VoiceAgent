# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Tô Minh Thành — 2A202603439 (làm cá nhân)
- Lớp (L3A / L3B): L3A
- Domain đã chọn: Sơ cứu ban đầu cho người không chuyên (23 mục, `knowledge/faq.md`)

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: https://drive.google.com/file/d/1Lh3amH4bPx7qxXDi3hoBNu820oJSr1nC/view?usp=sharing

## Bài nâng cao

C — Đo latency tự động: `src/voice_agent/latency.py`, lệnh `voice-agent latency`,
`tests/test_latency.py`. Mô tả ở `ARCHITECTURE.md` mục 1 và 4, số liệu ở `docs/EVALUATION.md` mục 5.

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude Code (Claude Opus) | Soạn nháp `knowledge/faq.md` (tôi đối chiếu lại với tài liệu Chữ thập đỏ / Bộ Y tế), viết `eval/questions.json` và `eval/heldout.json`, sửa heading theo kết quả `voice-agent eval`, viết code + test bài nâng cao C, soạn khung `ARCHITECTURE.md` và `docs/EVALUATION.md` |
| — | Số liệu latency, transcript và kết quả hỏi bằng giọng nói do tôi tự đo bằng lần chạy thật, không do AI tạo |
