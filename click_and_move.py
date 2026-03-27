#!/usr/bin/env python3
"""点击游戏窗口让角色移动，每次点击停一秒"""

from Xlib import X, display
from Xlib.ext import xtest
import time
import sys

# 游戏窗口位置（需要根据实际情况调整）
# 根据游戏代码，游戏窗口通常是 640x360 或更大
WINDOW_X = 100  # 左上角X坐标，需要调整
WINDOW_Y = 100  # 左上角Y坐标，需要调整

# 鼠标点击位置列表（模拟点击游戏不同区域让角色移动）
# 根据游戏布局，这些是不同区域的大概位置
CLICK_POSITIONS = [
    # 休息室
    (620, 180, "休息室"),
    # 办公桌位置
    (760, 320, "办公桌"),
    # 休息室
    (560, 220, "休息室"),
    # 办公桌位置
    (830, 280, "办公桌"),
]

def click_at(x, y, description):
    """在指定位置点击鼠标左键"""
    d = display.Display()

    print(f"点击 {description}: 位置 ({x}, {y})")

    # 移动鼠标
    xtest.fake_input(d, X.MotionNotify, x=x, y=y)
    d.flush()
    time.sleep(0.2)

    # 按下鼠标左键
    xtest.fake_input(d, X.ButtonPress, 1)
    d.flush()
    time.sleep(0.1)

    # 释放鼠标左键
    xtest.fake_input(d, X.ButtonRelease, 1)
    d.flush()

def main():
    if len(sys.argv) > 1:
        # 如果第一个参数是数字，使用它作为窗口X偏移
        try:
            offset_x = int(sys.argv[1])
            print(f"使用窗口X偏移: {offset_x}")
        except:
            offset_x = 0
    else:
        offset_x = 0

    if len(sys.argv) > 2:
        try:
            offset_y = int(sys.argv[2])
            print(f"使用窗口Y偏移: {offset_y}")
        except:
            offset_y = 0
    else:
        offset_y = 0

    print("开始点击移动，每次点击停一秒...")
    print(f"窗口偏移: ({offset_x}, {offset_y})")
    print("按 Ctrl+C 停止\n")

    try:
        cycle = 0
        while True:
            cycle += 1
            print(f"\n--- 循环 {cycle} ---")

            for i, (rel_x, rel_y, desc) in enumerate(CLICK_POSITIONS):
                # 计算绝对坐标（窗口位置 + 游戏内相对坐标）
                click_x = WINDOW_X + offset_x + rel_x
                click_y = WINDOW_Y + offset_y + rel_y

                click_at(click_x, click_y, desc)

                # 停一秒
                time.sleep(1)

            print(f"\n循环 {cycle} 完成")
            time.sleep(2)

    except KeyboardInterrupt:
        print("\n\n收到停止信号，退出")

if __name__ == "__main__":
    main()
