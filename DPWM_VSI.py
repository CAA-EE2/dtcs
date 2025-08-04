import numpy as np
import matplotlib.pyplot as plt

# Thông số hệ thống
f_grid = 50.0  # Tần số lưới (Hz)
E_s = 230 * np.sqrt(2)  # Biên độ điện áp lưới (V)
L_s = 5e-3  # Cuộn cảm lưới (H)
R_s = 0.1  # Điện trở nội tại (Ohm)
C_dc = 1000e-6  # Tụ DC (F)
R_load = 100.0  # Điện trở tải (Ohm)
V_dc_ref = 400.0  # Điện áp DC mong muốn (V)

# Thông số điều khiển
f_s = 10e3  # Tần số lấy mẫu (Hz)
T_s = 1 / f_s  # Chu kỳ lấy mẫu (s)
f_c = 1e3  # Băng thông vòng dòng (Hz)
f_v = 10.0  # Băng thông vòng điện áp (Hz)

# Thông số thời gian chết
t_dead = 2e-6  # Thời gian chết (s)

# Thông số PI cho vòng dòng (theo Digital Control of High-Frequency Switched-Mode Power Converters, Chương 4)
K_p_i = L_s * 2 * np.pi * f_c / T_s
K_i_i = R_s * 2 * np.pi * f_c / T_s

# Thông số PI cho vòng điện áp (theo Digital Control in Power Electronics, Chương 5)
K_p_v = C_dc * 2 * np.pi * f_v / (E_s / np.sqrt(2))
K_i_v = K_p_v * 2 * np.pi * f_v / 10

# Thời gian mô phỏng
t_sim = 0.2  # Thời gian mô phỏng (s)
t = np.arange(0, t_sim, T_s)  # Mảng thời gian
N = len(t)

# Khởi tạo các mảng
e_s = E_s * np.sin(2 * np.pi * f_grid * t)  # Điện áp lưới
i_s = np.zeros(N)  # Dòng điện lưới
V_dc = np.zeros(N)  # Điện áp DC
V_dc[0] = V_dc_ref * 0.8  # Giá trị ban đầu của V_dc
i_s_ref = np.zeros(N)  # Dòng điện tham chiếu
v_oc = np.zeros(N)  # Điện áp điều chế của nghịch lưu

# PLL giả định (đồng bộ gần đúng, thêm nhiễu pha nhỏ)
phase_error = 0.1  # Sai số pha (radian)
sin_wt = np.sin(2 * np.pi * f_grid * t + phase_error)

# Biến trạng thái cho PI
error_i_int = 0  # Thành phần tích phân của PI dòng
error_v_int = 0  # Thành phần tích phân của PI điện áp

# Mô phỏng vòng lặp thời gian
for k in range(N - 1):
    # Vòng điều khiển điện áp (Digital Voltage Loop Controller)
    error_v = V_dc_ref - V_dc[k]
    error_v_int += error_v * T_s / 2  # Tích phân (Tustin)
    I_s_rms_ref = K_p_v * error_v + K_i_v * error_v_int  # Đầu ra PI

    # Tạo tham chiếu dòng điện
    i_s_ref[k] = I_s_rms_ref * sin_wt[k]

    # Vòng điều khiển dòng (Digital PI Controller)
    error_i = i_s_ref[k] - i_s[k]
    error_i_int += error_i * T_s / 2  # Tích phân (Tustin)
    u_PI = K_p_i * error_i + K_i_i * error_i_int  # Đầu ra PI

    # Bù feedforward điện áp lưới (theo Digital Control in Power Electronics, Chương 3)
    v_oc_ref = e_s[k] + u_PI

    # Bù thời gian chết (theo Digital Control in Power Electronics, Chương 2)
    delta_v_oc = -2 * V_dc[k] * (t_dead / T_s) * np.sign(i_s[k])
    v_oc_ref += delta_v_oc

    # DPWM (giả lập PWM đơn giản bằng giá trị trung bình)
    v_oc[k] = np.clip(v_oc_ref, -V_dc[k] / 2, V_dc[k] / 2)

    # Mô hình hệ thống: Dòng điện lưới
    di_s_dt = (v_oc[k] - R_s * i_s[k] - e_s[k]) / L_s
    i_s[k + 1] = i_s[k] + di_s_dt * T_s

    # Mô hình hệ thống: Điện áp DC
    P_ac = e_s[k] * i_s[k]  # Công suất AC
    P_load = V_dc[k]**2 / R_load  # Công suất tải
    dV_dc_dt = (P_ac - P_load) / (C_dc * V_dc[k] + 1e-6)  # Tránh chia cho 0
    V_dc[k + 1] = V_dc[k] + dV_dc_dt * T_s
    if V_dc[k + 1] < 0:
        V_dc[k + 1] = 0

# Vẽ đồ thị kết quả
plt.figure(figsize=(12, 8))

# Điện áp lưới và dòng điện lưới
plt.subplot(3, 1, 1)
plt.plot(t, e_s, label='e_s(t) (V)')
plt.plot(t, i_s * 50, label='i_s(t) (A) x 50')  # Nhân 50 để dễ nhìn
plt.xlabel('Time (s)')
plt.ylabel('Voltage (V) / Current (A)')
plt.title('Grid Voltage and Current')
plt.legend()
plt.grid()

# Dòng điện tham chiếu và dòng thực tế
plt.subplot(3, 1, 2)
plt.plot(t, i_s_ref, label='i_s_ref(t) (A)')
plt.plot(t, i_s, label='i_s(t) (A)')
plt.xlabel('Time (s)')
plt.ylabel('Current (A)')
plt.title('Reference and Actual Current')
plt.legend()
plt.grid()

# Điện áp DC
plt.subplot(3, 1, 3)
plt.plot(t, V_dc, label='V_dc(t) (V)')
plt.axhline(y=V_dc_ref, color='r', linestyle='--', label='V_dc_ref')
plt.xlabel('Time (s)')
plt.ylabel('Voltage (V)')
plt.title('DC Voltage')
plt.legend()
plt.grid()

plt.tight_layout()
plt.show()