#!/usr/bin/env python3
"""
Diablo II 简单刷怪脚本（不用视觉识别）
- F8 冰雹：施展两次
- F7 瞬移：施展一次
- 随机走动三步
- 循环
- 每3分钟结束
"""

import os
# 设置 DISPLAY
os.environ['DISPLAY'] = ':0'

from Xlib import X, display
from Xlib.ext import xtest
import subprocess
import time
import random
import re

FARM_DURATION = 180  # 3 分钟
SKILL_ICE = "F8"     # 冰雹
SKILL_TELEPORT = "F7" # 瞬移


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


def press_key_to_window(window, key):
    """使用 xdotool 向窗口发送按键"""
    try:
        subprocess.run(
            ["xdotool", "key", "--window", window["id"], key],
            capture_output=True,
            timeout=5
        )
    except Exception as e:
        # 备用：使用 Xlib 全局方式
        try:
            d = display.Display()
            keycode = d.keysym_to_keycode(key)
            xtest.fake_input(d, X.KeyPress, keycode)
            d.flush()
            time.sleep(0.05)
            xtest.fake_input(d, X.KeyRelease, keycode)
            d.flush()
        except:
            pass


def right_click_to_window(window):
    """使用 xdotool 向窗口发送右键"""
    try:
        center_x = window["x"] + window["width"] // 2
        center_y = window["y"] + window["height"] // 2
        subprocess.run(
            ["xdotool", "click", "--window", window["id"], "3"],
            capture_output=True,
            timeout=5
        )
    except Exception as e:
        # 备用：使用 Xlib 全局方式
        try:
            d = display.Display()
            center_x = window["x"] + window["width"] // 2
            center_y = window["y"] + window["height"] // 2
            xtest.fake_input(d, X.MotionNotify, x=center_x, y=center_y)
            d.flush()
            time.sleep(0.05)
            xtest.fake_input(d, X.ButtonPress, 3)
            d.flush()
            time.sleep(0.05)
            xtest.fake_input(d, X.ButtonRelease, 3)
            d.flush()
        except:
            pass


def press_key(key):
    """模拟按键（备用）"""
    press_key_to_window(find_window(), key)


def right_click():
    """右键（备用）"""
    right_click_to_window(find_window())


def is_window_focused(window):
    """检查窗口是否有焦点"""
    try:
        result = subprocess.run(
            ["xdotool", "getactivewindow"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0 and result.stdout.strip():
            active_window = result.stdout.strip()
            return active_window == window["id"]
        return False
    except Exception as e:
        return False


def wait_for_window_focus(window, timeout=30):
    """等待游戏窗口获得焦点，或提示用户手动切换"""
    print("\n检查游戏窗口焦点...", flush=True)
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        if is_window_focused(window):
            print("✓ 游戏窗口已激活", flush=True)
            return True
        time.sleep(1)
    
    print("\n⚠️  游戏窗口未激活！请手动切换到游戏窗口，然后按回车继续...", flush=True)
    input()
    return True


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


def use_skill_twice(window):
    """使用两次 F8 冰雹"""
    print("冰雹 x2", end=' ', flush=True)
    for _ in range(2):
        press_key_to_window(window, SKILL_ICE)
        time.sleep(0.3)  # 增加按键间隔，确保技能切换成功
        right_click_to_window(window)
        time.sleep(0.4)  # 增加施法间隔


def teleport(window):
    """使用一次瞬移"""
    print("瞬移", end=' ', flush=True)
    press_key_to_window(window, SKILL_TELEPORT)
    time.sleep(0.3)  # 增加按键间隔，确保技能切换成功
    right_click_to_window(window)
    time.sleep(0.4)  # 增加施法间隔


def random_move(window, steps=3):
    """随机走动指定步数（在屏幕中央区域探索）"""
    # 屏幕中央区域，避免走到边缘
    center_x = window["x"] + window["width"] // 2
    center_y = window["y"] + window["height"] // 2

    for i in range(steps):
        # 在中心点周围 200 像素范围内随机点击
        offset_x = random.randint(-200, 200)
        offset_y = random.randint(-200, 200)

        click_x = center_x + offset_x
        click_y = center_y + offset_y

        click_at(click_x, click_y)
        time.sleep(0.5)

    print(f"走动{steps}步", end=' ', flush=True)


def combat_cycle(window):
    """一个战斗循环"""
    use_skill_twice(window)
    teleport(window)
    random_move(window, steps=3)
    print()


def farm_loop(window, max_time):
    """刷怪循环"""
    start_time = time.time()
    cycle_count = 0

    print("=" * 50)
    print("开始刷怪循环")
    print("=" * 50)

    while time.time() - start_time < max_time:
        # 每次循环前重新检查窗口（防止窗口被关闭或切换）
        current_window = find_window()
        if not current_window:
            print("\n警告：游戏窗口未找到，停止刷怪")
            break

        cycle_count += 1

        remaining = int(max_time - (time.time() - start_time))
        print(f"循环 #{cycle_count} - 剩余 {remaining} 秒")

        combat_cycle(current_window)

    print("=" * 50)
    print(f"刷怪结束！共完成 {cycle_count} 个循环")
    print("=" * 50)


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

    print("注意：请确保游戏窗口在前台", flush=True)
    time.sleep(2)

    # 直接开始刷怪
    farm_loop(window, FARM_DURATION)


def main():
    """主循环"""
    print("Diablo II 简单刷怪脚本")
    print("=" * 50)
    print("策略:")
    print("  - F8 冰雹 x2")
    print("  - F7 瞬移 x1")
    print("  - 随机走动 3 步")
    print("  - 每 3 分钟结束")
    print("=" * 50)
    print("\n开始刷怪...\n")

    session_num = 0

    try:
        while True:
            session_num += 1
            print(f"\n\n{'='*50}")
            print(f"会话 #{session_num}")
            print(f"{'='*50}\n")

            farm_session()

            print(f"\n会话 #{session_num} 完成")
            print("请手动重启游戏，然后按 Enter 继续...")

            input("准备好了按 Enter 继续...")

    except KeyboardInterrupt:
        print("\n\n收到停止信号，退出")


if __name__ == "__main__":
    main()
