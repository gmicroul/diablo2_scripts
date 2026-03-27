#!/bin/bash
# 在这个终端运行，然后点击游戏窗口
echo "请点击 Diablo II 游戏窗口..."
xprop | grep -E "WM_NAME|WM_CLASS"
