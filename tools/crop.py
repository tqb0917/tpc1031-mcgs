import sys
import win32gui, win32ui, win32con

src_path, dst_path = sys.argv[1], sys.argv[2]
x1, y1, x2, y2 = map(int, sys.argv[3:7])
# Capture the requested screen region at native pixel resolution
hdc = win32gui.GetDC(0)
dc = win32ui.CreateDCFromHandle(hdc)
mem = dc.CreateCompatibleDC()
out = win32ui.CreateBitmap()
w, h = x2 - x1, y2 - y1
out.CreateCompatibleBitmap(dc, w, h)
mem.SelectObject(out)
mem.BitBlt((0, 0), (w, h), dc, (x1, y1), win32con.SRCCOPY)
out.SaveBitmapFile(mem, dst_path)
print(dst_path, w, h)
