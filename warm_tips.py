import tkinter as tk
import random

# 存储所有窗口，用于 ESC 全部关闭
_all_windows = []

tips = [
    '多喝水哦~', '保持微笑呀', '每天都要元气满满',
    '记得吃水果', '保持好心情', '好好爱自己', '多穿衣服',
    '梦想成真', '期待下一次见面', '天天开心',
    '顺顺利利', '早点休息', '愿所有烦恼都消失',
    '别熬夜', '今天过得开心嘛', '天冷了，多穿衣服'
]

bg_colors = [
    'lightpink', 'skyblue', 'lightgreen', 'lavender',
    'lightyellow', 'plum', 'coral', 'bisque', 'aquamarine',
    'mistyrose', 'honeydew', 'lavenderblush', 'oldlace'
]

POPUP_COUNT = 300


def spawn_tip(root):
    """弹出一个温馨提示窗口。"""
    window = tk.Toplevel(root)
    window_width = 250
    window_height = 60
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = random.randrange(0, screen_width - window_width)
    y = random.randrange(0, screen_height - window_height)

    window.title('温馨提示')
    window.geometry(f"{window_width}x{window_height}+{x}+{y}")

    tk.Label(
        window,
        text=random.choice(tips),
        bg=random.choice(bg_colors),
        font=('微软雅黑', 16),
        width=30,
        height=3
    ).pack()
    window.attributes('-topmost', True)
    window.bind('<Escape>', lambda _: close_all(root))
    _all_windows.append(window)


def close_all(root):
    """ESC 关闭所有窗口并退出。"""
    for w in _all_windows:
        try:
            w.destroy()
        except Exception:
            pass
    root.quit()
    root.destroy()


if __name__ == '__main__':
    root = tk.Tk()
    root.title('温馨提示')
    root.geometry('1x1+0+0')
    root.attributes('-topmost', True)
    root.bind('<Escape>', lambda _: close_all(root))

    def spawn_batch(remaining):
        """每次弹 20 个，间隔 10ms 弹下一批，文字同步显示。"""
        for _ in range(min(20, remaining)):
            spawn_tip(root)
        if remaining > 20:
            root.after(10, spawn_batch, remaining - 20)

    root.after(0, spawn_batch, POPUP_COUNT)
    root.mainloop()
