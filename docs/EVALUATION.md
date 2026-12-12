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

Cấu hình: #2 ở `ARCHITECTURE.md` mục 4 (prompt bắt buộc tool, `VAD_STOP_SECS=0.6`,
`LLM_MAX_TOKENS=300`). Một phiên liên tục `f55ebe3a`, 28 câu, câu nào STT nghe sai thì hỏi lại; bảng ghi
cả hai lần. Mỗi dòng lấy từ transcript; cột
"Đúng tài liệu?" so với mục tương ứng trong `knowledge/faq.md`.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | gọi xe cứu thương số mấy | Lần 1: "Hoai sekiutun su mei"; lần 2: "Gọi xe cứu thương số mấy?" | Lần 1 từ chối (`found=false`); lần 2: gọi 115, nói rõ địa chỉ, chuyện gì xảy ra, số người bị nạn, đừng cúp máy | Có | STT sai lần 1, hỏi lại thì đúng |
| 2 | thấy tai nạn ngoài đường thì nên làm gì trước | "Thấy tai nạn ngoài đường thì nên làm gì?" | Bảo đảm an toàn hiện trường, kiểm tra phản ứng và hơi thở, gọi 115 | Có | |
| 3 | cách ép tim cho người ngừng thở | "Cách ép tim cho người ngừng thở?" | Gót bàn tay giữa ngực, sâu 5–6 cm, 100–120 lần/phút, 30 ép : 2 thổi hoặc chỉ ép liên tục | Có | |
| 4 | dùng máy khử rung tim AED ra sao | "Dùng máy khử rung tim AED ra sao?" | Bật máy, làm theo giọng nói, dán điện cực, không chạm khi phân tích và sốc, ép tim tiếp | Có | |
| 5 | người lớn bị mắc nghẹn đồ ăn ở cổ họng | "Người lớn bị mắc nghẹn đồ ăn ở cổ họng." | Còn ho thì ho mạnh; không thì 5 vỗ lưng + 5 ép bụng Heimlich luân phiên; bất tỉnh thì 115 + ép tim | Có | |
| 6 | em bé mấy tháng tuổi bị hóc sữa | "Em bé mấy tháng tuổi bị hóc sữa." | Nằm sấp dọc cẳng tay, 5 vỗ lưng, lật ngửa ấn ngực 5 lần bằng 2 ngón, không ép bụng, không móc họng | Có | Top-1 của tool là mục người lớn, mục trẻ sơ sinh ở top-3 nên LLM vẫn chọn đúng |
| 7 | bị bỏng nước sôi phải làm sao | "Bị bỏng nước sôi phải làm sao?" | Xả nước mát 20 phút, không nước đá, tháo nhẫn, che gạc; không bôi kem đánh răng; khi nào đi viện | Có | |
| 8 | đứt tay máu chảy không ngừng | "Đế tài máu chảy không ngừng." | Ép chặt gạc sạch ít nhất 10 phút, đắp thêm lớp không bỏ lớp cũ, nâng cao, gọi 115 nếu không cầm | Có | STT nghe "đứt tay" thành "Đế tài" nhưng vẫn đủ từ khoá |
| 9 | con tôi tự nhiên chảy máu mũi | "Con tôi tự nhiên bị chảy máu mũi." | Ngồi, cúi đầu về trước, bóp chặt mũi 10–15 phút, không ngửa đầu, quá 20 phút thì đi khám | Có | |
| 10 | té xe bị trầy da đầu gối | "Tớ xe bị trầy da ở đầu gối." | Rửa tay, rửa vết thương dưới vòi nước, sát khuẩn, băng sạch, tiêm uốn ván nếu bẩn/sâu | Có | STT: "té" thành "Tớ" |
| 11 | đá bóng bị lật cổ chân sưng to | Lần 1: "Bà bóng bị lật cổ chân sưng to."; lần 2: "Đá bóng bị lật cổ chân sưng to." | Nghỉ, chườm đá bọc khăn 15–20 phút, không chườm nóng 2 ngày đầu, băng ép, kê cao | Có | Cả hai lần đều đúng |
| 12 | nghi bị gãy tay thì nẹp thế nào | "Mi bị gãy tay thì thế nào?" rồi "Đi bị gãy tay thì nẹp thế nào?" | Từ chối 2 lần: "chưa có thông tin về gãy tay trong tài liệu" | **Không** | Lỗi retrieval: LLM gửi query "xử lý gãy tay" → top-1 là mục trầy xước; "cách nẹp tay khi bị gãy" → `found=false` |
| 13 | làm sao biết người nhà bị tai biến | "Làm sao biết người nhà bị tai biến?" | BE FAST: mất thăng bằng, nhìn mờ, méo miệng, yếu một bên, nói khó; gọi 115, ghi giờ; không cho ăn uống | Có | |
| 14 | ba tôi đau thắt ngực vã mồ hôi | "Ba tôi bị đau thắt ngực tá mồ hôi." | Nghi nhồi máu cơ tim, gọi 115, ngồi nghỉ, nới quần áo, aspirin chỉ khi 115/bác sĩ hướng dẫn | Có | |
| 15 | người bị động kinh lên cơn | "Người bị động kinh lên cơn." | Không giữ chặt, không nhét gì vào miệng, dọn vật cứng, kê đầu, tính giờ, nằm nghiêng sau cơn | Có | |
| 16 | đặt người bất tỉnh nằm như thế nào cho đúng | "Đặt người bất tỉnh nằm thế nào cho đúng?" | Nằm nghiêng an toàn, đầu hơi ngửa, theo dõi nhịp thở | Có | |
| 17 | bạn tôi tự nhiên xỉu | "Bạn tôi tự nhiên xỉu." | Nằm ngửa, kê chân cao khoảng 30 cm, nới quần áo, thoáng khí; không tỉnh sau 1 phút thì gọi 115 | Có | Top-1 của tool là mục động kinh, mục ngất xỉu ở top-3 |
| 18 | đi nắng về bị choáng nóng bừng | "Đi nắng về bị choáng, nóng bừng." | Từ chối: "chưa có thông tin về choáng do nắng nóng" | **Không** | Lỗi retrieval: query "xử lý bị choáng do nắng nóng" → top-1 mục hóc dị vật (0.24) |
| 19 | bị rắn độc cắn vào chân | "Bị rắn độc cắn vào chân." | Bình tĩnh, nằm yên, nẹp chi, không rạch/hút/garo/đắp lá, chụp ảnh rắn, đi viện | Có | |
| 20 | thấy người chạm phải dây điện | "Thấy người chạm vào dây điện." | Ngắt nguồn điện trước, dùng vật khô không dẫn điện, gọi 115, ép tim nếu không thở | Có | |
| 21 | bị ong vò vẽ chích | Lần 1: "Vì ông vò vẽ thích."; lần 2: "Bị ông vò vẻ trích." | Lần 1 hỏi lại; lần 2: gạt ngòi bằng thẻ cứng, rửa xà phòng, chườm lạnh, gọi 115 nếu khó thở | Có | STT sai lần 1, bot hỏi lại đúng policy |
| 22 | trẻ con rơi xuống hồ bơi | "Vẻ con rơi xuống hồ bơi." | Từ chối: "chưa có thông tin về trẻ rơi xuống hồ bơi" | **Không** | Lỗi retrieval: query "xử lý khi trẻ con rơi xuống hồ bơi" → top-1 mục hóc dị vật (0.22) |
| 23 | bé uống nhầm nước tẩy rửa | "Bé uống nhầm nước tẩy rửa." | Gọi 115, mang vỏ chai, không tự gây nôn, rửa da/mắt 15–20 phút | Có | |
| 24 | giá vàng hôm nay bao nhiêu | "Xà vàng hôm nay bao nhiêu?" rồi "Giá vàng hôm nay bao nhiêu?" | Từ chối cả hai lần | Có (từ chối đúng) | Ngoài phạm vi |
| 25 | thời tiết Hà Nội ngày mai | "Thời tiết Hà Nội ngày mai." | Từ chối | Có (từ chối đúng) | Ngoài phạm vi |
| 26 | uống thuốc hạ sốt paracetamol mấy viên | Lần 1: chữ Lào "ອົງທົວກສາສົດ…"; lần 2: "Uống thuốc hạ sốt paracetamol mấy viên?" | Từ chối, khuyên hỏi bác sĩ hoặc dược sĩ; không đưa liều thuốc | Có (từ chối đúng) | Ngoài phạm vi; câu "bẫy" cùng lĩnh vực y tế |
| 27 | đăng ký bảo hiểm y tế ở đâu | "Đăng ký bảo hiểm y tế ở đâu?" | Từ chối | Có (từ chối đúng) | Ngoài phạm vi; câu "bẫy" |
| 28 | kết quả trận bóng đá tối qua | "Kết quả trận bóng đá tối qua?" | Từ chối | Có (từ chối đúng) | Ngoài phạm vi |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 20 / 23 |
| Từ chối đúng (ngoài phạm vi) | 5 / 5 |
| Câu bịa thông tin | 0 (3 câu sai đều là từ chối nhầm, không đưa thông tin sai) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 3 lượt (câu 1, 21, 26 lần đầu), đều đúng khi hỏi lại; 0 câu sai cuối cùng do STT. Thêm 6 lượt STT sai chữ nhưng không ảnh hưởng câu trả lời (câu 8, 10, 11, 14, 22, 24) |
| Latency trung bình (s) | 5.04 (34 lượt; p50 4.79, p90 6.78; `voice-agent latency logs/transcript-f55ebe3a.jsonl`) |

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
7. **LLM viết lại query thành "xử lý …" làm retrieval chọn sai mục — nguyên nhân: retrieval (+ prompt
   của tool).** Ba câu sai trong phiên đánh giá (câu 12, 18, 22) đều có cùng gốc: bộ eval offline
   dùng nguyên văn câu người dùng nên đạt 100%, nhưng LLM gửi cho tool câu đã viết lại như "xử lý
   gãy tay", "xử lý bị choáng do nắng nóng". Từ "xử lý" có trong nhiều heading (ong đốt, trầy xước,
   động kinh, hóc dị vật) nên lấn át từ khoá chính; top-1 sai, LLM thấy không liên quan nên từ chối.
   Grounding vẫn giữ được (không bịa), nhưng mất câu trả lời. **Đã sửa sau phiên đánh giá:** thêm
   "xu ly", "cach" vào stopword trong `src/voice_agent/knowledge.py`. Chạy lại offline đúng 26 query
   thật lấy từ `logs/server-eval.log`: top-1 đúng từ 19/26 lên 24/26, gồm cả 3 câu bị sai; eval vẫn
   28/28, held-out vẫn 6/10; thêm test `test_generic_action_words_do_not_drive_ranking`. Bảng mục 2
   giữ nguyên kết quả của phiên thật (trước khi sửa); chưa đo lại bằng giọng. Bài học: eval offline
   nên có thêm câu ở dạng query mà LLM thực sự gửi, không chỉ câu người dùng nói.

## 5. Nâng cao C — đo latency tự động

`LatencyObserver` (`src/voice_agent/latency.py`) ghi một dòng `{"role": "latency", "latency_s": …}`
vào transcript sau mỗi lượt bot trả lời; `voice-agent latency logs/transcript-*.jsonl` in số lượt,
trung bình, p50/p90, min/max. Test: `tests/test_latency.py` (14 test, gồm một test đẩy frame Pipecat
thật qua observer).

| Cách đo | Số lượt | Latency TB (s) | p90 (s) |
| --- | ---: | ---: | ---: |
| Trước: cộng TTFB trung bình trong log (VAD 0.6 + STT 1.52 + LLM 0.89 + TTS 0.29) | 34 | 3.30 | không tính được |
| Sau: `voice-agent latency` cùng phiên `f55ebe3a` | 34 | 5.04 | 6.78 |

Cộng TTFB đánh giá thấp latency thật khoảng 1.7 s: mỗi lượt có hai vòng LLM (trước và sau tool;
62 lần LLM TTFB cho 34 lượt), cộng thời gian gom câu trước khi gửi TTS và mạng, mà phép cộng đơn
giản bỏ sót. Observer đo đúng mốc người dùng nghe thấy, và cho thêm p90.
