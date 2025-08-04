import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import dlti, dimpulse, dstep, dlsim

# Tham số điều khiển
KP_CURRENT = 26.1725
KI_CURRENT = 1610.2
KP_VOLTAGE = 3.6364
KI_VOLTAGE = 18.1
KP_PHASE = 1.01
KI_PHASE = 19.906

# Tham số hệ thống
FS = 5000  # Tần số lấy mẫu (Hz)
TS = 1 / FS  # Thời gian lấy mẫu (s)

# Hàm điều khiển dòng điện (PR)
def current_control(current_ref, current_meas, prev_error, integral):
    error = current_ref - current_meas
    integral += error * TS
    output = KP_CURRENT * error + KI_CURRENT * integral
    return output, integral

# Hàm điều khiển điện áp (PI)
def voltage_control(voltage_ref, voltage_meas, prev_error, integral):
    error = voltage_ref - voltage_meas
    integral += error * TS
    output = KP_VOLTAGE * error + KI_VOLTAGE * integral
    return output, integral

# Hàm điều khiển pha (PLL)
def phase_control(phase_ref, phase_meas, prev_error, integral):
    error = phase_ref - phase_meas
    integral += error * TS
    output = KP_PHASE * error + KI_PHASE * integral
    return output, integral

# Mô phỏng hệ thống
def simulate_system(duration, voltage_ref, current_ref, phase_ref):
    t = np.arange(0, duration, TS)
    num_points = len(t)
    
    # Khởi tạo biến
    voltage_meas = np.zeros(num_points)
    current_meas = np.zeros(num_points)
    phase_meas = np.zeros(num_points)
    
    # Khởi tạo bộ điều khiển
    current_integral = 0
    voltage_integral = 0
    phase_integral = 0
    
    # Lưu kết quả
    voltage_ctrl = np.zeros(num_points)
    current_ctrl = np.zeros(num_points)
    phase_ctrl = np.zeros(num_points)
    
    for k in range(1, num_points):
        # Đo lường
        voltage_meas[k] = voltage_meas[k-1] + (current_meas[k-1] - voltage_meas[k-1] / 1000) * TS
        current_meas[k] = current_meas[k-1] + (voltage_ctrl[k-1] - current_meas[k-1]) * TS / 8e-3
        phase_meas[k] = phase_meas[k-1] + (voltage_ctrl[k-1] - voltage_meas[k-1]) * TS
        
        # Điều khiển dòng điện
        current_ctrl[k], current_integral = current_control(current_ref, current_meas[k], current_ctrl[k-1], current_integral)
        
        # Điều khiển điện áp
        voltage_ctrl[k], voltage_integral = voltage_control(voltage_ref, voltage_meas[k], voltage_ctrl[k-1], voltage_integral)
        
        # Điều khiển pha
        phase_ctrl[k], phase_integral = phase_control(phase_ref, phase_meas[k], phase_ctrl[k-1], phase_integral)
    
    return t, voltage_meas, current_meas, phase_meas, voltage_ctrl, current_ctrl, phase_ctrl

# Tham số mô phỏng
duration = 8.5  # Thời gian mô phỏng (giây)
voltage_ref = 220  # Điện áp mong muốn (V)
current_ref = 10  # Dòng điện mong muốn (A)
phase_ref = 0  # Pha mong muốn (rad)

# Mô phỏng hệ thống
t, voltage_meas, current_meas, phase_meas, voltage_ctrl, current_ctrl, phase_ctrl = simulate_system(duration, voltage_ref, current_ref, phase_ref)

# Vẽ đồ thị
plt.figure(figsize=(12, 8))

plt.subplot(3, 1, 1)
plt.plot(t, voltage_meas, label='Điện áp đo')
plt.plot(t, np.ones_like(t) * voltage_ref, label='Điện áp mong muốn', linestyle='--')
plt.title('Điện Áp Đầu Ra')
plt.xlabel('Thời Gian (s)')
plt.ylabel('Điện Áp (V)')
plt.legend()

plt.subplot(3, 1, 2)
plt.plot(t, current_meas, label='Dòng điện đo')
plt.plot(t, np.ones_like(t) * current_ref, label='Dòng điện mong muốn', linestyle='--')
plt.title('Dòng Điện Đầu Ra')
plt.xlabel('Thời Gian (s)')
plt.ylabel('Dòng Điện (A)')
plt.legend()

plt.subplot(3, 1, 3)
plt.plot(t, phase_meas, label='Pha đo')
plt.plot(t, np.ones_like(t) * phase_ref, label='Pha mong muốn', linestyle='--')
plt.title('Pha Đầu Ra')
plt.xlabel('Thời Gian (s)')
plt.ylabel('Pha (rad)')
plt.legend()

plt.tight_layout()
plt.show()