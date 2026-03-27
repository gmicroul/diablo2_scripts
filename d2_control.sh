#!/bin/bash
# Diablo II 快速启动脚本，方便用户调用

SCRIPT_DIR="/home/user/.openclaw/workspace/diablo2_scripts"

case "$1" in
    "进入diablo2"|"enter"|"进入")
        echo "启动 Diablo II..."
        python3 "$SCRIPT_DIR/auto_enter_game.py"
        ;;
    "简单刷怪"|"farm"|"刷怪")
        echo "启动刷怪脚本..."
        python3 "$SCRIPT_DIR/diablo_farm_simple.py"
        ;;
    *)
        echo "用法:"
        echo "  $0 进入diablo2 - 进入游戏"
        echo "  $0 简单刷怪   - 开始刷怪"
        echo ""
        echo "示例:"
        echo "  $0 进入diablo2"
        echo "  $0 简单刷怪"
        exit 1
        ;;
esac
