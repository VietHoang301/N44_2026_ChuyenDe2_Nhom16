# Ứng dụng thuật toán di truyền trong tối ưu hóa

**Chuyên đề 2 – Nhóm 16 – Khoa Điện tử - Trí tuệ nhân tạo, Trường Đại học Bách khoa, Đại học Đà Nẵng.**

Hệ thống nghiên cứu ba dạng bài toán: tối ưu hàm benchmark liên tục (Sphere, Rosenbrock, Rastrigin, Ackley), tối ưu chu trình TSP và tối ưu năng lượng mạng cảm biến không dây WSN. GA Engine dùng chung Tournament Selection, elitism và các toán tử phù hợp với từng dạng nghiệm. So sánh GA, AGA (đột biến thích nghi) và AGA-R (thêm tái khởi tạo khi đình trệ).

## Chạy nhanh trên Windows

Cài Python 3.11–3.13, Git và VS Code. Clone repository:

```powershell
git clone https://github.com/VietHoang301/N44_2026_ChuyenDe2_Nhom16.git
cd N44_2026_ChuyenDe2_Nhom16
git switch ga-optimization
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe web_demo.py
```

Mở http://127.0.0.1:8502. Cũng có thể chạy trực tiếp `run_demo.bat`. Dừng bằng Ctrl+C.

| Demo | Cấu hình gợi ý | Kết quả |
|---|---|---|
| Benchmark | Rastrigin, n=2, P=32, G=80 | Bản đồ đồng mức, nghiệm, hội tụ |
| TSP | n=30, P=32, G=80 | Chu trình, chi phí, hội tụ |
| WSN | n=30, P=12, G=6, rounds=100, BS=far | Phân cụm, nút sống, bản ghi giao thành công |

## Kiểm thử và tái lập thực nghiệm

```powershell
.venv\Scripts\python.exe test_ga.py
.venv\Scripts\python.exe -m unittest -v test_demo
.venv\Scripts\python.exe experiment.py
.venv\Scripts\python.exe far.py
```

Hai lệnh thực nghiệm ghi đè các CSV/PNG tương ứng trong results/. Sao lưu kết quả gốc nếu cần giữ số liệu báo cáo. Thời gian chạy phụ thuộc phần cứng. Xem VALIDATION.md về phạm vi kiểm thử và GitHub Actions về trạng thái CI.

## Cấu trúc

| Tệp | Chức năng |
|---|---|
| ga.py | GA Engine và ba adapter bài toán |
| experiment.py | Đối chứng PSO, NN, 2-opt, exact TSP và thực nghiệm |
| far.py | WSN có trạm gốc xa |
| web_demo.py | Web demo cục bộ (không cần GPU) |
| app.py | Streamlit tùy chọn |
| GA_Demo.ipynb | Notebook độc lập cho Colab |
| diagrams.py | Tái tạo 5 lưu đồ trực giao PNG/SVG |
| test_ga.py, test_demo.py | Kiểm thử |
| results/ | Kết quả tổng hợp gốc; script sinh thêm dữ liệu và hình |

## Colab, Streamlit và lưu đồ

Mở GA_Demo.ipynb bằng Google Colab, chọn Runtime > Run all. Notebook chứa GA Engine nên không cần các tệp Python phụ. Muốn dùng Streamlit hoặc tạo lưu đồ:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-optional.txt
.venv\Scripts\python.exe -m streamlit run app.py
.venv\Scripts\python.exe diagrams.py
```

CairoSVG có thể cần thư viện Cairo của hệ điều hành. Lưu đồ dùng hình khối theo chức năng và mũi tên trực giao; nguồn quy ước: https://www.drawio.com/docs/getting-started/basic-flowchart/.

## Giới hạn nghiên cứu

- Benchmark/TSP: 10 seed mỗi cấu hình; khảo sát tham số 5 seed; WSN: 5 topology mỗi vị trí BS.
- TSP dùng tọa độ tổng hợp, khoảng cách Euclid không làm tròn, không phải TSPLIB.
- WSN dùng mô hình năng lượng lý tưởng; LEACH-like lấy cảm hứng từ LEACH chứ không phải giao thức đầy đủ. Mốc tử vong trống nghĩa là chưa đạt trong 150 vòng. Delivered đếm bản ghi nguồn được giao thành công theo giả thiết tổng hợp lý tưởng, không phải số gói vật lý tại BS.
- Các GA dùng cùng ngân sách đánh giá P + G(P-1). GA cải tiến không bảo đảm vượt mọi đối chứng.
- Báo cáo Word chứa thông tin thành viên không được đưa lên kho công khai. Ảnh và dữ liệu thô còn lại có trong gói ZIP đã bàn giao riêng; có thể tái tạo bằng các script.
