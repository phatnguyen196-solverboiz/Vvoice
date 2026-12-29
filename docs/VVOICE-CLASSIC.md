# Vvoice Classic • Giọng nam miền Nam

## Nghe mẫu

Mở Audio/Vvoice-7149.wav trước. Câu đầu hồi tưởng, câu sau nói nhỏ hơn ở cuối ý. Hai lần đọc cùng giữ seed giọng 7149 và seed cách đọc 1796. Khoảng ngắt ghép giữa hai file là 0,34 giây. F0 trung vị của bản hoàn chỉnh xấp xỉ 114 Hz, khoảng từ phân vị 10 đến 90 là 97–142 Hz. F0 là tần số cơ bản của phần hữu thanh, chỉ phản ánh một phần cảm giác trầm và sáng.

Audio/So-sanh.wav lần lượt phát 7149, 7142, 7162 trên cùng một câu, cùng seed đọc 1623. Audio/Banh-mi-7142.wav thử một đoạn thoại có câu hỏi. Tất cả đều là WAV mono 48 kHz 24 bit. Các bản ghép đã cân âm lượng từng câu, lọc trầm dưới 53 Hz và chỉnh EQ nhẹ, không đổi cao độ đầu ra. File settings.json lưu các thông số, mỗi số đứng riêng trong parts là khoảng lặng tính bằng giây.

## Chạy Vvoice Classic

Khởi động Vvoice theo [hướng dẫn cài đặt](../README.md). Chọn **Ấm nhẹ** (7149), **Linh hoạt** (7142) hoặc **Trầm sâu** (7162). Giao diện sẽ chọn chế độ Vvoice Classic. Nhập nội dung rồi bấm **Tạo bản đọc**. Chọn **Tải WAV** để lưu.

Các mẫu đã ghép trong Audio dùng thiết lập ghi ở Audio/settings.json. Xem [hướng dẫn sử dụng](../DOC-TRUOC.md) để biết cách đổi nhịp đọc và giới hạn độ dài.

## Điều rút ra từ bốn bản thu

Tổng thời lượng khoảng 240 giây. Đánh dấu theo lượt nói, không xác định danh tính hay đếm người duy nhất giữa các clip. Các mốc dưới đây chỉ dẫn đến đoạn nghe, số đo dùng các khoảng con trong Lab/turns.csv. Tốc độ tính xấp xỉ bằng số tiếng chia cho thời lượng khoảng đã chọn, có tính chỗ ngập ngừng bên trong. Phần đọc nhanh, từ ngoại ngữ và cắt dựng có thể làm lệch kết quả.

| Tệp và khoảng giây | F0 trung vị | Tiếng/giây | Đặc điểm |
|---|---:|---:|---|
| A1 • Mời rượu, 0–16 | 106 Hz | 3,6 | Mở câu ở tông cao hơn, hạ dần rồi ngập ngừng. Đầu đoạn khoảng 140 Hz, khi mời khoảng 94 Hz. |
| A2 • 16–18, 52–56, 92–97 | 106 Hz | 3,9 | Lời đáp ngắn, gọn. Dải biến thiên khoảng 5 bán âm, hẹp hơn A1 dù cùng trung vị. |
| A3 • 22–39 | 97 Hz | 4,1 | Trầm và hơi sạn. Đoạn cuối dồn chữ, không cần hạ giọng thêm. |
| A4a và A4b • 41–48, 76–90, 103–155 | 115 và 109 Hz | 4,4 và 3,9 | Lúc hỏi nhấc tông, khi giải thích tách ý và chừa khoảng chờ dài. |
| A5 và A6 • 155–164 | — | — | Chuyển sang giọng giới thiệu rồi giọng cao hơn, loại khỏi mẫu hội thoại. |
| B1, B2 và B3 • Hỗ trợ sân khấu, 0–5,1 / 5,2–12,8 / 13–16,4 | 152 / 143 / 120 Hz | 6,4 / 7,9 / 7,1 | Lần lượt là lời hỏi nhiều nhấn, đáp dồn, rồi đáp trầm hơn. B1 lẫn hiệu ứng. Từ khoảng 16,4 giây là tiết tấu biểu diễn. |
| C1, C2 và lượt đáp • Xào một bài, 0–4,4 / 4,5–10 / 14–16,3 | 163 / 149 / 139 Hz | 5,6 / 5,9 / 6,1 | Đổi lượt nhanh, giọng sáng. Lúc gọi khán giả lên khoảng 244 Hz. Loại tiếng reo, cười, cảm thán bị ngắt và nhạc cuối. |
| D1 • Buồn chán, 0–22,7 | Không dùng | 4,6 | Một giọng nam nổi bật. 10,32–12,52 giây chậm còn khoảng 2,7 tiếng/giây, sau đó trên 5. Đến 19,12–21,12 giây lại chậm còn 2,5. |

D nổi bật ở cách kéo dài từ mang ý chính, rồi thu gọn các tiếng nối. Khi thay dải lọc, F0 trung vị đo được đổi từ 231 Hz xuống khoảng 179 Hz với lọc 100–3700 Hz. Chỉ 37% khung gốc qua điều kiện. Vì vậy chỉ tham khảo nhịp của D, không dùng số 231 Hz để đặt tông. Không dùng mức thay đổi tốc độ này như một hiệu ứng kéo giãn đồng loạt. Mẫu 7149 chủ yếu thử đổi nhịp bằng cách chia câu và chọn lượt đọc.

Để đo lại, dùng FFmpeg xuất từng nguồn thành WAV mono 16 kHz, đặt tên A.wav đến D.wav theo bảng. Cài numpy, soundfile và praat-parselmouth, rồi chạy python Lab/measure.py thu_muc_wav thu_muc_ket_qua với thư mục đích đã tạo. Mỗi 10 ms, giữ khung có hai ước lượng Praat AC và CC chênh dưới một bán âm, đủ mạnh và đủ năng lượng. Hai cách đo vẫn có thể cùng bám nhạc. Lab/summary.json và Lab/turns.csv lưu cả các chỉ báo chưa đáng tin để đối chiếu.

## Thuật toán và giới hạn

Ý tưởng nghiên cứu dựa trên [Speaker Generation, Stanton và cộng sự, ICASSP 2022](https://research.google/pubs/speaker-generation/). TacoSpawn học phân phối người nói. Thử nghiệm này dùng quy tắc lấy mẫu hình học trên mô hình tiếng Việt đã huấn luyện sẵn.

1. Mỗi seed chọn đúng một trong 10 cấu hình tổng hợp của Vvoice. Chúng cùng xuất phát từ seed 91730, qua các lượt tự đọc và thay đổi cộng hưởng, cao độ, độ biến thiên và thời lượng của bản nháp. Mỗi cấu hình chứa một vector 192 chiều và mã âm thanh tổng hợp. Không dùng bản ghi hay vector người nói từ bốn clip làm đầu vào tổng hợp.
2. Trong random_voice.py, lấy mẫu Gaussian z, định hướng bằng ma trận chiếu W của mô hình trong freevoice.py. Với G = WᵀW, hướng ban đầu tỉ lệ với (1 − α)z + α·192·Gz/tr(G). Gọi u là vector đơn vị của cấu hình đã chọn. Loại thành phần song song với u rồi chuẩn hóa để có hướng d.
3. Vector mới bằng ‖v‖·(u cos θ + d sin θ). Góc θ trong khoảng 0,37–1,38 radian. Cách này giữ chuẩn vector. Phần mã âm thanh của cấu hình vẫn ảnh hưởng mạnh đến giọng và nhịp. Các seed có thể giống nhau. Mô hình đã học từ tiếng nói thật, không có đảm bảo độc nhất.
4. Cố định seed đọc 1623, nhiệt độ 0,705 trên một câu gồm 13 tiếng, thử 36 seed giọng liên tiếp từ 7130 đến 7165. Dùng thống kê A–D đặt ngưỡng thực nghiệm sau khi khảo sát. Lọc F0 97–132 Hz, độ trải 5–9 bán âm, 3,60–4,65 tiếng/giây, điểm miền Nam từ 0,90 và bản chép tự động khớp. Sáu seed qua vòng đầu. Thử thêm câu mới và nghe để chọn ba màu tương phản. Chạy python Lab/select_voice.py để lọc lại bảng có sẵn.
5. Lab/screen.csv lưu 81 lần đọc gồm cả mẫu lỗi. Tên R7149_4_1 biểu thị seed 7149, câu số 4, lần thử 1. Seed đọc bằng 1623 + 173 × lần thử. Cột south dùng wav2vec2 của thangquang09, wrong là số thao tác sửa bản chép Zipformer, st là 12 log₂(P90/P10), hnr là trung vị tỷ lệ hài trên nhiễu tính bằng dB, mos là dự đoán UTMOS22. Không có chấm điểm người nghe độc lập. Bộ lọc này không chứng minh chuẩn vùng hoặc phát âm đúng dấu.
6. Để tránh tải thêm các mô hình đánh giá, giao diện chỉ lọc trước các cấu hình tb, tg, td, wc, tc với góc 0,39–0,78. Mỗi seed vẫn cần nghe thử. Âm cuối có thể bị nuốt, nhất là khi câu dài. Bốn bản thu chỉ đủ tham khảo cách nói. Không huấn luyện lại mô hình.

Xem thông tin tác giả và mô hình nền trong [NOTICE.txt](../NOTICE.txt). Không kèm bản thu nguồn hoặc nhạc nền.
