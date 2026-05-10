"""键盘输入模拟器 - 命令行界面"""

import sys
import os
import time
import glob
import argparse
import platform

from src.core import KeyboardSimulator

# Windows下确保中文显示正常
if platform.system() == "Windows":
    os.system("chcp 65001")


class CLIApp:
    """命令行交互应用"""

    def __init__(self):
        self.sim = KeyboardSimulator()
        self.sim.load_config()

    # ── 菜单 ──────────────────────────────────────────────

    @staticmethod
    def display_menu():
        print("\n=== 键盘输入模拟器菜单 ===")
        print("1. 手动输入文本")
        print("2. 从文件读取文本")
        print("3. 修改配置")
        print("4. 退出")
        print("键盘输入模拟器 - 站着跑的火车和AI制造的垃圾...")
        print("=======================")

    # ── 文本输入 ──────────────────────────────────────────

    @staticmethod
    def input_text():
        """交互式输入文本，输入 '.' 结束"""
        print("\n请输入要模拟输入的文本（输入 '.' 并按回车结束）：")
        lines = []
        try:
            while True:
                line = input()
                if line == ".":
                    break
                lines.append(line)
            return "\n".join(lines)
        except KeyboardInterrupt:
            print("\n操作已取消")
            return ""

    # ── 文件读取 ──────────────────────────────────────────

    def read_from_file(self):
        """从文件读取文本"""
        print("\n从文件读取文本")

        txt_files = glob.glob("*.txt")
        if txt_files:
            print("当前目录下可用的文本文件：")
            for i, f in enumerate(txt_files, 1):
                print(f"{i}. {f}")

        file_path = input("请输入文件路径（或序号）：")

        if file_path.isdigit() and txt_files:
            idx = int(file_path) - 1
            if 0 <= idx < len(txt_files):
                file_path = txt_files[idx]

        if os.path.exists(file_path) and os.path.isdir(file_path):
            print(f"错误：'{file_path}' 是一个目录，不是文件！")
            return ""

        try:
            text, enc = self.sim.read_file(file_path)
            if text.strip():
                print(f"成功读取文件：{file_path}")
                print(f"文本长度: {len(text)} 字符")
                return text
            else:
                print("文件内容为空")
                return ""
        except FileNotFoundError:
            print(f"找不到文件: {file_path}")
            return ""
        except PermissionError:
            print(f"权限错误：无法访问 '{file_path}'")
            return ""
        except Exception as e:
            print(f"读取文件时发生错误: {e}")
            return ""

    # ── 配置修改 ──────────────────────────────────────────

    def modify_config(self):
        """交互式修改配置"""
        cfg = self.sim.config
        print("\n修改配置")
        print(f"当前配置:")
        print(f"  基本延迟时间: {cfg['delay']:.2f}秒")
        print(f"  英文字符延迟: {cfg['en_delay']:.2f}秒")
        print(f"  中文字符延迟: {cfg['cn_delay']:.2f}秒")
        print(f"  换行延迟: {cfg['line_delay']:.2f}秒")
        print(f"  批量处理延迟: {cfg['batch_delay']:.2f}秒")
        print(f"  休息间隔: {cfg['sleep_interval']}字符")
        print(f"  休息时长: {cfg['sleep_duration']:.2f}秒")
        print(f"  倒计时时间: {cfg['countdown']}秒")

        prompts = [
            ("delay", "基本延迟时间", float, 0.01),
            ("en_delay", "英文字符延迟", float, 0.01),
            ("cn_delay", "中文字符延迟", float, 0.01),
            ("line_delay", "换行延迟", float, 0.1),
            ("batch_delay", "批量处理延迟", float, 0.1),
            ("sleep_interval", "休息间隔（字符数）", int, 10),
            ("sleep_duration", "休息时长", float, 0.1),
            ("countdown", "倒计时时间", int, 1),
        ]

        for key, label, cast, min_val in prompts:
            try:
                val = input(f"请输入新的{label}（当前 {cfg[key]}）：")
                if val.strip():
                    cfg[key] = max(min_val, cast(val))
            except ValueError:
                print(f"无效的{label}，保持原值")

        print(f"\n更新后的配置:")
        print(f"  基本延迟时间: {cfg['delay']:.2f}秒")
        print(f"  英文字符延迟: {cfg['en_delay']:.2f}秒")
        print(f"  中文字符延迟: {cfg['cn_delay']:.2f}秒")
        print(f"  倒计时时间: {cfg['countdown']}秒")
        self.sim.save_config()

    # ── 执行输入 ──────────────────────────────────────────

    def do_simulate(self, text):
        """执行输入模拟"""
        if not text or not text.strip():
            print("错误：输入文本为空")
            return

        preview = text[:100] + ("..." if len(text) > 100 else "")
        print(f"文本长度: {len(text)} 字符")
        print(f"预览: {preview}")
        print("注意：使用微软输入法时请确保当前为英文输入法")
        input("按回车继续...")

        # 分析文本
        analysis = self.sim.analyze_text(text)
        mode = self.sim.suggest_mode(text)
        if analysis["non_ascii_chars"] > 0:
            pct = analysis["non_ascii_chars"] / analysis["total_chars"] * 100
            print(f"检测到非ASCII字符: {analysis['non_ascii_chars']}个 ({pct:.1f}%)")
            print("建议: 包含中文时使用输入法模式，纯英文使用快速模式")
        else:
            print("文本仅包含ASCII字符，建议使用快速模式")

        # 选择输入模式
        print("\n请选择输入模式：")
        print("1. 快速模式 - 只输入ASCII字符（英文、数字、标点），忽略中文")
        print("2. 输入法模式 - 依赖系统输入法输入中文（稳定可靠）")
        while True:
            choice = input("请输入选择 (1 或 2): ")
            if choice == "1":
                mode = "fast"
                break
            elif choice == "2":
                mode = "ime"
                break
            else:
                print("无效的选择，请重新输入1或2")

        # 倒计时
        countdown = self.sim.config["countdown"]
        print(f"\n{countdown}秒后开始输入...")
        for i in range(countdown, 0, -1):
            print(f"{i}...")
            time.sleep(1)

        # 执行
        if mode == "fast":
            success = self.sim.fast_type_ascii(text, delay=self.sim.config["delay"])
        else:
            success = self.sim.ime_type_unicode(text)

        if success:
            print("\n输入完成！")
        else:
            print("\n输入过程中遇到问题！")

    # ── 主循环 ────────────────────────────────────────────

    def run(self):
        """交互模式主循环"""
        while True:
            self.display_menu()
            choice = input("请选择操作 (1-4): ")

            if choice == "1":
                text = self.input_text()
                if text.strip():
                    self.do_simulate(text)
            elif choice == "2":
                text = self.read_from_file()
                if text.strip():
                    self.do_simulate(text)
            elif choice == "3":
                self.modify_config()
            elif choice == "4":
                print("\n退出菜单")
                break
            else:
                print("无效的选择，请重新输入1-4")

            if choice in ("1", "2"):
                input("\n按回车继续...")


# ── 命令行入口 ──────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="键盘输入模拟器 - 将文本内容模拟手动输入到当前光标位置",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py cli -t "要输入的文本"
  python main.py cli -f 文件路径.txt
  python main.py cli -d 0.05 -c 5
""",
    )
    parser.add_argument("-t", "--text", help="要输入的文本内容")
    parser.add_argument("-f", "--file", help="从文件读取文本内容")
    parser.add_argument("-d", "--delay", type=float, default=0.15, help="每个字符之间的延迟时间（秒）")
    parser.add_argument("-c", "--countdown", type=int, default=3, help="开始输入前的倒计时时间（秒）")
    parser.add_argument("--no-loop", action="store_true", help="只执行一次，不进入循环模式")

    args = parser.parse_args()

    app = CLIApp()
    app.sim.config["delay"] = max(0.01, args.delay)
    app.sim.config["countdown"] = max(1, args.countdown)

    print("=== 键盘输入模拟器 ===")
    if not args.no_loop:
        print("程序将自动重复执行，按Ctrl+C退出")
    print(f"设置：倒计时 {args.countdown}秒，延迟 {args.delay:.2f}秒")

    execution_count = 0
    while True:
        try:
            execution_count += 1
            if execution_count > 1:
                print(f"\n=== 开始第 {execution_count} 次执行 ===")

            if args.text:
                app.do_simulate(args.text)
            elif args.file:
                try:
                    text, _ = app.sim.read_file(args.file)
                    if text.strip():
                        app.do_simulate(text)
                    else:
                        print("文件内容为空")
                except FileNotFoundError:
                    print(f"找不到文件: '{args.file}'")
                    txt_files = glob.glob("*.txt")
                    if txt_files:
                        print("\n当前目录下可用的文本文件：")
                        for f in txt_files:
                            print(f"  - {f}")
                except Exception as e:
                    print(f"读取文件时发生错误: {e}")
            else:
                app.run()

            if args.no_loop:
                break

            wait_time = 2
            print(f"\n下一轮将在{wait_time}秒后开始...")
            time.sleep(wait_time)

        except KeyboardInterrupt:
            print("\n程序已手动停止")
            break
        except Exception as e:
            print(f"发生错误: {e}")
            time.sleep(2)
            print("-" * 50)


if __name__ == "__main__":
    main()
