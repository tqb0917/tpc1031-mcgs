import ctypes, sys, time
u = ctypes.windll.user32
x1, y1, x2, y2 = map(int, sys.argv[1:5])
u.SetCursorPos(x1, y1)
time.sleep(0.15)
u.mouse_event(0x0002, 0, 0, 0, 0)
time.sleep(0.15)
steps = 12
for i in range(1, steps + 1):
    x = x1 + (x2 - x1) * i // steps
    y = y1 + (y2 - y1) * i // steps
    u.SetCursorPos(x, y)
    time.sleep(0.03)
time.sleep(0.15)
u.mouse_event(0x0004, 0, 0, 0, 0)
print("dragged", (x1, y1), (x2, y2))
