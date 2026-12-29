# Vvoice · Thí nghiệm tạo giọng An

## Kết quả chính

Cùng seed giọng, thay mã âm thanh dùng để dẫn nhịp có thể thay đổi cả độ tự nhiên lẫn sắc thái vùng miền. Vì vậy ứng dụng giữ hai cách đọc của An. Với đoạn kể chuyện, bản Mượt nói liền hơi hơn. Khi cần tiếng miền Nam rõ hơn, nên thử bản Gốc trên chính câu định dùng.

Bộ kiểm tra cuối có 8 câu mới, tổng cộng 83 tiếng. Mỗi cấu hình đọc một lần với seed 1623, nhiệt độ 0,705, hệ số phạt lặp 1,14. Không chọn lại từng câu trong bảng. Số đo dùng âm thanh thô trước ghép và cân mức. Chỉ điểm tổng hợp tự động được trình bày.

| Cấu hình | UTMOS22 ↑ | Lỗi chép / 83 ↓ | Độ tương đồng giữa các câu ↑ | Tiếng/giây | Điểm miền Nam trung bình |
|---|---:|---:|---:|---:|---:|
| Vvoice Classic, seed 7149 (ZO) | 2,65 | 0 | 0,640 | 4,00 | 0,77 |
| 93559, chỉ vector ban đầu (ZR) | 2,86 | 2 | 0,649 | 3,31 | 0,62 |
| An · Gốc (ZS) | 2,94 | 0 | 0,716 | 3,32 | 0,75 |
| An · Mượt (ZA) | **3,68** | **0** | **0,720** | 3,46 | 0,34 |

So sánh ZS và ZA giữ nguyên vector giọng và thay mã dẫn nhịp. Chênh lệch UTMOS trung bình là +0,74. So với ZO, ZA tăng 1,04 điểm và cao hơn ở 8/8 câu, đồng thời đổi cả giọng và nhịp. Không thể quy toàn bộ chênh lệch với ZO cho một bước xử lý. Bộ chấm vùng miền đánh dấu 2/8 câu của ZA và 4/8 câu của ZS ở ngưỡng Nam ≥ 0,90. Đây là điểm của bộ phân loại, không phải xác suất một người nghe sẽ nhận là giọng Nam.

**Giới hạn quan trọng.** UTMOS22 là dự đoán của máy. Không có hội đồng người nghe. Tám câu không đại diện mọi ngữ cảnh, và máy chép khớp vẫn có thể bỏ qua sai thanh hoặc sai phụ âm. Trong các câu thăm dò trước đó, An · Mượt có một trường hợp “chạy” được máy nhận thành “chảy”. Ngay cả hai giọng cùng điểm nhận dạng cũng có thể tạo cảm giác khác nhau. Bài nghe A/B đo sở thích cá nhân giữa hai giọng khác nhau. Để tách riêng tác dụng của mã nhịp, so sánh thêm An · Gốc và An · Mượt trên cùng văn bản.

## Cách tạo một giọng mới

1. **Sinh ứng viên.** Vvoice Classic xoay một trong mười vector cũ. Với Vvoice, `design.initial` khởi đầu bằng nhiễu Gaussian độc lập 192 chiều. Từ ma trận chiếu người nói W của VieNeu, trừ trung bình mỗi cột để mô phỏng phần định tâm của LayerNorm. Tính G = 192 WᵀW / tr(WᵀW) sau khi định tâm. Mỗi khối 16 seed sinh 128 hướng z và thay z bằng (1 − a)z + aGz, với a lấy trong [0, 0,55]. Chuẩn hóa từng hướng. Khởi đầu ở hướng số 0 và lần lượt lấy hướng có cosine lớn nhất với tập đã chọn nhỏ nhất trong không gian chiếu. Mục tiêu là giảm trùng lặp trong khối. Đây là thuật toán thử nghiệm riêng, không huấn luyện phân phối giọng như TacoSpawn.
2. **Tự tạo mẫu.** Dùng hướng đã chọn có chuẩn √192, không có mã tham chiếu. Mô hình đọc “Sáng nay trời mát, mình đi bộ ra bờ sông chơi nha.” với seed đọc 2389. Lưu các mã codec 16 kênh C và vector b do bộ mã hóa người nói trích từ chính câu đó. Vector cuối v có hướng bằng chuẩn hóa của 0,25 × unit(z) + 0,75 × unit(b) và độ dài bằng chuẩn b. Với seed chưa lưu và nháp ngoài 1,65–4,80 giây, chế độ Gốc bỏ mã C. Hai mẫu đã chọn đều nằm trong khoảng trên.
3. **Chọn giọng.** Tổng hợp 80 nháp độc lập với seed 93504–93583. Chín nháp thỏa đồng thời F0 90–140 Hz, 3–5 tiếng/giây và bản chép khớp. Đây là kết quả đếm theo tiêu chí thăm dò. Vòng mở rộng thử 16 seed, kể cả cấu hình ngoài khoảng để xem khả năng đổi giọng, mỗi seed thêm 3 câu. Chọn 93559 làm An với độ trải cao độ rộng và 93535 làm Lâm có nhịp đều. Cả hai sinh từ đầu. Các mẫu cũ đóng vai trò đối chiếu.
4. **Đổi nhịp trong lúc tổng hợp.** An · Gốc dùng v của An và C do An tự sinh. Để có bản Mượt, tạo một câu trung gian “Hồi đó, hai đứa mình gọi có một ly cà phê thôi.” Hướng trung gian là chuẩn hóa của 0,68 × unit(v của An) + 0,32 × unit(v của Lâm), nhân với 13,5. Dùng mã C của Lâm cho lượt này. Chỉ lưu mã codec mới. Khi đọc nội dung của bạn, bộ giải mã dùng lại nguyên v của An cùng mã trung gian. Các hệ số được thử nghiệm bằng nghe và đo. Mã này cũng có thể mang thông tin âm sắc và vùng miền. Không có thao tác ép cao độ hay kéo giãn bản đọc cuối. Với seed Mượt chưa lưu, ứng dụng áp dụng cùng công thức và dùng Lâm làm mẫu phụ, riêng Lâm dùng An.
5. **Ổn định màu giọng.** Từ b và ba lần tự đọc, tính hướng trung bình bền vững bằng bốn lượt giảm trọng số của các vector xa trung tâm. Hướng này chỉ dùng để chấm các lượt, không ghi đè v. Chọn hai lượt sẽ thử seed gốc và seed cộng 173 theo modulo 2³². `natural.py` trừ điểm nếu gặp khoảng lặng dài, thời lượng bất thường hay dấu hiệu nói thêm. Câu đủ dài còn so cosine với hướng trung tâm. Bộ chọn không chạy ASR hoặc UTMOS. Chế độ mặc định đọc một lần.
6. **Ngắt và ghép.** `phrasing.py` giữ dấu hỏi và cảm thán riêng, kể cả câu ngắn bị bộ chuẩn hóa đổi thành dấu chấm. Quy hoạch động tách câu dài theo dấu phẩy, từ nối và độ dài, tránh ngắt ngay sau từ cần bổ ngữ. Các mốc nghỉ là tham số thực nghiệm. Sau khi đo phần yên ở hai đầu, chỉ bù thời gian nghỉ còn thiếu, giữ đệm cho phụ âm yếu, vuốt biên 3 ms và cân mức từng cụm trong phạm vi ±3 dB. Toàn đoạn có giới hạn đỉnh mẫu 0,87. Đây là quy tắc xấp xỉ, không phải bộ phân tích cú pháp.

## Đo màu giọng và tính mới

Dùng WeSpeaker ResNet34-LM độc lập với encoder 192 chiều dùng khi tạo giọng. Chuẩn hóa vector 256 chiều của từng WAV, lấy trung bình cosine của 28 cặp câu khác nhau trong cùng cấu hình. Điểm cao hơn cho thấy giọng ít thay đổi theo thước đo này.

So trung tâm 8 câu An · Mượt với trung tâm 3 câu hiệu chuẩn của từng giọng Vvoice Classic, cosine lần lượt là 0,441 với 7149, 0,456 với 7142 và 0,470 với 7162. Đối chiếu dương, 7149 so với chính bộ hiệu chuẩn của nó đạt 0,911. So sánh này chỉ bao phủ ba giọng cũ. Không có cơ sở xác nhận An khác mọi người trong dữ liệu huấn luyện hay trên thế giới.

## Tái lập

Chạy các lệnh sau từ thư mục gốc Vvoice sau khi [cài đặt](../README.md). Với gói Windows có sẵn Python, thay `python` bằng `runtime\python.exe -B` cho ba công cụ đầu. Đặt tên thư mục đầu ra chưa tồn tại.

- `python Lab/test_vvoice.py` kiểm tra ngắt câu, bảo toàn dấu, giới hạn đầu vào, tạo seed, ghép âm thanh và xử lý hai lượt.
- `python Lab/derive.py new-profiles` dựng lại hai hồ sơ và mã Mượt từ trọng số gốc. Trên máy kiểm thử, hai vector khớp từng phần tử và cả ba bộ mã giống hệt. Công cụ không ghi đè hồ sơ trong ứng dụng.
- `python Lab/audit.py` tính lại bảng từ kết quả lưu. Thêm `--render raw` để xuất lại 32 WAV thô từ 8 câu. Tệp `audit_vectors.npz` chứa vector WeSpeaker đã chuẩn hóa của từng nhóm và ba trung tâm đối chiếu.
- Để chấm lại trong môi trường riêng, dùng `python Lab/score.py raw`. Cài thêm sherpa-onnx 2.0.4, torch CPU và safetensors. Các mô hình chấm độc lập không kèm theo. Từ thư mục hiện hành cần có `asr/config.json` là bảng token và ba tệp `*-epoch-20-avg-10.int8.onnx` của hynt, `verify/voxceleb_resnet34_LM.onnx`, `quality/utmos22_strong.onnx` và `accent/model.safetensors`. Kết quả vào thư mục mới scores. Đọc điều khoản của mỗi mô hình trước khi dùng riêng.
- `Lab/screen_vvoice.csv` lưu 80 nháp. `calibration.csv` lưu các câu hiệu chuẩn. `trials.csv` lưu các thử nghiệm, bao gồm mẫu lỗi. Giá trị trống chỉ phép đo chưa thực hiện. `audit.csv` và `audit_summary.json` lưu phép đo cuối. Mục `wrong` là số thao tác sửa chuỗi tiếng sau khi hạ chữ thường và bỏ dấu câu, vẫn giữ dấu thanh. F0 đo bằng Praat với hai cách dò trong `Lab/measure.py`. Cột HNR của Vvoice là trung vị Praat CC ở các khung hợp lệ, không đối chiếu trực tiếp cột HNR trong tệp cũ.

## Nguồn và phạm vi áp dụng

- [Stanton và cộng sự, Speaker Generation, ICASSP 2022](https://research.google/pubs/speaker-generation/) gợi ý việc tạo người nói bằng lấy mẫu và đánh giá độ khác biệt.
- [Francis và cộng sự, Interpolating Speaker Identities for Synthetic Voice Generation, SSW 2025](https://www.speech.kth.se/~jocke/publications/francis25_ssw.pdf) gợi ý thử nội suy. Ở đây hai đầu đều do chương trình tự sinh.
- [Nguyễn và cộng sự, Interspeech 2014](https://www.isca-archive.org/interspeech_2014/nguyen14_interspeech.html) và [Trang và cộng sự, Interspeech 2021](https://www.isca-archive.org/interspeech_2021/trang21_interspeech.pdf) nghiên cứu ranh giới ngữ điệu tiếng Việt. Vvoice chỉ dùng quy tắc nhẹ chạy cục bộ.
- [Phạm Thị Thu Hà và Marc Brunelle, 2019](https://doi.org/10.1075/slcs.211.02ha) nghiên cứu câu hỏi miền Nam. Vì lên giọng không phải dấu hiệu bắt buộc, chương trình giữ dấu hỏi và để mô hình phát âm.
- [Saeki và cộng sự, UTMOS, Interspeech 2022](https://www.isca-archive.org/interspeech_2022/saeki22c_interspeech.html) trình bày dự đoán MOS. Phép thử này dùng riêng [UTMOS22 Strong dạng ONNX](https://huggingface.co/OpenVoiceOS-Model-Exports/utmos-onnx), không dùng toàn bộ tổ hợp của bài báo.
- Các công cụ đối chiếu gồm [Zipformer của hynt](https://huggingface.co/hynt/Zipformer-30M-RNNT-6000h), [WeSpeaker](https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet34-LM) và [bộ phân loại vùng của thangquang09](https://huggingface.co/thangquang09/wav2vec2-base-vi-accent-classification). Các mã phiên bản lưu trong Lab/evaluators.json.
