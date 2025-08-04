
###### CHỈNH LƯU TÍCH CỰC 1 PHA  #######


############ NHẬP CÁC THÔNG SỐ HỆ THỐNG  ###########

import numpy as np
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt


L = 5e-3      
C = 2200e-6    
R_L = 0.1      # nội trở của cuộn cảm
V_grid = 220   # biên độ điện áp lưới 
f_grid = 50    # tần số điện áp lưới
omega_grid = 2 * np.pi * f_grid 
Ts = 0.0001    # thời gian lấy mẫu


Vdc_ref = 400  
Is_ref = 0     

# các hệ số của bộ PI
Kp_voltage = 10  
Ki_voltage = 1   
Kp_current = 10  
Ki_current = 1   


Vdc = 0  # điện áp ban đầu
Is = 0   # dòng điện ban đầu (A)
theta = 0  # Initial phase angle (rad)
integral_voltage_error = 0  # e_u = u* - u
integral_current_error = 0  # e_i = i* - i

# thời gian mô phỏng
t_end = 1  
t = np.arange(0, t_end, Ts)


####### KHAI BÁO CÁC HÀM MÔ HÌNH HÓA TỪ HỆ THỐNG THỰC #########



# hàm vòng khóa pha
def pll(v_grid):
    global theta
    e_pll = v_grid * np.sin(theta)  # Phase error
    theta_dot = omega_grid + Kp_voltage * e_pll  # PLL dynamics
    theta += theta_dot * Ts  # cập nhật giá trị góc pha
    return theta

# bộ điều khiển điện áp
def voltage_controller(Vdc, Vdc_ref):
    global integral_voltage_error
    error = Vdc_ref - Vdc
    integral_voltage_error += error * Ts
    Uref = Kp_voltage * error + Ki_voltage * integral_voltage_error
    return Uref

# bộ điều khiển dòng điện
def current_controller(Is, Is_ref, Uref):
    global integral_current_error
    error = Is_ref - Is
    integral_current_error += error * Ts
    m = Kp_current * error + Ki_current * integral_current_error + Uref
    return m

# PWM generation
def pwm(m):
    duty_cycle = np.clip(m, -1, 1)  # Clip to [-1, 1]
    return duty_cycle

# động học của hệ thống
def system_dynamics(t, x):
    Vdc, Is, theta = x
    v_grid = V_grid * np.sin(omega_grid * t)  # điện áp lưới
    theta = pll(v_grid)  # cập nhật góc pha dùng PLL
    Uref = voltage_controller(Vdc, Vdc_ref)  # điều khiển điện áp
    m = current_controller(Is, Is_ref, Uref)  # điều khiển dòng điện
    duty_cycle = pwm(m)  # tín hiệu PWM

    # điến áp ra 
    v_inverter = duty_cycle * v_grid

    # động lực của phía DC
    dVdc_dt = (v_inverter - R_L * Is) / C
    dIs_dt = -(v_inverter - Vdc) / L

    return [dVdc_dt, dIs_dt, omega_grid]


######## TÍNH TOÁN DỮ LIỆU TỪ SỐ LIỆU HỆ THỐNG VÀ CÁC HÀM ĐÃ KHAI BÁO #############



# trạng thái ban đầu 
x0 = [Vdc, Is, theta]

# giải phương trình vi phân
sol = solve_ivp(system_dynamics, (0, t_end), x0, t_eval=t)

# trích xuất kết quả để vẽ đồ thị 
Vdc_sim = sol.y[0, :]
Is_sim = sol.y[1, :]
theta_sim = sol.y[2, :]

# tính toán các tín hiệu cần thiết
v_grid = V_grid * np.sin(omega_grid * t)  # điện áp lưới
m_signal = np.zeros_like(t)  # hệ số điều chế
for i in range(len(t)):
    Uref = voltage_controller(Vdc_sim[i], Vdc_ref)
    m_signal[i] = current_controller(Is_sim[i], Is_ref, Uref)


########### LẤY KẾT QUẢ ĐÃ TÍNH ĐỂ VẼ ĐỒ THỊ ################




# vẽ đồ thị kết quả
plt.figure(figsize=(14, 18))


plt.subplot(5, 1, 1)
plt.plot(t, Is_sim, label='Is', color='red')
plt.plot(t, v_grid, label='Vs', color='blue')
plt.xlabel('Time (s)')
plt.ylabel('Current (A) / Voltage (V)')
plt.title('Is, Vs')
plt.legend()


plt.subplot(5, 1, 2)
plt.plot(t, Vdc_sim, label='Udc', color='red')
plt.axhline(y=Vdc_ref, color='black', linestyle='--', label='Reference')
plt.xlabel('Time (s)')
plt.ylabel('Voltage (V)')
plt.title('Udc')
plt.legend()


plt.subplot(5, 1, 3)
plt.plot(t, Is_sim, label='Is', color='yellow')
plt.plot(t, v_grid, label='Vs1', color='cyan')
plt.xlabel('Time (s)')
plt.ylabel('Current (A) / Voltage (V)')
plt.title('Is, Vs1')
plt.legend()


plt.subplot(5, 1, 4)
plt.plot(t, m_signal, label='PWM Signal', color='yellow')
plt.xlabel('Time (s)')
plt.ylabel('Modulation Index')
plt.title('Is, Vs3')
plt.legend()


plt.subplot(5, 1, 5)
plt.plot(t, Is_sim, label='Is', color='purple')
plt.plot(t, v_grid, label='Vs2', color='orange')
plt.xlabel('Time (s)')
plt.ylabel('Current (A) / Voltage (V)')
plt.title('Is, Vs2')
plt.legend()

plt.grid()
plt.tight_layout()
plt.show()