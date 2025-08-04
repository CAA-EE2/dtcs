import numpy as np
import matplotlib.pyplot as plt

#===== THÔNG SỐ BỘ DC - DC BOOST CONVERTER
Vin = 12.0      # Điện áp đầu vào (V)
L = 100e-6      # Độ tự cảm (H)
C = 100e-6      # Điện dung (F)
R = 10.0        # Tải (Ohm)
D = 0.5         # Duty cycle (0-1)
fs = 50e3       # Tần số đóng cắt (Hz)
Ts = 1/fs       # Chu kỳ đóng cắt (s)

#========= THỜI GIAN MÔ PHỎNG
t_sim = 0.01    # Thời gian mô phỏng (s)
dt = 1e-7       # Bước thời gian (s)
n = int(t_sim/dt) # Số điểm mô phỏng

#======== KHỞI TẠO CÁC BIẾN
t = np.zeros(n)
iL = np.zeros(n)  # Dòng qua cuộn cảm
vC = np.zeros(n)   # Điện áp trên tụ
vout = np.zeros(n) # Điện áp đầu ra
switch = np.zeros(n, dtype=bool) # Trạng thái công tắc

#======= ĐIỀU KIỆN BAN ĐẦU
iL[0] = 0.0
vC[0] = Vin

#====== HÀM CHUYỂN CHẾ ĐỘ VAN MOSFET
for k in range(n-1):
    t[k+1] = t[k] + dt
    if (t[k] % Ts) < (D * Ts): # điều kiện chuyển trạng thái
        switch[k] = True  # VAN KHÓA DÒNG
    else:
        switch[k] = False # VAN DẪN DÒNG

#====== HỆ PHƯƠNG TRÌNH VI PHÂN ỨNG VỚI MỖI CHẾ ĐỘ VAN MOSFET
    if switch[k]: # van khóa dòng ( diode không dẫn )
        diL_dt = Vin / L
        dvC_dt = -vC[k] / (R * C)
    else: # van dẫn dòng ( diode dẫn )
        diL_dt = (Vin - vC[k]) / L
        dvC_dt = (iL[k] - vC[k]/R) / C
    # Cập nhật trạng thái
    iL[k+1] = iL[k] + diL_dt * dt
    vC[k+1] = vC[k] + dvC_dt * dt
    vout[k+1] = vC[k+1]

#======== KẾT QUẢ MÔ PHỎNG
plt.figure(figsize=(12, 8))

# Điện áp đầu ra
plt.subplot(3, 1, 1)
plt.plot(t, vout, 'b')
plt.title('KẾT QUẢ MÔ PHỎNG DC - DC boost converter')
plt.ylabel('uC (V)')
plt.axhline(y=Vin/(1-D), color='r', linestyle='--', label=f'Điện áp lý thuyết ({Vin/(1-D):.2f} V)')
plt.grid(True)

# Dòng điện cuộn cảm
plt.subplot(3, 1, 2)
plt.plot(t, iL, 'r')
plt.ylabel('iL (A)')
plt.grid(True)

# Trạng thái công tắc
plt.subplot(3, 1, 3)
plt.plot(t, switch, 'g')
plt.ylabel('TRẠNG THÁI VAN MOSFET')
plt.xlabel('Time (s)')
plt.yticks([0, 1], ['MỞ', 'ĐÓNG'])
plt.xlim(0,0.000175)
plt.grid(True)

plt.tight_layout()
plt.show()
