# Vvoice · Tạo giọng tiếng Việt

An là giọng nam tổng hợp có seed 93559. Chọn **An · Mượt** để kể chuyện, hoặc **An · Gốc** để thử cách đọc chậm và đậm chất Nam hơn. Hai bản dùng chung vector giọng, khác mẫu nhịp. Giọng **Lâm** có chất trầm và cách đọc liền hơi. Vvoice chạy trực tiếp trên máy, không cần thu giọng mẫu.

## Nghe trong một phút

- Mở **Audio/Vvoice-An.wav** để nghe An · Mượt kể chuyện quán cà phê trong 14,32 giây. Mẫu này được tải từ giao diện với đoạn đầu tiên, seed đọc 1623, nhiệt độ 0,705, một lượt mỗi cụm.
- **Audio/Vvoice-Lam.wav** là bản nghe thử giọng Lâm, seed giọng 93535.
- **Audio/Vvoice-So-Sanh.wav** phát hai câu bằng Vvoice Classic giọng 7149, sau đó lặp lại đúng hai câu bằng An · Mượt. **Audio/Vvoice-An-Goc.wav** cho phép đối chiếu hai cách kể chuyện của An.
- Muốn tự chấm mà chưa biết tên giọng, mở **NGHE-THU.html** trực tiếp. Mỗi câu được xáo thứ tự A/B. Nghe hết hai bản rồi chọn bản bạn thích hơn hoặc ngang nhau. Sau 8 câu, trang hiện kết quả trên máy bạn. Giữ nguyên thư mục Audio bên cạnh trang này.

## Tạo bản đọc trên Windows x64

Nếu bạn tải mã từ GitHub, hãy cài theo [README](README.md) rồi bắt đầu ở bước 2.

1. Giải nén **Vvoice-Windows.zip** vào một thư mục có đường dẫn ngắn. Mở thư mục **Vvoice** rồi chạy **CHAY.cmd**. Giữ cửa sổ lệnh mở. Nếu trình duyệt không tự mở, dùng địa chỉ 127.0.0.1 in trong cửa sổ đó.
2. Chọn giọng, nhập văn bản và bấm **Tạo bản đọc**. Đổi seed cách đọc để thay cách nhả chữ. Đổi seed giọng để thử một người nói tổng hợp khác. Chọn **Tải WAV** để lưu tệp mono 48 kHz, 24 bit.
3. Để tạo giọng mới, bấm **Tạo seed mới**. Lần đầu, máy tạo sẵn một câu thử. Seed ngẫu nhiên có thể cho giọng nam, nữ hoặc khác vùng. Để dùng lại hãy giữ đúng chế độ, seed giọng, seed cách đọc, nhiệt độ, số lượt và nội dung, kể cả dấu câu. Tối đa 220 tiếng theo khoảng trắng, 1.200 ký tự, 24 cụm và 300 âm tiết sau chuẩn hóa. Nên viết số phức tạp thành chữ.
4. Dùng dấu phẩy để ngắt nhẹ, xuống dòng để nghỉ dài. Có thể gõ [cười], [thở dài] hoặc [hắng giọng]. Các hiệu ứng này tùy câu, không tự chèn. Trong **Nhịp đọc và cách chọn lượt**, chọn hai lượt để máy ưu tiên màu giọng ổn định khi lời dài. Chế độ này tốn gần gấp đôi công suy luận và không đối chiếu từng chữ.
5. Đóng cửa sổ dòng lệnh hoặc nhấn Ctrl+C để dừng. Toàn bộ xử lý giọng diễn ra trên CPU tại máy, không cần dịch vụ đám mây.

Nếu Windows báo thiếu MSVCP140.dll, MSVCP140_1.dll hoặc lỗi nạp thư viện ONNX, xem [Microsoft Visual C++ Redistributable x64](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/). Máy cần môi trường Visual C++ tương thích. Không chạy chương trình từ bên trong trình xem ZIP.

## Những gì đã kiểm tra

Đã thực hiện tổng hợp trên Linux x64 với Python 3.12, VieNeu 3.9.2, sea-g2p 0.13.1 và ONNX Runtime 1.32.0. Đã kiểm tra giao diện Chromium, tải WAV, 9 kiểm thử, tạo lại hồ sơ bằng mã, seed mới và chế độ hai lượt. Chưa chạy trực tiếp CHAY.cmd trên Windows. Từng CPU có thể sinh mẫu khác.

Gói Windows có sẵn mã nguồn và trọng số. Bản mã nguồn tải trọng số bằng `python download_models.py`. Xem [hướng dẫn cài đặt](README.md).

## Giới hạn

An được tạo từ các lần tự đọc của mô hình đã học sẵn. Không dùng bản ghi để sao chép một người cụ thể. Không thể loại trừ khả năng trùng giọng người thật. Giọng có thể đổi vùng, đọc sai dấu, nuốt chữ hoặc ngắt chưa hợp lý. Nghe lại câu quan trọng trước khi sử dụng.

Xem [báo cáo thử nghiệm](docs/NGHIEN-CUU.md) để đọc thuật toán, cách thử và giới hạn của điểm số. [Vvoice Classic](docs/VVOICE-CLASSIC.md) mô tả cách tạo các giọng Ấm nhẹ, Linh hoạt và Trầm sâu.
