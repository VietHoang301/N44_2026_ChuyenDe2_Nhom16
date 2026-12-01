# Kiểm thử khi đóng gói

Môi trường: Python 3.13.5, NumPy 2.3.5, Pandas 2.2.3, Matplotlib 3.10.8, SciPy 1.17.0.

- PASS test_ga.py: nghiệm benchmark, hoán vị TSP, cận tối ưu, elitism, ràng buộc WSN và năng lượng.
- PASS test_demo.py: 9 tổ hợp bài toán/phương pháp; kiểm thử phản hồi 200/400/404.
- PASS yêu cầu HTTP thật qua localhost (Benchmark, n=2, P=8, G=3).
- PASS 22 cấu hình benchmark/TSP seed 0 khớp giá trị hàm mục tiêu đã lưu.
- PASS 12 cấu hình WSN seed 0 khớp FND/HND/LND/delivered.

Chưa chạy lại toàn bộ mọi seed; chưa kiểm thử thao tác bằng trình duyệt Windows hay Streamlit. Mã Python cốt lõi được đối chiếu Git blob SHA với bản đã kiểm thử. Trạng thái CI xem tại Actions.
