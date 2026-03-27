#!/usr/bin/env python3
from Xlib import X, display
from Xlib.ext import xtest
import time

# 连接到显示
d = display.Display()

# Diablo II 窗口位置（从 xwininfo 获取）
window_x = 12
window_y = 1674
window_width = 800
window_height = 600

# Diablo II "Single Player" 按钮的大致位置
# 突击尝试不同的位置
button_x = window_x + int(window_width * 0.2)
button_y = window_y + int(window_height * 0.45)

print(f"移动到位置：{button_x}, {button_y}")

# 移动鼠标
xtest.fake_input(d, X.MotionNotify, x=button_x, y=button_y)
d.flush()
time.sleep(0.5)

# 模拟鼠标按下
xtest.fake_input(d, X.ButtonPress, 1)
d.flush()
time.sleep(0.1)

# 模拟鼠标释放
xtest.fake_input(d, X.ButtonRelease, 1)
d.flush()

print(f"已点击位置：{button_x}, {button_y}")
