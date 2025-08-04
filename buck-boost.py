import numpy as np
import matplotlib.pyplot as plt

def conv(Vi, L, C, R, D, Fs, T):
    Ts = 1 / Fs
    N = int(T / Ts)

    tm = np.zeros(N)
    Vo = np.zeros(N)
    IL = np.zeros(N)
    Sw = np.zeros(N)

    Vo[0] = 0
    IL[0] = 0

    for n in range(1, N):
        tm[n] = tm[n - 1] + Ts

        if (tm[n] % (1 / Fs)) < (D / Fs):
            Sw[n] = 1
        else:
            Sw[n] = 0

        dIL_on = (Vi - Vo[n - 1]) * D * Ts / L
        dIL_off = (-Vo[n - 1]) * (1 - D) * Ts / L

        IL[n] = IL[n - 1] + dIL_on + dIL_off

        Vo[n] = Vo[n - 1] + (IL[n] - Vo[n - 1] / R) * Ts / C

    return tm, Vo, IL, Sw

if __name__ == "__main__":
    Vi = 12
    L = 100e-6
    C = 100e-6
    R = 10
    D = 0.6
    Fs = 10e3
    T = 0.1

    tm, Vo, IL, Sw = conv(Vi, L, C, R, D, Fs, T)

    plt.figure(figsize=(14, 10))

    plt.subplot(3, 1, 1)
    plt.plot(tm, Vo, color="blue")
    plt.xlabel("Time (s)")
    plt.ylabel("Vo (V)")
    plt.grid(True)

    plt.subplot(3, 1, 2)
    plt.plot(tm, IL, color="green")
    plt.xlabel("Time (s)")
    plt.ylabel("IL (A)")
    plt.grid(True)

    plt.subplot(3, 1, 3)
    plt.plot(tm, Sw, color="red", drawstyle="steps-post")
    plt.xlabel("Time (s)")
    plt.ylabel("Sw")
    plt.yticks([0, 1], ["OFF", "ON"])
    plt.grid(True)

    plt.tight_layout()
    plt.show()
