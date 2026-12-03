# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): `codenhenhe`
- Lớp: `L3A`
- Nơi nộp: [thư mục `lab/`](lab/) trong repo này
- Task nhóm chọn: tìm đường ngắn nhất từ `S` đến `G` trên mê cung lưới và giữ các lời giải hợp lệ, tối ưu.

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Cột **Vai** ghi phần việc nhóm tự phân công trong lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên                         | MSSV    | Vai                     |
| --: | --------------------------------- | ------- | ----------------------- |
|   1 | Nguyễn Nhựt Linh | 2A202603492 | Dataset và README       |
|   2 | Trần Anh Duy   | 2A202603494 | Environment và verifier |
|   3 | | | |

## Cá nhân

Các mục dưới đây ghi phần việc được phân công và kết quả đã có của nhóm.

## NguyenNhutLinh-2A202603492

### Phần việc phụ trách

Phần 2. Sinh lời giải bằng Qwen3 4B Instruct qua Ollama local, lọc kết quả và đối soát README. [`lab/run.py`](lab/run.py) · [`lab/ollama_model.py`](lab/ollama_model.py) · [`lab/dataset.json`](lab/dataset.json)

### Đóng góp cụ thể

- Đối chiếu số lượt sinh, số giữ, số loại, các ví dụ lỗi và giới hạn mẫu trong [README bài lab](lab/README.md).
- Thực hiện lần chạy local với sự hỗ trợ của trợ lý AI. Dataset giữ 19 trên 24 lượt, loại 4 lượt sai định dạng và 1 lượt dừng sai ô. Có 4 trong 6 lưới có cả PASS và FAIL.
- Triển khai bản đầu của bộ sinh mê cung và verifier với sự hỗ trợ của trợ lý AI.

### Bằng chứng

Các lượt sinh và kết quả được lưu trong [lab/dataset.json](lab/dataset.json). Chạy lệnh sau từ thư mục gốc repo để kiểm tra số liệu offline.

```bash
python3 lab/run.py audit
```

## TranAnhDuy-2A202603494

### Phần việc phụ trách

Phần 1. Phụ trách bộ sinh mê cung, mô phỏng bước di chuyển và verifier. [`lab/maze.py`](lab/maze.py) · [`lab/test_maze.py`](lab/test_maze.py)

### Đóng góp cụ thể

- Bộ sinh tạo mê cung có lời giải từ seed. Môi trường mô phỏng từng bước và phát hiện bước ra ngoài lưới hoặc đụng tường. Verifier dùng BFS để kiểm tra đường đi đến đích có ngắn nhất hay không. [lab/maze.py](lab/maze.py)
- Bộ kiểm thử xác nhận cùng seed tạo lại đúng mê cung và verifier chấp nhận nhiều đường đi tối ưu. Trong ca thử lừa verifier, chuỗi `RRRRDD` có đúng độ dài tối ưu nhưng đụng tường ở bước thứ ba, nên nhận `FAIL` với lý do `wall`. [lab/test_maze.py](lab/test_maze.py)

### Bằng chứng

- [Mã bộ sinh mê cung, mô phỏng bước đi và verifier](lab/maze.py)
- [Kiểm thử bộ sinh và ca thử lừa verifier](lab/test_maze.py)

Chạy kiểm thử bộ sinh và verifier từ thư mục gốc repo.

```bash
python3 -m unittest discover -s lab -p 'test_maze.py' -v
```
