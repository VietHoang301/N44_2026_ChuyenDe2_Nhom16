# GA Optimization Studio — Nhóm 16

Ứng dụng thuật toán di truyền trong tối ưu hóa — Chuyên đề 2, Trường Đại học Bách khoa, Đại học Đà Nẵng.

**[Mở GA Lab trực tuyến](https://viethoang301.github.io/N44_2026_ChuyenDe2_Nhom16/)** · [Kiểm thử và kết quả thực nghiệm](https://github.com/VietHoang301/N44_2026_ChuyenDe2_Nhom16/actions)

## Mục tiêu

Dùng một bộ điều khiển GA chung để giải ba dạng bài toán: hàm toán học (Sphere, Rastrigin, Ackley, Rosenbrock), bài toán người du lịch (TSP), và tối ưu năng lượng mạng cảm biến không dây (WSN). So sánh GA với AGA (đột biến thích nghi), AGA-R (thêm tái khởi tạo khi đình trệ), và AGA-R + 2-opt riêng cho TSP.

```mermaid
flowchart TD
 A[Nhập dữ liệu và cấu hình] --> B[Benchmark / TSP / WSN]
 B --> C[GA Engine]
 C --> D[GA / AGA / AGA-R]
 D --> E[2-opt nếu chọn TSP kết hợp]
 E --> F[Kết quả, biểu đồ và CSV]
```

## Demo và cài đặt

Website trực tuyến chạy Python và NumPy trong Web Worker qua Pyodide 0.26.4; lần đầu cần tải thư viện từ CDN. Không cần cài Python để mở website. Hoặc chạy cục bộ với Python 3.10+:

```powershell
git clone https://github.com/VietHoang301/N44_2026_ChuyenDe2_Nhom16.git
cd N44_2026_ChuyenDe2_Nhom16
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe server.py
```

Mở http://127.0.0.1:8503/. Trên Linux/macOS dùng python3 -m venv .venv và .venv/bin/python tương ứng.

| Bài toán | Cấu hình demo | Hiển thị |
|---|---|---|
| Rastrigin | AGA-R, P=32, G=80, seed=0 | Không gian hàm 2D, hội tụ |
| berlin52 | AGA-R+2opt, P=32, G=80, seed=0 | Chu trình từng thế hệ và bước 2-opt cuối |
| WSN | AGA-R, 30 nút, P=12, G=6, 100 vòng, BS ngoài vùng | Phân cụm vòng đầu, số nút sống và năng lượng |

## Kết quả nghiên cứu trong báo cáo

30 seed mỗi cấu hình ngẫu nhiên; 846 bản ghi Benchmark/TSP, 720 lượt WSN và 270 lượt khảo sát tham số. TSP berlin52 dùng khoảng cách EUC_2D chuẩn TSPLIB.

| Phương pháp | Berlin52: trung bình | Tốt nhất |
|---|---:|---:|
| GA | 13183,20 | 11340 |
| AGA | 13214,03 | 12030 |
| AGA-R | 13238,57 | 12030 |
| AGA-R + 2-opt | 8173,60 | 7542 |
| NN + 2-opt (xác định) | 7967 | 7967 |

Nghiệm tối ưu đã biết: 7542. 2-opt dùng thêm chi phí kiểm tra cạnh. AGA-R + 2-opt đạt nghiệm tối ưu ở một seed nhưng trung bình kém NN + 2-opt. WSN phân cụm hữu ích khi trạm gốc xa; truyền trực tiếp có thể tốt hơn khi trạm gốc gần. Không khẳng định GA luôn vượt phương pháp khác.

Dữ liệu tổng hợp gốc: [Benchmark/TSP](results/summary.csv), [WSN](results/wsn_summary.csv), [kiểm định Holm](results/wilcoxon.csv). Dữ liệu thô và hình gốc có trong ZIP bàn giao của nhóm. Workflow **Research artifacts** tạo lại toàn bộ CSV, biểu đồ và lưu đồ thành artifact tải về trong Actions; thời gian thực thi của lần chạy mới khác báo cáo.

## Tái lập nghiên cứu

```bash
python test_ga.py
python -m unittest -v test_upgrade
python research.py --quick --out smoke_results
python research.py --out reproduced_results
python rastrigin_demo.py --out reproduced_results
python diagrams.py
```

Cài thêm CairoSVG để xuất lưu đồ PNG (SVG không cần thư viện này). Không ghi đè kết quả gốc; dùng thư mục riêng. Demo 2D không gộp vào thống kê 10 chiều. Các kết quả WSN giả định năng lượng và tổng hợp lý tưởng, không phải phép đo thiết bị thực. Các mốc tử vong chưa quan sát được để trống.

## Cấu trúc

- ga.py: GA Engine, mô hình liên tục/TSP/WSN.
- models.py: Berlin52 và 2-opt.
- research.py, experiment.py, plots.py: thực nghiệm và phương pháp so sánh.
- rastrigin_demo.py: biểu đồ hội tụ và bản đồ giá trị Rastrigin 2D.
- diagrams.py: tạo lưu đồ.
- demo_api.py, server.py, web/: giao diện.
- test_ga.py, test_upgrade.py: kiểm thử.
- results/: số liệu tổng hợp của báo cáo.

## Tài liệu tham khảo

- Holland (1975), Adaptation in Natural and Artificial Systems.
- Srinivas & Patnaik (1994), [Adaptive probabilities of crossover and mutation](https://doi.org/10.1109/21.286385).
- Reinelt (1991), [TSPLIB](https://doi.org/10.1287/ijoc.3.4.376); [nghiệm chuẩn](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/TSP-BEST.html).
- Heinzelman et al. (2002), [Protocol architecture for wireless microsensor networks](https://doi.org/10.1109/TWC.2002.804190).
