#!/usr/bin/env python3
"""检查当前打开的窗口，找到 Diablo II 的窗口信息"""
import subprocess
import re

def get_all_windows():
    """获取所有窗口列表"""
    try:
        result = subprocess.run(
            ["xwininfo", "-root", "-tree"],
            capture_output=True, text=True
        )
        return result.stdout
    except Exception as e:
        print(f"错误: {e}")
        return ""

def find_diablo_windows():
    """寻找 Diablo 相关窗口"""
    output = get_all_windows()
    lines = output.split('\n')

    print("正在寻找 Diablo 窗口...")
    print("=" * 60)

    diablo_windows = []

    for line in lines:
        lower_line = line.lower()
        if 'diablo' in lower_line:
            print(line)
            diablo_windows.append(line)

    if not diablo_windows:
        print("未找到包含 'diablo' 的窗口")
        print("\n请尝试以下方法：")
        print("1. 在桌面终端运行: xwininfo")
        print("2. 然后点击游戏窗口")
        print("3. 查看输出的 'xwininfo:' 行中的窗口 ID")
    else:
        print("\n" + "=" * 60)
        print(f"找到 {len(diablo_windows)} 个 Diablo 窗口")

        # 尝试提取窗口 ID
        for win in diablo_windows:
            match = re.search(r'(0x[0-9a-fA-F]+)', win)
            if match:
                window_id = match.group(1)
                print(f"\n窗口 ID: {window_id}")

                # 获取该窗口的详细信息
                try:
                    result = subprocess.run(
                        ["xwininfo", "-id", window_id],
                        capture_output=True, text=True
                    )

                    info = result.stdout
                    print("\n窗口详细信息:")

                    for line in info.split('\n'):
                        if any(keyword in line for keyword in [
                            'Absolute upper-left', 'Width:', 'Height:',
                            'xwininfo:', 'WM_NAME:", "WM_CLASS:'
                        ]):
                            print(f"  {line}")
                except Exception as e:
                    print(f"  获取详细信息失败: {e}")

if __name__ == "__main__":
    find_diablo_windows()
