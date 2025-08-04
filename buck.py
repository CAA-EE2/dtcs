# thư viện cần thiết
import numpy as np
import matplotlib.pyplot as plt

# ===== THÔNG SỐ BỘ DC - DC BUCK CONVERTER =====
Vin = 12.0      # Điện áp đầu vào (V)
L = 100e-6      # Độ tự cảm (H)
C = 100e-6      # Điện dung (F)
R = 10.0        # Tải (Ohm)
D = 0.5         # Duty cycle (0-1)
fs = 50e3       # Tần số đóng cắt (Hz)
Ts = 1/fs       # Chu kỳ đóng cắt (s)
Vd = 0.7        # Điện áp rơi trên diode (V)

# ========= THỜI GIAN MÔ PHỎNG ========
t_sim = 0.01    # Thời gian mô phỏng (s)
dt = 1e-7       # Bước thời gian (s)
n = int(t_sim/dt) # Số điểm tính giá trị để vẽ đồ thị

# ======== KHỞI TẠO CÁC BIẾN ========
t = np.zeros(n)
iL = np.zeros(n)  # Dòng qua cuộn cảm
uC = np.zeros(n)   # Điện áp trên tụ
vout = np.zeros(n) # Điện áp đầu ra
switch = np.zeros(n, dtype=bool) # Trạng thái công tắc

# ======= ĐIỀU KIỆN BAN ĐẦU =========
iL[0] = 0.0
uC[0] = 0.0
t[0] = 0.0

# ====== MÔ PHỎNG ========
for k in range(n-1):
    t[k+1] = t[k] + dt

    # Xác định trạng thái công tắc
    if (t[k] % Ts) < D*Ts:  # van dẫn
        switch[k] = True
    else:                   # van khóa
        switch[k] = False

    # Phương trình trạng thái
    if switch[k]:  # van dẫn
        diL = (Vin - uC[k])/L
    else:          # van khóa, dòng chạy qua diode
        diL = (-uC[k] - Vd)/L  # Thêm sụt áp diode

    duC = (iL[k] - uC[k]/R)/C  # Phương trình tụ điện

    # Cập nhật trạng thái với giới hạn
    uC[k+1] = np.clip(uC[k] + duC*dt, 0, Vin*1.5)
    iL[k+1] = np.clip(iL[k] + diL*dt, -10, 10)  # Giới hạn dòng ±10A
    vout[k+1] = uC[k+1]

# Vẽ đồ thị
plt.figure(figsize=(10,8))

# Điện áp đầu ra
plt.subplot(3,1,1)
plt.plot(t, vout, 'black', label='Điện áp ra')
plt.axhline(y=Vin*D, color='red', linestyle='--', label=f'Vref={Vin*D:.1f}V')
plt.ylabel('Điện áp (V)')
plt.title('DC-DC Buck Converter')
plt.legend()
plt.grid(True)

# Dòng điện cuộn cảm
plt.subplot(3,1,2)
plt.plot(t, iL, 'blue', label='Dòng cuộn cảm')
plt.ylabel('Dòng điện (A)')
plt.legend()
plt.grid(True)

# Trạng thái công tắc
plt.subplot(3,1,3)
plt.plot(t, switch, 'red', label='Trạng thái van')
plt.ylabel('ON/OFF')
plt.xlabel('Thời gian (s)')
plt.legend()
plt.grid(True)

plt.tight_layout()
plt.show()
