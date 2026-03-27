#!/usr/bin/env python3
"""
Diablo II 安全刷怪脚本
- 只在游戏里刷怪
- 需要你手动进到城市里，再运行此脚本
- 每局3分钟，循环
"""

from Xlib import X, display
from Xlib.ext import xtest
import subprocess
import time
import random
import re
from PIL import ImageGrab

FARM_DURATION = 180  # 3 分钟
SKILL_TELEPORT = "F7"
SKILL_FIREBALL = "F8"
CHAR_COLOR = (180, 140, 80)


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

    if result.returncode != 0:
        return None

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


def press_key(key):
    """模拟按键 - 使用 xdotool"""
    try:
        subprocess.run(["xdotool", "key", key], capture_output=True)
    except Exception as e:
        print(f"按键失败 {key}: {e}")
        pass


def click_at(x, y):
    """在指定位置点击鼠标左键"""
    d = display.Display()
    xtest.fake_input(d, X.MotionNotify, x=x, y=y)
    d.flush()
    time.sleep(0.1)
    xtest.fake_input(d, X.ButtonPress, 1)
    d.flush()
    time.sleep(0.05)
    xtest.fake_input(d, X.ButtonRelease, 1)
    d.flush()


def right_click():
    """右键 - 使用 xdotool"""
    try:
        subprocess.run(["xdotool", "click", "3"], capture_output=True)
    except Exception as e:
        print(f"右键失败: {e}")
        pass


def capture_screenshot(window):
    """截取游戏窗口"""
    bbox = (window["x"], window["y"], window["x"] + window["width"], window["y"] + window["height"])
    return ImageGrab.grab(bbox=bbox)


def find_character(img):
    """找到角色位置"""
    width, height = img.size
    char_pixels = []
    tolerance = 30

    for y in range(0, height, 5):
        for x in range(0, width, 5):
            try:
                r, g, b = img.getpixel((x, y))
            except:
                continue
            if (abs(r - CHAR_COLOR[0]) <= tolerance and
                abs(g - CHAR_COLOR[1]) <= tolerance and
                abs(b - CHAR_COLOR[2]) <= tolerance):
                char_pixels.append((x, y))

    if not char_pixels:
        return width // 2, height // 2

    center_x = sum(p[0] for p in char_pixels) // len(char_pixels)
    center_y = sum(p[1] for p in char_pixels) // len(char_pixels)

    return center_x, center_y


def move_northeast(window, duration=15):
    """往东北方向行走"""
    print(f"往东北方向走 {duration} 秒...")

    start_time = time.time()
    click_count = 0

    while time.time() - start_time < duration:
        click_x = window["x"] + random.randint(500, 750)
        click_y = window["y"] + random.randint(50, 250)

        click_at(click_x, click_y)
        click_count += 1
        time.sleep(0.18)

    print(f"走了 {duration} 秒，共点击 {click_count} 次")


def explore_and_farm(window, max_time):
    """刷怪"""
    start_time = time.time()
    move_count = 0

    print("开始刷怪...")

    while time.time() - start_time < max_time:
        img = capture_screenshot(window)
        char_pos = find_character(img)
        char_x, char_y = char_pos

        move_count += 1

        # 80% 概率往东北方向探索
        if random.random() < 0.8:
            target_x = min(window["width"] - 50, char_x + random.randint(50, 150))
            target_y = max(50, char_y - random.randint(50, 150))
        else:
            target_x = char_x + random.randint(-100, 100)
            target_y = char_y + random.randint(-100, 100)

        screen_x = window["x"] + target_x
        screen_y = window["y"] + target_y

        click_at(screen_x, screen_y)
        time.sleep(0.5)

        # 偶尔使用技能
        if move_count % 5 == 0:
            if random.random() < 0.3:
                press_key(SKILL_TELEPORT)
            else:
                press_key(SKILL_FIREBALL)
            right_click()

        print(f"移动 {move_count} 次", end='\r')

    print(f"\n总共移动 {move_count} 次")


def farm_session():
    """刷怪会话"""
    print("等待游戏窗口...")
    window = None
    for _ in range(30):
        window = find_window()
        if window:
            break
        time.sleep(1)

    if not window:
        print("未能找到游戏窗口，退出")
        return

    print(f"找到窗口: ({window['x']}, {window['y']})")

    # 往东北方向出城
    move_northeast(window, 15)

    # 开始刷怪
    print(f"\n===== 开始刷怪（3分钟） =====")
    explore_and_farm(window, FARM_DURATION)
    print("===== 刷怪结束 =====\n")


def main():
    """主循环"""
    print("Diablo II 安全刷怪脚本")
    print("=" * 50)
    print("⚠️  重要：请先手动进入游戏到城市里")
    print("然后再运行此脚本")
    print("=" * 50)

    input("\n按 Enter 键继续...")

    session_num = 0

    try:
        while True:
            session_num += 1
            print(f"\n\n{'='*50}")
            print(f"会话 #{session_num}")
            print(f"{'='*50}\n")

            farm_session()

            print(f"\n会话 #{session_num} 完成，等待下一局...")

            # 提示用户重启游戏
            print("请手动重启游戏（杀掉旧进程，重新进到城市）")
            input("准备好了按 Enter 继续...")

    except KeyboardInterrupt:
        print("\n\n收到停止信号，退出")


if __name__ == "__main__":
    main()
