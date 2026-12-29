# Vvoice

Tạo giọng đọc tiếng Việt từ một con số. Chọn **seed giọng** để giữ màu giọng, đổi **seed cách đọc** để thử nhịp kể khác. Vvoice chạy trên CPU, không cần thu giọng mẫu và xuất WAV mono 48 kHz, 24 bit.

[Nghe Vvoice Classic và An trên cùng hai câu](Audio/Vvoice-So-Sanh.wav) · [Cách sử dụng](DOC-TRUOC.md) · [Kết quả thử nghiệm](docs/NGHIEN-CUU.md)

## Nghe thử

Thử nghe An kể chuyện quán cà phê ở cả hai bản. Để ý khoảng nghỉ sau câu hỏi đầu tiên và cách giọng hạ xuống cuối câu.

| Bản đọc | Seed giọng | Điểm để nghe |
| --- | ---: | --- |
| [An · Mượt](Audio/Vvoice-An.wav) | 93559 | Nhịp kể liền hơi |
| [An · Gốc](Audio/Vvoice-An-Goc.wav) | 93559 | Ngắt rõ hơn, cùng vector giọng với bản Mượt |
| [Lâm](Audio/Vvoice-Lam.wav) | 93535 | Chất trầm, nhịp đều |

Muốn tự chấm mà chưa biết tên giọng, tải dự án về và mở **[NGHE-THU.html](NGHE-THU.html)** trong trình duyệt. Bài nghe xáo trộn thứ tự của An · Mượt và Vvoice Classic 7149 trên 8 câu. Chỉ cần giữ thư mục `Audio` bên cạnh tệp HTML. Bạn có thể nghe ngay mà không cần cài Python.

<details>
<summary>Xem giao diện tạo giọng</summary>

![Giao diện Vvoice với giọng An và đoạn kể chuyện quán cà phê](docs/Vvoice.png)

</details>

## Chạy trên Windows x64

Nếu đã tải **Vvoice-Windows.zip** từ mục **Releases**, giải nén toàn bộ rồi mở **Vvoice → CHAY.cmd**. Giữ cửa sổ lệnh mở trong lúc dùng. Bản này có sẵn Python và mô hình. Nếu tải mã nguồn bằng **Code → Download ZIP**, hãy làm theo phần dưới.

## Chạy từ mã nguồn

Dùng **Python 3.12, 64 bit**. Mở terminal trong thư mục chứa `vvoice.py`. Lần cài đầu cần mạng để tải các gói Python và khoảng 239 MB mô hình. Sau đó Vvoice tổng hợp giọng ngoại tuyến.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-deps -r requirements.txt
.\.venv\Scripts\python.exe download_models.py
.\.venv\Scripts\python.exe vvoice.py
```

Những lần sau có thể mở `CHAY.cmd` trực tiếp.

### Linux x64

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --no-deps -r requirements.txt
python download_models.py
python vvoice.py
```

Nếu trình duyệt không tự mở, dùng địa chỉ `http://127.0.0.1` kèm cổng in trong terminal. Chọn giọng, nhập văn bản rồi bấm **Tạo bản đọc**. Dùng **Tải WAV** để lưu. Dừng ứng dụng bằng **Ctrl+C**.

- Tệp [requirements.txt](requirements.txt) liệt kê bộ thư viện tối thiểu cho phần tổng hợp CPU. Giữ tùy chọn `--no-deps` khi cài.
- [download_models.py](download_models.py) tải đúng phiên bản trong [models.json](models.json) và kiểm tra kích thước cùng SHA-256. Nếu mạng ngắt, chạy lại lệnh tải. Tệp hợp lệ sẽ được giữ nguyên.
- Nếu đã có gói Windows, có thể chép nguyên thư mục `weights` cạnh `vvoice.py` rồi chạy `python download_models.py --check` bằng Python 3.12. Chế độ kiểm tra không truy cập mạng.

## Từ seed đến giọng nói

Vvoice dùng [VieNeu v3 Turbo](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo) đã huấn luyện sẵn và bộ giải mã [MOSS Audio Tokenizer](https://huggingface.co/OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX). Phần thử nghiệm của dự án nằm ở cách tạo giọng, chọn nhịp và xử lý câu tiếng Việt.

1. [design.py](design.py) tạo vector 192 chiều từ seed, cho mô hình đọc thử rồi dùng chính câu vừa sinh để điều chỉnh màu giọng.
2. [natural.py](natural.py) giữ hồ sơ giọng và chọn cách đọc. Ở chế độ Mượt, An dùng mã nhịp khác nhưng giữ nguyên vector giọng.
3. [phrasing.py](phrasing.py) chia câu, tính khoảng nghỉ và ghép các cụm thành một bản đọc.

Trong thử nghiệm **8 câu, 83 tiếng**, điểm UTMOS22 trung bình của An tăng từ **2,94** ở bản Gốc lên **3,68** ở bản Mượt. Đây là dự đoán tự động trên một tập nhỏ. Sắc thái vùng miền cũng thay đổi. Giọng sinh ra có thể giống người thật, đọc sai dấu hoặc nuốt chữ.

## Kiểm tra và tái lập

Sau khi cài các thư viện, chạy hai lệnh sau trong môi trường Python của dự án. Trên Windows, thay `python` bằng `.\.venv\Scripts\python.exe` hoặc `.\runtime\python.exe` nếu dùng gói có sẵn. Cả hai lệnh dùng dữ liệu đi kèm, không cần tải mô hình.

```bash
python Lab/test_vvoice.py
python Lab/audit.py
```

Lệnh đầu kiểm tra cách tạo giọng, tách câu và ghép âm. Lệnh sau tính lại bảng kết quả từ số đo đã lưu. Để tổng hợp lại 32 bản đọc, tải mô hình rồi chạy `python Lab/audit.py --render raw` khi chưa có thư mục `raw`.

[Hướng dẫn sử dụng](DOC-TRUOC.md) · [Thí nghiệm và giới hạn](docs/NGHIEN-CUU.md) · [Vvoice Classic](docs/VVOICE-CLASSIC.md) · [Dữ liệu đánh giá](Lab/audit.csv)

## Nguồn và ghi công

Mô hình nền của Phạm Nguyễn Ngọc Bảo và bộ giải mã của OpenMOSS-Team được giữ nguyên. Xem [thông tin thành phần](NOTICE.txt), [bản giấy phép Apache 2.0 của mô hình](licenses/Apache-2.0.txt) và giấy phép riêng của các thư viện đi kèm. Khi chia sẻ bản đọc, hãy ghi rõ đây là giọng tổng hợp.
