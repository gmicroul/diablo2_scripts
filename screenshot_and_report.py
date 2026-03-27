#!/usr/bin/env python3
"""截图并保存，报告状态"""
from PIL import ImageGrab
import subprocess
import re
import time

result = subprocess.run(['xdotool', 'search', '--name', 'Diablo II'], capture_output=True, text=True)
window_id = result.stdout.strip().split('\n')[0]

result = subprocess.run(['xwininfo', '-id', window_id], capture_output=True, text=True)
info = result.stdout

match = re.search(r'Absolute upper-left X:\s+(\d+)', info)
x = int(match.group(1)) if match else 0
match = re.search(r'Absolute upper-left Y:\s+(\d+)', info)
y = int(match.group(1)) if match else 0
match = re.search(r'Width:\s+(\d+)', info)
width = int(match.group(1)) if match else 800
match = re.search(r'Height:\s+(\d+)', info)
height = int(match.group(1)) if match else 600

print(f'窗口: ({x}, {y}) 尺寸: {width}x{height}')

# 截图
img = ImageGrab.grab(bbox=(x, y, x+width, y+height))
img.save('/home/user/.openclaw/workspace/diablo_status.png')
print('截图保存到: /home/user/.openclaw/workspace/diablo_status.png')
