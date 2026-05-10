"""键盘输入模拟 - 共享核心引擎"""

import time
import os
import json
import threading
from pynput.keyboard import Controller, Key


class KeyboardSimulator:
    """键盘输入模拟器核心引擎，提供文本分析、输入模拟和配置管理"""

    def __init__(self, config_path="config.json"):
        self.config_path = config_path
        self.config = self._default_config()
        self.keyboard = Controller()

    # ── 配置管理 ──────────────────────────────────────────

    @staticmethod
    def _default_config():
        return {
            "theme": "light",
            "auto_save": True,
            "delay": 0.01,
            "countdown": 3,
            "en_delay": 0.05,
            "cn_delay": 0.15,
            "line_delay": 0.3,
            "batch_delay": 0.1,
            "sleep_interval": 100,
            "sleep_duration": 0.2,
            "recent_files": [],
            "chunk_size": 50,
            "max_retry": 3,
            "retry_delay": 0.1,
            "batch_update_interval": 10,
            "enable_progress_batch": True,
            "error_tolerance": 0.05,
            "enable_unicode_optimization": True,
            "max_file_size": 50000,
        }

    def load_config(self):
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                self.config.update(saved)
            # 补全缺失的默认值
            for k, v in self._default_config().items():
                if k not in self.config:
                    self.config[k] = v
            return self.config
        except Exception as e:
            print(f"加载配置失败: {e}")
            return self.config

    def save_config(self):
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置失败: {e}")

    # ── 文本分析 ──────────────────────────────────────────

    @staticmethod
    def contains_non_ascii(text):
        """检查文本是否包含非ASCII字符"""
        return any(ord(c) >= 128 for c in text)

    def analyze_text(self, text):
        """分析文本并返回统计信息"""
        total = len(text)
        ascii_count = sum(1 for c in text if ord(c) < 128)
        non_ascii_count = total - ascii_count
        line_count = text.count("\n") + 1
        word_count = len(text.split())

        # 按字符类型细分
        stats = {"en": 0, "cn": 0, "space": 0, "newline": 0, "other": 0}
        for c in text:
            if c == "\n":
                stats["newline"] += 1
            elif c == " ":
                stats["space"] += 1
            elif ord(c) < 128:
                stats["en"] += 1
            else:
                stats["cn"] += 1

        return {
            "total_chars": total,
            "ascii_chars": ascii_count,
            "non_ascii_chars": non_ascii_count,
            "line_count": line_count,
            "word_count": word_count,
            "stats": stats,
        }

    def suggest_mode(self, text):
        """根据文本内容建议输入模式，返回 "fast" 或 "ime" """
        if self.contains_non_ascii(text):
            return "ime"
        return "fast"

    def estimate_time(self, text):
        """估算输入文本所需时间（秒）"""
        total = 0.0
        for c in text:
            if c == "\n":
                total += self.config["line_delay"]
            elif ord(c) < 128:
                total += self.config["en_delay"]
            else:
                total += self.config["cn_delay"]
        chunk_count = max(len(text) // self.config["chunk_size"], 1)
        total += chunk_count * self.config["batch_delay"]
        return total

    # ── 文件读取 ──────────────────────────────────────────

    def read_file(self, file_path):
        """读取文件内容，自动尝试多种编码"""
        encodings = ["utf-8", "gbk", "gb2312", "utf-16", "latin-1"]
        for enc in encodings:
            try:
                with open(file_path, "r", encoding=enc) as f:
                    return f.read(), enc
            except UnicodeDecodeError:
                continue
        raise ValueError(f"无法以支持的编码格式打开文件: {file_path}")

    # ── 输入模拟 ──────────────────────────────────────────

    def fast_type_ascii(self, text, delay=0.02, progress_callback=None, cancel_event=None):
        """快速输入ASCII字符，忽略非ASCII字符"""
        import pyautogui

        ascii_text = "".join(c for c in text if ord(c) < 128)
        skipped = len(text) - len(ascii_text)
        if skipped > 0:
            print(f"已忽略 {skipped} 个非ASCII字符")

        chunk_size = 150
        try:
            for i in range(0, len(ascii_text), chunk_size):
                if cancel_event and cancel_event.is_set():
                    return False

                chunk = ascii_text[i : i + chunk_size]
                if "\n" in chunk:
                    lines = chunk.split("\n")
                    for j, line in enumerate(lines):
                        if line:
                            pyautogui.write(line, interval=delay)
                            time.sleep(delay * 2)
                        if j < len(lines) - 1:
                            pyautogui.press("enter")
                            time.sleep(0.2)
                else:
                    pyautogui.write(chunk, interval=delay)
                    time.sleep(delay * 5)

                if progress_callback:
                    progress = min(i + chunk_size, len(ascii_text))
                    progress_callback(progress, len(ascii_text))
            return True
        except Exception as e:
            print(f"快速模式输入出错: {e}")
            return False

    def ime_type_unicode(
        self,
        text,
        progress_callback=None,
        cancel_event=None,
    ):
        """使用输入法模式输入Unicode文本（支持中文等非ASCII字符）"""
        cfg = self.config
        time.sleep(0.5)

        success_count = 0
        fail_count = 0
        total = len(text)
        chunk_size = cfg["chunk_size"]

        for chunk_start in range(0, total, chunk_size):
            if cancel_event and cancel_event.is_set():
                return False

            chunk_end = min(chunk_start + chunk_size, total)
            for i in range(chunk_start, chunk_end):
                if cancel_event and cancel_event.is_set():
                    return False

                char = text[i]

                # 进度回调
                if progress_callback and (
                    i % cfg.get("batch_update_interval", 10) == 0 or i == total - 1
                ):
                    progress_callback(i + 1, total)

                try:
                    if char == "\n":
                        self.keyboard.press(Key.enter)
                        self.keyboard.release(Key.enter)
                    elif char == " ":
                        self.keyboard.press(Key.space)
                        self.keyboard.release(Key.space)
                    else:
                        self.keyboard.type(char)
                    success_count += 1
                except Exception as e:
                    fail_count += 1
                    # 重试机制
                    if fail_count <= cfg.get("max_retry", 3):
                        time.sleep(cfg.get("retry_delay", 0.1))
                        try:
                            self.keyboard.type(char)
                            success_count += 1
                            fail_count -= 1
                        except Exception:
                            pass

                # 根据字符类型延迟
                if char == "\n":
                    time.sleep(cfg["line_delay"])
                elif ord(char) < 128:
                    time.sleep(cfg["en_delay"])
                else:
                    time.sleep(cfg["cn_delay"])

            # 块间休息
            if chunk_end < total:
                time.sleep(cfg["batch_delay"])

        success_rate = (success_count / total * 100) if total > 0 else 0
        error_tolerance = cfg.get("error_tolerance", 0.05)
        return success_rate > (100 - error_tolerance * 100)

    def simulate_typing(
        self,
        text,
        progress_callback=None,
        status_callback=None,
        cancel_event=None,
    ):
        """统一输入入口，自动选择输入模式并执行模拟输入"""
        mode = self.suggest_mode(text)

        if status_callback:
            status_callback("开始输入...")

        if mode == "fast":
            return self.fast_type_ascii(
                text,
                delay=self.config["delay"],
                progress_callback=progress_callback,
                cancel_event=cancel_event,
            )
        else:
            return self.ime_type_unicode(
                text,
                progress_callback=progress_callback,
                cancel_event=cancel_event,
            )

    def countdown(self, seconds, status_callback=None, cancel_event=None):
        """倒计时，支持状态回调和取消"""
        for i in range(seconds, 0, -1):
            if cancel_event and cancel_event.is_set():
                return False
            if status_callback:
                status_callback(f"准备开始... {i}秒")
            time.sleep(1)
        return True
