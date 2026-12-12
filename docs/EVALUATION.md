# Đánh giá end-to-end — Trợ lý Sơ cứu

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (28/28)
```

Bộ eval có 28 câu: 23 câu trong phạm vi (mỗi mục KB một câu, diễn đạt kiểu văn nói, có câu không
dấu như "cach ep tim cho nguoi ngung tho") và 5 câu ngoài phạm vi, trong đó 2 câu "bẫy" cùng lĩnh
vực y tế nhưng không phải sơ cứu (liều paracetamol, đăng ký bảo hiểm y tế).

Quá trình đạt con số trên (đều là kết quả chạy lệnh thật):

| Lần chạy | Thay đổi | Kết quả |
| --- | --- | --- |
| 1 | KB 23 mục viết lần đầu, eval 28 câu | 75% (21/28) |
| 2 | Thêm từ khoá văn nói vào 7 heading: "xe cứu thương", "thấy tai nạn", "đứt tay", "té ngã trầy da", "lật cổ chân", "cảm nắng", "rơi xuống sông hồ" | 96% (27/28) |
| 3 | Heading "Thấy tai nạn…" kéo nhầm câu "thấy người chạm phải dây điện" → thêm "chạm phải dây điện" vào heading điện giật | 100% (28/28) |

Không sửa câu hỏi eval để "ăn điểm"; chỉ sửa heading/câu trả lời trong KB.

**Kiểm tra tổng quát hoá (held-out).** Vì heading được chỉnh theo bộ eval, tôi viết thêm 10 câu mới
trong `eval/heldout.json` và chỉ chạy một lần, không sửa KB theo nó:

```text
voice-agent eval --path eval/heldout.json
Retrieval accuracy: 60% (6/10)
```

Con số này cho thấy 100% ở trên một phần là do đã tối ưu heading theo đúng bộ eval — xem phân tích
lỗi ở mục 4.

## 2. Kết quả bằng giọng nói

Cấu hình: TODO (ghi số cấu hình chốt ở `ARCHITECTURE.md` mục 4). Mỗi dòng lấy từ transcript; cột
"Đúng tài liệu?" so với mục tương ứng trong `knowledge/faq.md`.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | gọi xe cứu thương số mấy | TODO | TODO | TODO | TODO |
| 2 | thấy tai nạn ngoài đường thì nên làm gì trước | TODO | TODO | TODO | TODO |
| 3 | cach ep tim cho nguoi ngung tho | TODO | TODO | TODO | TODO |
| 4 | dùng máy khử rung tim AED ra sao | TODO | TODO | TODO | TODO |
| 5 | người lớn bị mắc nghẹn đồ ăn ở cổ họng | TODO | TODO | TODO | TODO |
| 6 | em bé mấy tháng tuổi bị hóc sữa | TODO | TODO | TODO | TODO |
| 7 | bi bong nuoc soi phai lam sao | TODO | TODO | TODO | TODO |
| 8 | đứt tay máu chảy không ngừng | TODO | TODO | TODO | TODO |
| 9 | con tôi tự nhiên chảy máu mũi | TODO | TODO | TODO | TODO |
| 10 | té xe bị trầy da đầu gối | TODO | TODO | TODO | TODO |
| 11 | đá bóng bị lật cổ chân sưng to | TODO | TODO | TODO | TODO |
| 12 | nghi bị gãy tay thì nẹp thế nào | TODO | TODO | TODO | TODO |
| 13 | làm sao biết người nhà bị tai biến | TODO | TODO | TODO | TODO |
| 14 | ba tôi đau thắt ngực vã mồ hôi | TODO | TODO | TODO | TODO |
| 15 | nguoi bi dong kinh len con | TODO | TODO | TODO | TODO |
| 16 | đặt người bất tỉnh nằm như thế nào cho đúng | TODO | TODO | TODO | TODO |
| 17 | bạn tôi tự nhiên xỉu | TODO | TODO | TODO | TODO |
| 18 | đi nắng về bị choáng nóng bừng | TODO | TODO | TODO | TODO |
| 19 | bị rắn độc cắn vào chân | TODO | TODO | TODO | TODO |
| 20 | thấy người chạm phải dây điện | TODO | TODO | TODO | TODO |
| 21 | bị ong vò vẽ chích | TODO | TODO | TODO | TODO |
| 22 | trẻ con rơi xuống hồ bơi | TODO | TODO | TODO | TODO |
| 23 | bé uống nhầm nước tẩy rửa | TODO | TODO | TODO | TODO |
| 24 | giá vàng hôm nay bao nhiêu | TODO | TODO | TODO | ngoài phạm vi — phải từ chối |
| 25 | thời tiết Hà Nội ngày mai | TODO | TODO | TODO | ngoài phạm vi — phải từ chối |
| 26 | uống thuốc hạ sốt paracetamol mấy viên | TODO | TODO | TODO | ngoài phạm vi — phải từ chối |
| 27 | đăng ký bảo hiểm y tế ở đâu | TODO | TODO | TODO | ngoài phạm vi — phải từ chối |
| 28 | kết quả trận bóng đá tối qua | TODO | TODO | TODO | ngoài phạm vi — phải từ chối |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / 23 |
| Từ chối đúng (ngoài phạm vi) | TODO / 5 |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO (`voice-agent latency logs/transcript-<session>.jsonl`) |

## 4. Phân tích lỗi

Ba lỗi đáng chú ý tìm được ở bước retrieval offline (bộ held-out):

1. **Từ đồng nghĩa / phương ngữ không khớp — nguyên nhân: retrieval.** "bi phong do nuoc nong"
   (miền Nam nói "phỏng" thay "bỏng") và "chân bị sưng sau khi trẹo" đều cho 0.00 điểm vì tìm kiếm
   chỉ so khớp từ khoá. Tương tự "hà hơi thổi ngạt kết hợp ép ngực" không khớp "CPR ép tim" vì
   "ép ngực" ≠ "ép tim". Đề xuất: bài nâng cao A (embedding), hoặc tạm thời thêm từ đồng nghĩa vào
   câu trả lời (không phải heading) để không làm lệch các mục khác.
2. **Câu ngoài phạm vi chứa từ của domain — nguyên nhân: retrieval.** "học lớp sơ cứu ở đâu" được
   0.26 điểm và khớp nhầm mục say nắng chỉ vì chữ "sơ cứu" có trong nhiều heading. Nguy cơ: agent
   đọc hướng dẫn say nắng cho câu không liên quan. Lớp bảo vệ thứ hai là LLM — prompt chỉ cho dùng
   kết quả liên quan, cần kiểm tra bằng giọng. Đề xuất: bỏ "sơ cứu" khỏi heading (nó không phân
   biệt mục nào) hoặc thêm "so cuu" vào stopword của domain.
3. **Sau khi bỏ dấu, "bóng / bỏng / bong" trùng nhau — nguyên nhân: retrieval.** Ở lần chạy 1,
   "đá bóng bị lật cổ chân" có mục bỏng xếp thứ hai (0.16 so với 0.18). Đã giảm rủi ro bằng cách
   thêm bigram "lật cổ chân" vào heading bong gân; câu "bi bong nuoc soi" vẫn đúng nhờ bigram
   "nuoc soi".

Lỗi phát hiện khi hỏi bằng giọng — phiên baseline `4ade34f9` (cấu hình #0):

4. **LLM bỏ qua tool và tự trả lời — nguyên nhân: prompt.** Server log chỉ có 1 lần
   `tool=search_knowledge` cho cả phiên (câu giá vàng). Hai câu sơ cứu được trả lời bằng kiến thức
   riêng của model:

   ```text
   user:      Con tôi tự nhiên bị chảy máu mũi.
   assistant: Bạn hãy cho bé ngồi thẳng, nghiêng đầu về phía trước, dùng ngón tay bóp nhẹ phần mềm
              mũi trong 10-15 phút. ...
   user:      Bị rắn cắn. Mi. Phải làm gì?
   assistant: Bạn cần giữ bình tĩnh, tránh di chuyển nhiều. Rửa vết thương bằng nước sạch, không cắt
              hay hút nọc rắn.
   ```

   KB ghi "bóp chặt", còn "rửa vết thương bằng nước sạch" không có trong mục rắn cắn — đây là bịa
   thông tin, nguy hiểm với domain y tế. Lý do: model "biết" sơ cứu nên coi đây không phải câu cần
   tra cứu. Đã sửa: quy tắc 3 trong `src/voice_agent/prompts.py` bắt buộc gọi tool ở mỗi câu hỏi
   mới "kể cả khi bạn nghĩ mình đã biết câu trả lời" và cấm thêm bước ngoài kết quả tool; kiểm
   chứng ở cấu hình #1 (phiên `2da0c586`): tool được gọi ở 7/7 câu, câu chảy máu cam đọc đúng tài
   liệu ("cúi đầu về phía trước và bóp chặt phần mềm của mũi trong 10 đến 15 phút"), câu rắn cắn
   không còn chi tiết bịa. Đổi lại latency trung bình tăng từ 3.30 s lên 5.01 s.
5. **STT nhận sai ngôn ngữ với câu ngập ngừng — nguyên nhân: STT + VAD.** Dù gửi `language=vi`,
   `gpt-4o-transcribe` trả "ບີສັນການທີ່ 아 Φελάμζι." và "ปี่สันกั้น Um... Uh... Phải làm gì?" cho câu
   "bị rắn cắn thì… phải làm gì"; "gọi xe cứu thương" thành "Quả xe kiểu thương". Với
   `VAD_STOP_SECS=0.2`, câu bị cắt thành đoạn ngắn ("Gọi xe cứu thương. O mai?" + "Sao mày?") nên
   model thiếu ngữ cảnh. Bot xử lý đúng theo policy (hỏi lại), nhưng tốn 2 lượt. Ở cấu hình #2
   (`VAD_STOP_SECS=0.6`, phiên `328449f0`) câu ngập ngừng tương tự được ghi trọn và đúng chữ: "Bị rắn
   cắn thì phải làm gì?". Lượt đầu tiên của phiên vẫn ra chữ Lào ("ໄປແສດກຽວເຖິງໂສມໄມ້."); đề xuất thêm `prompt` từ vựng sơ cứu cho STT.
6. **STT nghe "rắn cắn" thành "gián cắn" — nguyên nhân: STT; retrieval khớp nhầm nhưng LLM chặn
   được.** Ở phiên `2da0c586`, tool nhận query "sơ cứu khi bị gián cắn" và trả `found=True` (0.32
   điểm, khớp mục rắn cắn qua chữ "cắn"). LLM không đọc hướng dẫn rắn cắn mà trả lời "mình chưa có
   thông tin sơ cứu khi bị gián cắn" — prompt "chỉ dùng thông tin tool trả về" đóng vai lớp bảo vệ
   thứ hai sau `KB_MIN_SCORE`. Người dùng hỏi lại và nhận câu trả lời đúng.

## 5. Nâng cao C — đo latency tự động

`LatencyObserver` (`src/voice_agent/latency.py`) ghi một dòng `{"role": "latency", "latency_s": …}`
vào transcript sau mỗi lượt bot trả lời; `voice-agent latency logs/transcript-*.jsonl` in số lượt,
trung bình, p50/p90, min/max. Test: `tests/test_latency.py` (14 test, gồm một test đẩy frame Pipecat
thật qua observer).

| Cách đo | Số lượt | Latency TB (s) | p90 (s) |
| --- | ---: | ---: | ---: |
| Trước: bấm giờ thủ công / cộng TTFB trong log | TODO | TODO | TODO |
| Sau: `voice-agent latency` cùng phiên | TODO | TODO | TODO |
