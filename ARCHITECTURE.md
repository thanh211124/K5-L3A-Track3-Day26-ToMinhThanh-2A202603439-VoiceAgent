# Voice Agent Architecture Record — Trợ lý Sơ cứu

Tô Minh Thành — 2A202603439 — L3A (làm cá nhân).

Ghi quyết định kiểm chứng được (số liệu, file, lệnh), không ghi API key.
`voice-agent submission-check` fail nếu còn chữ `TODO`.

## 1. System overview

```mermaid
flowchart LR
    MIC(["🎙️ Mic trình duyệt"]) -->|WebRTC| VAD["Silero VAD<br/>+ smart-turn"]
    VAD --> STT["STT<br/>gpt-4o-transcribe"]
    STT --> UA["user aggregator<br/>(lịch sử hội thoại)"]
    UA --> LLM["LLM<br/>gpt-4.1-mini"]
    LLM <-->|"search_knowledge(query)"| KB[("knowledge/faq.md<br/>23 mục sơ cứu")]
    LLM --> TTS["TTS<br/>gpt-realtime-2.1-mini · marin"]
    TTS -->|WebRTC| SPK(["🔊 Loa"])
    UA -.->|"user turn"| LOG[("logs/transcript-*.jsonl")]
    TTS -.->|"assistant turn"| LOG
    OBS["LatencyObserver<br/>(src/voice_agent/latency.py)"] -.->|"latency_s mỗi lượt"| LOG
```

- **Transport:** `SmallWebRTCTransport` của Pipecat runner, trang client tại `localhost:7860/client`.
- **Pipeline** (`src/voice_agent/bot.py`): `transport.input → STT → user aggregator (VAD) → LLM →
  TTS → transport.output → assistant aggregator`. LLM gọi tool `search_knowledge`
  (`src/voice_agent/tools.py`) qua function calling.
- **Transcript:** mỗi phiên một file `logs/transcript-<session>.jsonl` gồm lượt `user`,
  `assistant` (có cờ `interrupted`) và — phần nâng cao C — lượt `latency` do
  `LatencyObserver` ghi.

**Domain:** sơ cứu ban đầu cho người không chuyên (bỏng, chảy máu, hóc dị vật, CPR, đột quỵ, điện
giật, đuối nước, rắn cắn…). Nội dung tổng hợp từ tài liệu tập huấn của Hội Chữ thập đỏ Việt Nam,
hướng dẫn của Bộ Y tế và khuyến cáo hồi sức tim phổi AHA/ERC.

**Người dùng mục tiêu:** người dân, sinh viên, phụ huynh cần biết nhanh "phải làm gì ngay bây giờ"
trong tình huống khẩn cấp — rảnh tay để sơ cứu nên giọng nói hợp hơn gõ chữ.

**Phạm vi:** chỉ các bước sơ cứu ban đầu có trong `knowledge/faq.md` (23 mục) và số điện thoại khẩn
cấp 115/114/113. **Ngoài phạm vi:** chẩn đoán bệnh, liều thuốc, cơ sở y tế cụ thể, bảo hiểm, mọi
chủ đề không phải sơ cứu — agent từ chối và nhắc gọi 115 nếu nguy hiểm.

## 2. Thành phần và cấu hình chốt

Cấu hình hiện tại = baseline trong `.env.example` (chỉ đổi phần Agent). Giá trị chốt cuối cùng
chọn theo kết quả mục 4.

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `AGENT_LANGUAGE=vi` | Nhận dạng tiếng Việt tốt, dùng chung một OpenAI key |
| LLM | OpenAI `gpt-4.1-mini` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` | Function calling ổn định, token đầu nhanh; temperature thấp để bám tài liệu (domain y tế không được "sáng tác") |
| TTS | OpenAI `gpt-realtime-2.1-mini`, voice `marin` | `TTS_SPEED=1.0`, `TTS_INSTRUCTIONS` đọc tiếng Việt giọng ấm | Streaming, phát âm tiếng Việt rõ |
| VAD / turn-taking | Silero VAD + smart-turn của Pipecat | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | 0.2 là mặc định Pipecat khuyến nghị; cho ngắt lời vì người dùng hay chen "rồi sao nữa" giữa các bước |
| Knowledge base | `knowledge/faq.md`, 23 mục, nguồn Chữ thập đỏ VN / Bộ Y tế / AHA-ERC | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Top-3 cho LLM ngữ cảnh khi câu hỏi chạm 2 mục (vd. hóc dị vật → bất tỉnh → CPR); 0.2 giữ 5/5 câu ngoài phạm vi ở 0.00 điểm trong eval |

## 3. Grounding và an toàn

- **System prompt** (`src/voice_agent/prompts.py`) bắt buộc: trả lời tiếng Việt, không markdown/emoji
  (vì được đọc thành tiếng), tối đa 3 câu ngắn; **mọi câu hỏi kiến thức phải gọi
  `search_knowledge` trước** và chỉ dùng thông tin tool trả về; chào hỏi/cảm ơn thì không cần tool;
  câu mơ hồ thì hỏi lại một câu ngắn.
- **Persona** (`AGENT_PERSONA`) thêm: nói từng bước, với tình huống nguy hiểm tính mạng luôn nhắc
  gọi 115 trước. Persona chỉ chứa giọng điệu, không chứa kiến thức — kiến thức chỉ nằm ở
  `knowledge/faq.md`.
- **`found=false`:** tool trả `{"found": false, "results": []}` nên LLM không có dữ liệu để bịa;
  prompt bắt nói đúng câu "Xin lỗi, mình chưa có thông tin này trong tài liệu." rồi gợi ý hỏi chủ đề
  khác.
- **Tránh trả lời ngoài tài liệu:** `KB_MIN_SCORE=0.2` lọc kết quả yếu; `LLM_TEMPERATURE=0.3`;
  câu trả lời trong KB viết sẵn dạng đọc được (đơn vị nói như "phân", "phút", không ký hiệu
  hay bảng) để LLM chỉ cần đọc lại. Mục đau ngực cố ý **không** ghi liều thuốc — chỉ cho dùng aspirin khi 115/bác
  sĩ hướng dẫn — để agent không đưa lời khuyên dùng thuốc.
- **Log:** transcript chỉ ghi text các lượt và số đo latency; không ghi audio, không ghi API key
  (`TranscriptLogger`), `logs/*` nằm trong `.gitignore`. Trích đoạn đưa vào `EVALUATION.md` phải
  xoá thông tin cá nhân.

## 4. Thí nghiệm tuning

Đo latency = từ lúc người dùng ngừng nói đến lúc bot bắt đầu phát tiếng. Số đo lấy tự động bằng
`LatencyObserver` (mục nâng cao C): `latency = BotStartedSpeaking − (VADUserStoppedSpeaking.timestamp
− stop_secs)`, rồi `voice-agent latency logs/transcript-<session>.jsonl` in trung bình và p90.
Mỗi cấu hình hỏi cùng 6 câu: số cấp cứu, bỏng nước sôi, chảy máu cam, đột quỵ, giá vàng (ngoài phạm
vi), và một câu nói ngập ngừng có khoảng dừng giữa câu ("bị rắn cắn thì… ờ… phải làm gì") để đếm số
lần bị cắt lời. Cột "Đúng / tổng" chỉ tính các câu thực sự xuất hiện trong transcript.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) — phiên `4ade34f9` | 3.30 (8 lượt, p50 2.83, p90 6.12) | 0 bot trả lời giữa câu; nhưng STT tách 1 câu ngập ngừng thành 2 lượt | 2 / 4 | Lượt đầu 6.1 s (khởi động). STT TTFB 0.7–1.8 s là phần lớn nhất. **LLM chỉ gọi `search_knowledge` 1 lần** (giá vàng): câu chảy máu cam và rắn cắn trả lời bằng kiến thức riêng, lệch tài liệu ("bóp nhẹ" thay vì "bóp chặt"; thêm "rửa vết thương bằng nước sạch" không có trong KB). STT ra chữ Lào/Thái/Trung với câu ngập ngừng |
| 1 | System prompt: bắt buộc gọi tool ở MỖI câu hỏi mới, cấm thêm bước ngoài tài liệu (`prompts.py`) — phiên `2da0c586` | 5.01 (7 lượt, p50 4.62, p90 6.35) | 0 | 5 / 5 | **Tool được gọi ở 7/7 câu hỏi**, câu trả lời bám đúng KB (chảy máu cam giờ nói "bóp chặt"). Latency tăng 1.7 s so với #0 vì mỗi lượt có thêm một vòng LLM (14 lần LLM TTFB, TB 1.05 s). STT nghe "rắn cắn" thành "gián cắn": tool trả mục rắn cắn với 0.32 điểm nhưng LLM vẫn từ chối đúng; hỏi lại thì trả lời đúng. Câu đột quỵ không có trong transcript |
| 2 | #1 + `VAD_STOP_SECS=0.6` | TODO | TODO | TODO | TODO |
| 3 | #1 + `LLM_MAX_TOKENS=150` | TODO | TODO | TODO | TODO |

Kết luận cấu hình chốt và trade-off: TODO

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Có. Offline: 5/5 câu ngoài phạm vi cho `found=false`. Bằng giọng: "giá vàng hôm nay" bị từ chối đúng ở cả phiên `4ade34f9` và `2da0c586` |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | Có. Phiên `4ade34f9`: STT ra "Quả xe kiểu thương số mấy?" → bot hỏi "Bạn đang hỏi về số điện thoại gọi cấp cứu hay về quả xe?"; STT ra chữ Lào → bot xin nói lại bằng tiếng Việt |
| Người dùng ngắt lời | Bot dừng phát ngay (barge-in của Pipecat), lượt bị ngắt được ghi `interrupted=true` trong transcript, rồi trả lời câu mới | Có. Phiên `2da0c586`: 2 lượt bot có `interrupted=true`, bot dừng và trả lời câu tiếp theo |
| Provider lỗi 401/429/timeout | Phát hiện trước khi chạy bằng `voice-agent check --online` (báo "key bị từ chối" / "hết quota"); khi đang chạy, lỗi được Pipecat ghi ra log terminal, lượt đó không có tiếng trả lời — người dùng phải kết nối lại | Một phần: key bị thu hồi cho `voice-agent check --online` báo "key bị từ chối (HTTP 401)" trước khi chạy (đã gặp thật). Lỗi giữa phiên chưa kiểm tra |
| Người dùng im lặng lâu | Hiện chưa xử lý: agent chờ vô thời hạn, không tốn token vì không có lượt mới (bài nâng cao D sẽ hỏi lại rồi tự kết thúc) | Chưa kiểm tra — không làm bài D |

## 6. Reproducibility

- Python 3.12.16 (venv tạo bằng `py -V:Astral/CPython3.12.16 -m venv .venv`; Python 3.15 chưa có
  wheel `onnxruntime` cho Silero VAD), `pipecat-ai` 1.18.0.
- Model: STT `gpt-4o-transcribe`, LLM `gpt-4.1-mini`, TTS `gpt-realtime-2.1-mini` voice `marin`.
- Hệ điều hành: Windows 10 Pro 10.0.19045.
- Lệnh: `python -m pip install -e ".[dev]"` → `voice-agent check --online` → `voice-agent run` →
  mở `http://localhost:7860/client` → sau phiên: `voice-agent latency logs/transcript-*.jsonl`.
- Kiểm tra offline: `ruff check .`, `pytest -q` (67 test), `voice-agent eval` (28 câu).
- Phần cứng / mạng / tai nghe khi đo latency: TODO
