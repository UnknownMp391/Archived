import time
try:
    with open("/proc/loadavg") as file:
        while True:
            data = file.readline().strip().split(" ")
            l1 = float(data[0]) * 25
            l2 = float(data[1]) * 25
            l3 = float(data[2]) * 25
            print(f"\r{l1:.2f}% {l2:.2f}% {l3:.2f}%",end="")
            file.seek(0)
            time.sleep(1)
except KeyboardInterrupt:
    print("\nExiting...")
