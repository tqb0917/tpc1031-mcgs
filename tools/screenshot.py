import sys
import win32api, win32gui, win32ui, win32con

path = sys.argv[1] if len(sys.argv) > 1 else "screen.bmp"
w = win32api.GetSystemMetrics(0)
h = win32api.GetSystemMetrics(1)
hwnd = win32gui.GetDesktopWindow()
dc = win32gui.GetWindowDC(hwnd)
src = win32ui.CreateDCFromHandle(dc)
mem = src.CreateCompatibleDC()
bmp = win32ui.CreateBitmap()
bmp.CreateCompatibleBitmap(src, w, h)
mem.SelectObject(bmp)
mem.BitBlt((0, 0), (w, h), src, (0, 0), win32con.SRCCOPY)
bmp.SaveBitmapFile(mem, path)
mem.DeleteDC()
src.DeleteDC()
win32gui.ReleaseDC(hwnd, dc)
print(path, w, h)
