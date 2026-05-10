"""键盘输入模拟器 - 统一入口

用法:
    python main.py gui          # 启动图形界面（默认）
    python main.py cli          # 启动命令行交互模式
    python main.py cli -t "文本" # 命令行直接输入
    python main.py cli -f 文件  # 命令行从文件读取
"""

import sys
import os

# 将项目根目录加入路径，确保 src 可导入
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "cli":
        # 命令行模式：移除 "cli" 参数后传递给 argparse
        sys.argv.pop(1)
        from src.cli import main as cli_main

        cli_main()
    else:
        # 图形界面模式（默认）
        import tkinter as tk
        from src.gui import InputSimulatorApp

        root = tk.Tk()
        app = InputSimulatorApp(root)
        root.mainloop()


if __name__ == "__main__":
    main()
