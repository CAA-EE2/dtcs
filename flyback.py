import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import odeint

# Tham số mô phỏng
Vin = 24.0          # Điện áp đầu vào (V)
Np = 10             # Số vòng dây cuộn sơ cấp
Ns = 5              # Số vòng dây cuộn thứ cấp
Lm = 100e-6         # Điện cảm từ hóa (H)
Cout = 100e-6       # Điện dung đầu ra (F)
Rload = 10.0        # Tải đầu ra (Ohm)
fs = 50e3           # Tần số đóng cắt (Hz)
Ts = 1/fs           # Chu kỳ đóng cắt (s)
D = 0.5             # Hệ số điều chế độ rộng xung (0-1)
t_sim = 0.02        # Thời gian mô phỏng (s)

# Điều kiện ban đầu
I0 = 0.0            # Dòng điện ban đầu qua cuộn dây (A)
Vc0 = 0.0           # Điện áp ban đầu trên tụ (V)

# Hàm mô phỏng Flyback Converter
def flyback_sim(t_sim, Ts, D, Vin, Np, Ns, Lm, Cout, Rload):
    # Tính toán tỷ số vòng dây
    n = Ns/Np
    
    # Tạo mảng thời gian
    t = np.arange(0, t_sim, Ts/1000)
    
    # Tạo tín hiệu điều khiển van
    ctrl_signal = np.zeros_like(t)
    for i in range(len(t)):
        if (t[i] % Ts) < D*Ts:
            ctrl_signal[i] = 1  # Van mở
        
    # Khởi tạo các biến trạng thái
    Vout = np.zeros_like(t)
    I_Lm = np.zeros_like(t)
    Vout[0] = Vc0
    I_Lm[0] = I0
    
    # Mô phỏng từng bước
    for i in range(1, len(t)):
        dt = t[i] - t[i-1]
        
        # Xác định trạng thái van (1 = mở, 0 = đóng)
        if (t[i] % Ts) < D*Ts:
            # Mode 1: Van mở, diode đóng
            # Cuộn sơ cấp tích năng lượng
            di_Lm = Vin / Lm * dt
            I_Lm[i] = I_Lm[i-1] + di_Lm
            
            # Tụ phóng điện qua tải
            dVout = -Vout[i-1] / (Rload * Cout) * dt
            Vout[i] = Vout[i-1] + dVout
        else:
            # Mode 2: Van đóng, diode dẫn
            # Cuộn thứ cấp phóng năng lượng
            di_Lm = -Vout[i-1] / (n * Lm) * dt
            I_Lm[i] = I_Lm[i-1] + di_Lm
            
            # Tụ nạp điện từ cuộn thứ cấp
            dVout = (n * I_Lm[i-1] / Cout - Vout[i-1] / (Rload * Cout)) * dt
            Vout[i] = Vout[i-1] + dVout
            
            # Đảm bảo dòng điện không âm (chế độ DCM)
            if I_Lm[i] < 0:
                I_Lm[i] = 0
    
    return t, Vout, ctrl_signal, I_Lm

# Chạy mô phỏng
t, Vout, ctrl_signal, I_Lm = flyback_sim(t_sim, Ts, D, Vin, Np, Ns, Lm, Cout, Rload)

# Vẽ kết quả
plt.figure(figsize=(12, 8))

# Điện áp đầu ra
plt.subplot(3, 1, 1)
plt.plot(t, Vout)
plt.title('Điện áp đầu ra trên tụ')
plt.xlabel('Thời gian (s)')
plt.ylabel('Điện áp (V)')
plt.grid(True)

# Tín hiệu điều khiển van
plt.subplot(3, 1, 2)
plt.plot(t, ctrl_signal)
plt.title('Tín hiệu điều khiển van (1 = mở, 0 = đóng)')
plt.xlabel('Thời gian (s)')
plt.ylabel('Trạng thái')
plt.ylim(-0.1, 1.1)
plt.grid(True)

# Dòng điện qua cuộn dây
plt.subplot(3, 1, 3)
plt.plot(t, I_Lm)
plt.title('Dòng điện qua cuộn dây từ hóa')
plt.xlabel('Thời gian (s)')
plt.ylabel('Dòng điện (A)')
plt.grid(True)

plt.tight_layout()
plt.show()