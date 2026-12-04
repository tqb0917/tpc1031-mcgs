import sys, time
import win32api, win32gui, win32con, win32process, psutil

def click(x, y):
    win32api.SetCursorPos((x, y))
    time.sleep(0.12)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
    time.sleep(0.08)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
    time.sleep(0.25)

def bring(h):
    for p in psutil.process_iter(['name', 'pid']):
        if p.info['name'] == 'WorkBuddy.exe':
            def cb(w, ctx):
                if win32gui.IsWindowVisible(w) and win32process.GetWindowThreadProcessId(w)[1] == p.info['pid']:
                    win32gui.ShowWindow(w, win32con.SW_MINIMIZE)
            win32gui.EnumWindows(cb, None)
    win32gui.SetWindowPos(h, -1, 0, 0, 0, 0, win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
    win32gui.SetWindowPos(h, -2, 0, 0, 0, 0, win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
    time.sleep(0.2)

import win32process

def find_main():
    best = []
    def cb(h, ctx):
        t = win32gui.GetWindowText(h)
        if win32gui.IsWindowVisible(h) and t == 'McgsPro组态环境':
            r = win32gui.GetWindowRect(h)
            if r[2] - r[0] > 1000:
                best.append(h)
    win32gui.EnumWindows(cb, None)
    return best[0] if best else None

def dismiss_dialogs():
    for h in list(_windows()):
        t = win32gui.GetWindowText(h)
        if t == 'McgsPro组态环境' and win32gui.GetWindowRect(h)[2] - win32gui.GetWindowRect(h)[0] < 800:
            buttons = []
            def cb(c, ctx):
                if win32gui.GetClassName(c) == 'Button':
                    buttons.append((win32gui.GetWindowText(c), c))
            win32gui.EnumChildWindows(h, cb, None)
            target = None
            for text, c in buttons:
                if '否' in text or '取消' in text:
                    target = c
                    break
            if target:
                r = win32gui.GetWindowRect(target)
                click((r[0] + r[2]) // 2, (r[1] + r[3]) // 2)
            else:
                win32gui.PostMessage(h, win32con.WM_CLOSE, 0, 0)
            time.sleep(0.4)

def _windows():
    out = []
    def cb(h, ctx):
        if win32gui.IsWindowVisible(h):
            out.append(h)
    win32gui.EnumWindows(cb, None)
    return out

def open_window_editor(index=0):
    dismiss_dialogs()
    h = find_main()
    if not h:
        raise RuntimeError('MCGS main window not found')
    bring(h)
    anim = []
    def cb(c, ctx):
        if win32gui.GetClassName(c) == 'Button' and '动画组态' in win32gui.GetWindowText(c):
            anim.append(c)
    win32gui.EnumChildWindows(h, cb, None)
    if not anim:
        raise RuntimeError('workbench not found')
    wb = win32gui.GetParent(anim[0])
    l, t, r, b = win32gui.GetWindowRect(wb)
    # window icons laid out 6 per row, ~72px apart, first at left+62
    col, row = index % 6, index // 6
    click(l + 62 + col * 73, t + 99 + row * 63)
    br = win32gui.GetWindowRect(anim[0])
    click((br[0] + br[2]) // 2, (br[1] + br[3]) // 2)
    time.sleep(0.6)
    return h

if __name__ == '__main__':
    idx = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    print(open_window_editor(idx))
