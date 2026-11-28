# Model Card – Bộ điều khiển Pin lưu trữ kết hợp Điện mặt trời mái nhà (Đề tài 15 – Phần D)

> Tham chiếu cấu trúc: Mitchell et al. (2019), *Model Cards for Model Reporting*, FAT* 2019.

## 1. Thông tin chung (Model Details)
- **Tên mô hình**: Bộ điều khiển sạc/xả pin lưu trữ liên tục dựa trên học tăng cường sâu (`PPO-SB3`, `SAC-SB3`, và `PPO-Custom` từ Phần A).
- **Nhóm phát triển**: `[ĐIỀN TÊN NHÓM / 3 THÀNH VIÊN]` – Sinh viên năm cuối.
- **Phiên bản & Ngày phát hành**: v1.0 (`2026-11-28`).
- **Kiến trúc**:
  - Mạng chính sách & giá trị: MLP (`MlpPolicy` của Stable-Baselines3 hoặc mạng tự cài đặt Phần A).
  - Không gian quan sát (`obs`, $19$ chiều liên tục trong $[-5, 5]$):
    1. Trạng thái sạc chuẩn hóa: $(s_t - s_{\min}) / (s_{\max} - s_{\min})$
    2. Mã hóa tuần hoàn giờ trong ngày: $\sin(2\pi h_t / 24), \cos(2\pi h_t / 24)$
    3. Chỉ báo cuối tuần: $\mathbb{I}(\text{dayofweek} \ge 5)$
    4. Giá điện hiện hành chuẩn hóa: $\text{price}_t / \max(\text{price})$
    5. Phụ tải đo chuẩn hóa: $\text{load}_t / \max(\text{load})$
    6. Sản lượng PV chuẩn hóa: $\text{pv}_t / \max(\text{pv})$
    7. $H = 6$ giờ dự báo phụ tải chuẩn hóa ($\widehat{\text{load}}_{t+1:t+6}$)
    8. $H = 6$ giờ dự báo sản lượng PV chuẩn hóa ($\widehat{\text{pv}}_{t+1:t+6}$)
  - Không gian hành động (`act`, $1$ chiều liên tục trong $[-1, 1]$): lệnh công suất phía AC $p_{\text{cmd}} = a \cdot P_{\max}$ (kW, $p > 0$ là sạc, $p < 0$ là xả), được cắt về miền khả thi bởi `battery.step(...)`.
- **Hàm thưởng**:
  $$r_t = -\frac{\text{cost}_t - v_{\text{term}}(s_{t+1} - s_t)}{r_{\text{scale}}}$$
  với $\text{cost}_t = (\text{price}_t \cdot \text{import}_t - \text{sell}_t \cdot \text{export}_t + \kappa |p_t|) \Delta t$. Thành phần định hình thế năng $v_{\text{term}}(s_{t+1} - s_t)$ đảm bảo tổng phần thưởng trên toàn tập tỷ lệ thuận với âm của chi phí hiệu chỉnh, tránh hiện tượng tác tử xả cạn pin ở cuối tập.
- **Giấy phép**: Mã nguồn phục vụ mục đích học tập & nghiên cứu.

## 2. Mục đích sử dụng (Intended Use)
- **Mục đích chính**: Điều độ công suất sạc/xả theo giờ cho hệ thống pin lưu trữ kết hợp điện mặt trời mái nhà (PV) tại tòa nhà văn phòng/thương mại nhằm tối thiểu hóa chi phí tiền điện theo biểu giá TOU (giờ cao điểm, bình thường, thấp điểm) có xét đến chi phí suy giảm pin.
- **Ngoài phạm vi sử dụng (Out-of-Scope)**:
  - Không dùng trực tiếp cho điều khiển phần cứng thời gian thực (mili-giây/giây) hoặc điều khiển ổn định tần số/điện áp lưới (chỉ mô phỏng bước thời gian $\Delta t = 1$ giờ).
  - Không áp dụng trực tiếp khi biểu giá, công suất PV lắp đặt hoặc dung lượng pin thay đổi mạnh mà chưa kiểm định lại hoặc tái huấn luyện.

## 3. Dữ liệu huấn luyện & Đánh giá (Training & Evaluation Data)
- **Phụ tải**: Bộ dữ liệu CU-BEMS (tòa nhà văn phòng tại Bangkok, Thái Lan; 1 phút được làm sạch và tổng hợp theo giờ trong `clean_cubems.py`).
- **Thời tiết**: Dữ liệu tái phân tích theo giờ từ Open-Meteo Historical Weather API (2017–2019, 3 năm).
- **Sản lượng PV**: Dự báo hồi quy (`pv_model.py`) từ biến thời tiết; dự báo phụ tải dùng persistence theo tuần (`t - 168h`).
- **Chia tập theo thời gian** (`build_dataset.py:split_time`):
  - Tập huấn luyện (`train`): 60% đầu theo thời gian (độ dài mỗi tập con `ep_len = 168` giờ = 1 tuần).
  - Tập kiểm định (`val`): 20% kế tiếp (dùng để chọn siêu tham số).
  - Tập kiểm tra (`test`): 20% cuối cùng (chỉ dùng để báo cáo kết quả cuối).

## 4. Siêu tham số & Quy trình huấn luyện
- **Số hạt giống**: $\ge 5$ hạt giống độc lập (`seed = 0, 1, 2, 3, 4`).
- **Siêu tham số chọn trên tập `val`**:
  - `PPO-SB3`: `n_steps=2048`, `batch_size=256`, `n_epochs=10`, `gamma=0.99`, `gae_lambda=0.95`, `clip_range=0.2`, `ent_coef=0.0`, `total_timesteps=300,000` `[CẬP NHẬT NẾU THAY ĐỔI SAU KHI TUNING TRÊN VAL]`.
  - `SAC-SB3`: `learning_rate=3e-4`, `buffer_size=200,000`, `batch_size=256`, `gamma=0.99`, `total_timesteps=150,000` `[CẬP NHẬT NẾU THAY ĐỔI SAU KHI TUNING TRÊN VAL]`.
  - `PPO-Custom (Phần A)`: `[ĐIỀN SIÊU THAM SỐ TỰ CÀI]`.

## 5. Kết quả định lượng (Quantitative Analyses)
> Ghi báo cáo dạng **trung bình ± độ lệch chuẩn** trên $\ge 5$ hạt giống tại tập `test`.

| Phương pháp | Chi phí hiệu chỉnh (`adj_cost`, đ) | Tỷ lệ tiết kiệm / LP (`saving_ratio_vs_LP`) | Tỷ lệ tự tiêu thụ PV (`self_consumption`) | Số chu kỳ pin (`cycles`) |
|---|---:|---:|---:|---:|
| Không pin (`no_battery`) | `[ĐIỀN]` | `0.000` | `[ĐIỀN]` | `0.000` |
| Quy tắc kinh nghiệm (`rule`) | `[ĐIỀN]` | `[ĐIỀN]` | `[ĐIỀN]` | `[ĐIỀN]` |
| MPC dự báo (`mpc_forecast`) | `[ĐIỀN]` | `[ĐIỀN]` | `[ĐIỀN]` | `[ĐIỀN]` |
| PPO tự cài (Phần A) | `[ĐIỀN ± ĐỘ LỆCH]` | `[ĐIỀN ± ĐỘ LỆCH]` | `[ĐIỀN ± ĐỘ LỆCH]` | `[ĐIỀN ± ĐỘ LỆCH]` |
| PPO (Stable-Baselines3) | `[ĐIỀN ± ĐỘ LỆCH]` | `[ĐIỀN ± ĐỘ LỆCH]` | `[ĐIỀN ± ĐỘ LỆCH]` | `[ĐIỀN ± ĐỘ LỆCH]` |
| SAC (Stable-Baselines3) | `[ĐIỀN ± ĐỘ LỆCH]` | `[ĐIỀN ± ĐỘ LỆCH]` | `[ĐIỀN ± ĐỘ LỆCH]` | `[ĐIỀN ± ĐỘ LỆCH]` |
| Quy hoạch tuyến tính (`lp_oracle`) | `[ĐIỀN]` | `1.000` | `[ĐIỀN]` | `[ĐIỀN]` |

### Độ bền (Robustness)
- **Khi sai số dự báo bức xạ thay đổi** ($\sigma \in \{0.0, 0.1, 0.2, 0.3\}$): `[ĐIỀN BẢNG/NHẬN XÉT]`.
- **Khi biểu giá điện thay đổi**: `[ĐIỀN BẢNG/NHẬN XÉT]`.

## 6. Giới hạn & Rủi ro đạo đức (Limitations & Ethical Considerations)
- Dữ liệu thời tiết từ Open-Meteo là dữ liệu tái phân tích, có thể sai lệch so với cảm biến đo bức xạ tại chỗ; sản lượng PV chuẩn dùng mô hình vật lý vì chưa có số liệu biến tần thực tế.
- Phụ tải CU-BEMS là của tòa nhà ở Bangkok (Thái Lan), được dùng làm đại diện khí hậu nhiệt đới và ghép với biểu giá điện Việt Nam; cần hiệu chỉnh lại khi triển khai trên phụ tải thực tế tại Việt Nam.
- Không có dữ liệu cá nhân trong bộ phụ tải tòa nhà công cộng.
