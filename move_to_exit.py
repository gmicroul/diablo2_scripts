#!/usr/bin/env python3
"""让角色走到城外门口，然后开始刷怪"""

from Xlib import X, display
from Xlib.ext import xtest
import subprocess
import time
import random
import re

def find_window():
    """找到 Diablo II 窗口位置"""
    try:
        result = subprocess.run(
            ["xdotool", "search", "--name", "Diablo II"],
            capture_output=True, text=True
        )
        if result.returncode != 0 or not result.stdout.strip():
            result = subprocess.run(
                ["xdotool", "search", "--class", "game.exe"],
                capture_output=True, text=True
            )
    except FileNotFoundError:
        return None

    if result.returncode != 0 or not result.stdout.strip():
        return None

    window_id = result.stdout.strip().split('\n')[0]
    result = subprocess.run(
        ["xwininfo", "-id", window_id],
        capture_output=True, text=True
    )

    info = result.stdout
    match = re.search(r'Absolute upper-left X:\s+(\d+)', info)
    x = int(match.group(1)) if match else 0
    match = re.search(r'Absolute upper-left Y:\s+(\d+)', info)
    y = int(match.group(1)) if match else 0
    match = re.search(r'Width:\s+(\d+)', info)
    width = int(match.group(1)) if match else 800
    match = re.search(r'Height:\s+(\d+)', info)
    height = int(match.group(1)) if match else 600

    return {"id": window_id, "x": x, "y": y, "width": width, "height": height}


def click_at(x, y):
    """点击"""
    d = display.Display()
    xtest.fake_input(d, X.MotionNotify, x=x, y=y)
    d.flush()
    time.sleep(0.1)
    xtest.fake_input(d, X.ButtonPress, 1)
    d.flush()
    time.sleep(0.05)
    xtest.fake_input(d, X.ButtonRelease, 1)
    d.flush()


def move_to_exit(window):
    """往东北方向一直走到城外"""
    print("开始往城外走（最多30秒，按 Ctrl+C 提前停止）...")

    start_time = time.time()
    click_count = 0

    try:
        while time.time() - start_time < 30:
            # 点击窗口右上区域（往东北走）
            click_x = window["x"] + random.randint(600, 750)
            click_y = window["y"] + random.randint(50, 200)

            click_at(click_x, click_y)
            click_count += 1
            time.sleep(0.2)

            print(f"已走 {int(time.time() - start_time)} 秒，点击 {click_count} 次", end='\r')

        print(f"\n走了 30 秒，共点击 {click_count} 次")
        print("应该已经出城了，现在可以开始刷怪")

    except KeyboardInterrupt:
        print(f"\n\n已走 {int(time.time() - start_time)} 秒，点击 {click_count} 次")
        print("已停止当前位置，现在可以开始刷怪")


def main():
    print("让角色走到城外门口")
    print("-" * 50)

    window = None
    for _ in range(10):
        window = find_window()
        if window:
            break
        time.sleep(0.5)

    if not window:
        print("未找到游戏窗口")
        return

    print(f"找到窗口: ({window['x']}, {window['y']})")

    move_to_exit(window)


if __name__ == "__main__":
    main()
