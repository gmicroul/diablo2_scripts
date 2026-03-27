#!/usr/bin/env python3
"""
Diablo II 智能刷怪脚本（桌面环境运行）
- 每次玩 3 分钟
- 自动重启游戏循环
- 用视觉识别判断角色位置

在桌面终端运行此脚本:
  python3 diablo_farm_desktop.py
"""

from Xlib import X, display
from Xlib.ext import xtest
import subprocess
import time
import random
import re
from PIL import ImageGrab

# 游戏配置
GAME_CLASS = "Diablo"
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FARM_DURATION = 180  # 3 分钟

# 技能按键
SKILL_TELEPORT = "F7"  # 瞬移
SKILL_FIREBALL = "F8"  # 火球术

# 角色颜色特征（皮肤/盔甲颜色）
CHAR_COLOR = (180, 140, 80)


def find_window():
    """找到 Diablo II 窗口位置"""
    try:
        # 尝试用窗口标题查找
        result = subprocess.run(
            ["xdotool", "search", "--name", "Diablo II"],
            capture_output=True, text=True
        )
        if result.returncode == 0 and result.stdout.strip():
            pass  # 找到了
        else:
            # 用 WM_CLASS 查找
            result = subprocess.run(
                ["xdotool", "search", "--class", "game.exe"],
                capture_output=True, text=True
            )
    except FileNotFoundError:
        print("错误: 需要 xdotool，请先安装: sudo apt install xdotool")
        return None

    if result.returncode != 0 or not result.stdout.strip():
        print("未找到 Diablo II 窗口")
        return None

    window_id = result.stdout.strip().split('\n')[0]

    # 获取窗口位置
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
    width = int(match.group(1)) if match else WINDOW_WIDTH

    match = re.search(r'Height:\s+(\d+)', info)
    height = int(match.group(1)) if match else WINDOW_HEIGHT

    print(f"找到窗口: ({x}, {y}) 尺寸: {width}x{height}")
    return {"id": window_id, "x": x, "y": y, "width": width, "height": height}


def press_key(key):
    """模拟按键"""
    d = display.Display()
    keycode = d.keysym_to_keycode(key)
    xtest.fake_input(d, X.KeyPress, keycode)
    d.flush()
    time.sleep(0.05)
    xtest.fake_input(d, X.KeyRelease, keycode)
    d.flush()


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
    """右键（使用当前技能）"""
    d = display.Display()
    xtest.fake_input(d, X.ButtonPress, 3)
    d.flush()
    time.sleep(0.05)
    xtest.fake_input(d, X.ButtonRelease, 3)
    d.flush()


def capture_screenshot(window):
    """截取游戏窗口"""
    bbox = (window["x"], window["y"], window["x"] + window["width"], window["y"] + window["height"])
    return ImageGrab.grab(bbox=bbox)


def find_character(img):
    """通过颜色特征找到角色位置"""
    width, height = img.size
    char_pixels = []
    tolerance = 30

    # 采样速度优化：每5像素检查一次
    for y in range(0, height, 5):
        for x in range(0, width, 5):
            r, g, b = img.getpixel((x, y))
            if (abs(r - CHAR_COLOR[0]) <= tolerance and
                abs(g - CHAR_COLOR[1]) <= tolerance and
                abs(b - CHAR_COLOR[2]) <= tolerance):
                char_pixels.append((x, y))

    if not char_pixels:
        return width // 2, height // 2

    center_x = sum(p[0] for p in char_pixels) // len(char_pixels)
    center_y = sum(p[1] for p in char_pixels) // len(char_pixels)

    return center_x, center_y


def click_single_player(window):
    """点击单一玩家按钮"""
    center_x = window["x"] + window["width"] // 2
    center_y = window["y"] + window["height"] // 2

    # 根据记录，单一玩家在窗口中心
    click_at(center_x, center_y)
    time.sleep(1)
    print("已点击单一玩家")


def click_character_ok(window):
    """点击角色选择 OK 按钮"""
    # 根据记录，OK 按钮在窗口右下角
    click_x = window["x"] + window["width"] - 90
    click_y = window["y"] + window["height"] - 80

    click_at(click_x, click_y)
    time.sleep(0.5)
    print("已点击角色 OK")


def click_normal_difficulty(window):
    """点击普通难度"""
    center_x = window["x"] + window["width"] // 2
    center_y = window["y"] + window["height"] // 2 - 5

    click_at(center_x, center_y)
    time.sleep(1)
    print("已选择普通难度")


def enter_game(window):
    """进入游戏流程"""
    print("\n===== 进入游戏 =====")
    click_single_player(window)
    click_character_ok(window)
    click_normal_difficulty(window)
    time.sleep(2)
    print("===== 已进入游戏 =====\n")


def move_northeast(window, duration=15):
    """往东北方向行走"""
    print(f"往东北方向走 {duration} 秒...")

    start_time = time.time()
    click_count = 0

    while time.time() - start_time < duration:
        # 点击窗口的右上区域（往东北走）
        click_x = window["x"] + random.randint(500, 750)
        click_y = window["y"] + random.randint(50, 250)

        click_at(click_x, click_y)
        click_count += 1
        time.sleep(0.18)

    print(f"走了 {duration} 秒，共点击 {click_count} 次")


def explore_and_farm(window, max_time):
    """探索并战斗"""
    start_time = time.time()
    move_count = 0

    print("开始刷怪...")

    while time.time() - start_time < max_time:
        img = capture_screenshot(window)
        char_pos = find_character(img)
        char_x, char_y = char_pos

        move_count += 1

        # 80% 概率往东北方向探索，20% 随机探索
        if random.random() < 0.8:
            target_x = min(window["width"] - 50, char_x + random.randint(50, 150))
            target_y = max(50, char_y - random.randint(50, 150))
        else:
            target_x = char_x + random.randint(-100, 100)
            target_y = char_y + random.randint(-100, 100)

        # 转换为屏幕坐标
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


def kill_wine_processes():
    """杀掉所有 wine 相关进程"""
    print("\n杀掉旧的 wine 进程...")
    subprocess.run(["pkill", "-9", "wine", "wine64", "wineserver"],
                   stderr=subprocess.DEVNULL)
    time.sleep(1)


def farm_session():
    """执行一次刷怪会话"""
    # 杀掉旧进程
    kill_wine_processes()

    # 等待游戏窗口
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

    # 进入游戏
    enter_game(window)

    # 往东北方向出城
    move_northeast(window, 15)

    # 开始刷怪（3分钟）
    print(f"\n===== 开始刷怪（3分钟） =====")
    explore_and_farm(window, FARM_DURATION)
    print("===== 刷怪结束 =====\n")


def main():
    """主循环"""
    print("Diablo II 智能刷怪脚本（桌面环境）")
    print("-" * 50)
    print("每局玩 3 分钟")
    print("按 Ctrl+C 停止\n")

    session_num = 0

    try:
        while True:
            session_num += 1
            print(f"\n\n{'='*50}")
            print(f"会话 #{session_num}")
            print(f"{'='*50}\n")

            farm_session()

            print(f"\n会话 #{session_num} 完成，准备重启...")
            time.sleep(2)

    except KeyboardInterrupt:
        print("\n\n收到停止信号，退出")
        kill_wine_processes()


if __name__ == "__main__":
    main()
