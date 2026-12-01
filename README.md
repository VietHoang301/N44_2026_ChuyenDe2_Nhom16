# GA Optimization Studio — N44, Nhóm 16

Nghiên cứu GA, AGA và AGA-R trên bốn hàm chuẩn, TSP và mạng cảm biến không dây (WSN). TSP có thêm bước cải thiện 2-opt và dữ liệu Berlin52 chuẩn TSPLIB. Kết quả so sánh sử dụng 30 seed độc lập cho từng thuật toán ngẫu nhiên.

## Cài đặt và chạy demo

Python 3.10 trở lên:

    python -m venv .venv
    # Windows: .venv\Scripts\activate
    # Linux/macOS: source .venv/bin/activate
    pip install -r requirements.txt
    python server.py

Mở http://127.0.0.1:8503/. Chọn bài toán, thuật toán, kích thước quần thể, số thế hệ; chạy và kéo thanh tiến trình để xem từng bước. Có thể tải lịch sử hội tụ CSV. WSN hiển thị sơ đồ phân cụm vòng đầu và số nút/năng lượng theo từng vòng. Demo hàm chuẩn dùng hai chiều để trực quan hóa; thực nghiệm chính dùng mười chiều.

## Tái lập nghiên cứu

    python test_ga.py
    python -m unittest -v test_upgrade
    python research.py
    python plots.py

research.py --quick dùng để kiểm tra nhanh, không dùng các số liệu chạy nhanh thay cho nghiên cứu chính. Sao lưu kết quả trước khi chạy lại; thời gian thực thi thay đổi theo máy. Các CSV và hình của lần chạy báo cáo nằm trong gói dữ liệu bàn giao. Chạy python diagrams.py để tạo lại lưu đồ (cài thêm cairosvg nếu cần).

## Website tĩnh

Workflow pages.yml đóng gói web/ cùng ga.py, models.py, demo_api.py. Chọn Settings → Pages → Source: GitHub Actions để bật triển khai, sau đó chạy workflow Deploy demo. Python và NumPy chạy trong Web Worker qua Pyodide 0.26.4; không cần backend. Lần đầu cần kết nối CDN.

## Mã nguồn

- ga.py: GA, AGA, AGA-R, mô hình liên tục/TSP/WSN.
- models.py: Berlin52, 2-opt với đếm số kiểm tra cạnh.
- research.py, experiment.py, plots.py: nghiên cứu, phương pháp so sánh, thống kê và biểu đồ.
- demo_api.py, server.py, web/: giao diện và tính toán trực tiếp.
- test_ga.py, test_upgrade.py: kiểm thử.
- diagrams.py: tạo lưu đồ.

## Giới hạn

2-opt làm tăng ngân sách tính toán; phải xem đồng thời chất lượng và thời gian/số kiểm tra cạnh. WSN là mô phỏng năng lượng đơn giản, LEACH-like không phải triển khai đầy đủ LEACH. AGA-R không luôn tốt hơn các phương pháp so sánh. Berlin52 dùng khoảng cách EUC_2D làm tròn và giá trị tối ưu tham chiếu 7542. Nguồn: https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/.
