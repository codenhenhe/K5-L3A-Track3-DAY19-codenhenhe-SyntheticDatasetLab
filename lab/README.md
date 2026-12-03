# Lab 19 · Tìm đường ngắn nhất trong mê cung

Lab dùng mê cung dạng lưới để tạo dữ liệu về các đường đi tối ưu, đường vòng và các bước di chuyển không hợp lệ.

## Bài toán và verifier

Mỗi đề có điểm xuất phát `S`, đích `G`, ô trống `.` và tường `#`. Model trả về một chuỗi bước gồm `U`, `D`, `L`, `R` tương ứng với lên, xuống, trái, phải.

```text
S..#.
.#...
...#G
```

Verifier mô phỏng từng bước và dùng BFS để tính số bước ngắn nhất. Kết quả là `PASS` nếu đường đi hợp lệ, kết thúc ở `G` và có đúng độ dài tối ưu. Mọi đường ngắn nhất hợp lệ đều được chấp nhận. Với `FAIL`, verifier ghi lý do và vị trí bước sai nếu đụng tường hoặc ra ngoài lưới.

## Cách chạy lại

Chạy từ thư mục gốc repo với Python 3.10 trở lên và [Ollama](https://docs.ollama.com/linux) đã cài trên máy. Mở một terminal để chạy server local.

```bash
OLLAMA_NO_CLOUD=1 ollama serve
```

Trong terminal khác, tải [Qwen3 4B Instruct](https://ollama.com/library/qwen3:4b-instruct) một lần bằng `ollama pull qwen3:4b-instruct`. Tên model được đặt trực tiếp tại hằng `MODEL` trong `lab/ollama_model.py`; không cần tệp `.env` hay biến môi trường để chọn model.

Sau khi tải model, các lệnh dưới đây chạy offline. Lệnh `generate` gọi Ollama tại `127.0.0.1:11434`, còn `audit` dùng dữ liệu đã lưu.

```bash
python3 -m unittest discover -s lab -v
python3 lab/run.py generate
python3 lab/run.py audit
```

Lần chạy mặc định dùng seed 20 và chạy 4 lượt trên mỗi lưới trong 6 lưới 3×3, tổng cộng 24 lượt.

Runner lưu nguyên văn phản hồi và trích đường đi từ thẻ `<path>…</path>` hoặc từ chuỗi bước trả trực tiếp. Tên thẻ có thể viết hoa hoặc thường. Nhiều thẻ chỉ hợp lệ khi tất cả được đóng đúng và chứa cùng một chuỗi bước. Dataset lưu prompt, cấu hình sinh, seed từng lượt, digest của model và phiên bản Ollama.

## Ca đã thử với verifier

| Đáp án cho lưới trên | Kết quả thực tế | Lý do |
| --- | --- | --- |
| `RRDRRD` | `PASS` | Tới đích sau 6 bước, bằng độ dài tối ưu. |
| `RLRRDRRD` | `FAIL` | Tới đích sau 8 bước, dài hơn tối ưu. |
| `RRRRDD` | `FAIL` | Đủ 6 bước và có độ dời đúng nhưng bước thứ ba đụng tường. |
| `URRDRRDD` | `FAIL` | Bước đầu tiên ra ngoài lưới. |
| `RR` | `FAIL` | Dừng trước đích. |
| `RRDRRD or RLRRDRRD` | `FAIL` | Liệt kê nhiều đáp án thay vì trả một chuỗi bước. |

Các ca thử đều cho kết quả mong đợi. Bộ kiểm thử cũng xác nhận verifier chấp nhận cả hai đường tối ưu `RD` và `DR` trên lưới trống 2×2 có `S` và `G` ở hai góc đối diện.

Kiểm thử bộ sinh dùng lưới 5×5 để xác nhận mê cung có đường giải và cùng seed thì tạo lại đúng lưới. Dataset chính dùng lưới 3×3.

## Dataset và kết quả

Qwen3 4B Instruct qua Ollama 0.40.19 đạt **19 PASS và 5 FAIL trên 24 lượt (79,2%)**. Bốn trong sáu lưới có cả PASS và FAIL. Lệnh `audit` chấm lại các phản hồi đã lưu. Mục `rejected` ghi bốn lỗi định dạng và một lỗi dừng sai ô. Ở lưới 3, đáp án `R` dừng sau một bước trong khi đường tối ưu dài hai bước. [Dataset](dataset.json)

Hai prompt thử trên cùng model, lưới và seed đạt lần lượt 0/24 và 9/24, nên cấu hình chính dùng prompt đạt 19/24. [Chỉ trả đáp án](experiments/concise_prompt.json) · [Kiểm tra tọa độ](experiments/trace_prompt.json)

Kết quả chỉ phản ánh sáu lưới 3×3. Trong 19 lượt đạt có 7 cặp lưới và đường đi khác nhau. Verifier chỉ chấm chuỗi bước đã trích, còn phần giải thích trong `raw_response` được lưu để đối chiếu.

Nhóm chọn đề tài và chạy kiểm thử. Trợ lý AI hỗ trợ viết code, hướng dẫn cách chạy và soạn README.md.
