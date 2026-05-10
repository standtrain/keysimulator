"""键盘输入模拟器 - 图形界面"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import os
import json
import time
import threading
import logging

from src.core import KeyboardSimulator


class InputSimulatorApp:
    """键盘输入模拟器 GUI 主应用"""

    def __init__(self, root):
        self.root = root
        self.root.title("键盘输入模拟器 v2.2.0")
        self.root.geometry("700x700")
        self.root.minsize(600, 600)

        # 核心引擎
        self.sim = KeyboardSimulator()

        # 线程控制
        self.cancel_event = threading.Event()
        self.input_thread = None
        self.is_inputting = False
        self.stop_event = threading.Event()

        # 当前文件路径
        self.current_file_path = None
        self.max_recent_files = 5

        # 加载配置
        self.sim.load_config()

        # 初始化日志
        self.setup_logging()

        # 字体设置
        self.font = ("Microsoft YaHei UI", 10)
        self.monospace_font = ("Consolas", 10)
        self.header_font = ("Microsoft YaHei UI", 12, "bold")

        # 主题变量初始化（必须在 setup_theme 之前）
        self.bg_color = "#F0F0F0"
        self.fg_color = "#000000"
        self.frame_bg = "#FFFFFF"
        self.button_bg = "#E1E1E1"
        self.button_fg = "#000000"
        self.button_hover = "#D0D0D0"
        self.text_bg = "#FFFFFF"
        self.text_fg = "#000000"
        self.border_color = "#CCCCCC"
        self.highlight_color = "#0078D7"
        self.status_bg = "#E5E5E5"
        self.menu_bg = "#F5F5F5"
        self.menu_fg = "#000000"
        self.menu_selected = "#0078D7"

        # 设置主题
        self.setup_theme()

        # Tkinter 变量初始化
        cfg = self.sim.config
        self.last_text = ""
        self.delay_var = tk.StringVar(value=str(cfg["delay"]))
        self.countdown_var = tk.StringVar(value=str(cfg["countdown"]))
        self.en_delay_var = tk.StringVar(value=str(cfg["en_delay"]))
        self.cn_delay_var = tk.StringVar(value=str(cfg["cn_delay"]))
        self.line_delay_var = tk.StringVar(value=str(cfg["line_delay"]))
        self.batch_delay_var = tk.StringVar(value=str(cfg["batch_delay"]))
        self.sleep_interval_var = tk.StringVar(value=str(cfg["sleep_interval"]))
        self.sleep_duration_var = tk.StringVar(value=str(cfg["sleep_duration"]))
        self.theme_var = tk.StringVar(value=cfg["theme"])
        self.auto_save_var = tk.BooleanVar(value=cfg["auto_save"])

        # 创建界面
        self.create_menu_bar()
        self.create_widgets()
        self.bind_events()

    # ── 日志 ──────────────────────────────────────────────

    def setup_logging(self):
        try:
            log_dir = os.path.join(os.path.dirname(__file__), "logs")
            os.makedirs(log_dir, exist_ok=True)
            logging.basicConfig(
                level=logging.INFO,
                format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                handlers=[
                    logging.FileHandler(
                        os.path.join(log_dir, "input_simulator.log"), encoding="utf-8"
                    ),
                    logging.StreamHandler(),
                ],
            )
            self.logger = logging.getLogger(__name__)
            self.logger.info("日志系统初始化完成")
        except Exception as e:
            print(f"日志初始化失败: {e}")

    # ── 主题 ──────────────────────────────────────────────

    def setup_theme(self):
        self.style = ttk.Style()

        if self.sim.config["theme"] == "dark":
            self.bg_color = "#1E1E1E"
            self.fg_color = "#FFFFFF"
            self.frame_bg = "#252526"
            self.button_bg = "#3C3C3C"
            self.button_fg = "#FFFFFF"
            self.button_hover = "#484848"
            self.text_bg = "#1E1E1E"
            self.text_fg = "#FFFFFF"
            self.border_color = "#555555"
            self.highlight_color = "#0078D7"
            self.status_bg = "#252526"
            self.menu_bg = "#252526"
            self.menu_fg = "#CCCCCC"
            self.menu_selected = "#0078D7"
        else:
            self.bg_color = "#F0F0F0"
            self.fg_color = "#000000"
            self.frame_bg = "#FFFFFF"
            self.button_bg = "#E1E1E1"
            self.button_fg = "#000000"
            self.button_hover = "#D0D0D0"
            self.text_bg = "#FFFFFF"
            self.text_fg = "#000000"
            self.border_color = "#CCCCCC"
            self.highlight_color = "#0078D7"
            self.status_bg = "#E5E5E5"
            self.menu_bg = "#F5F5F5"
            self.menu_fg = "#000000"
            self.menu_selected = "#0078D7"

        self.apply_styles()

    def apply_styles(self):
        self.style.configure(
            ".", background=self.frame_bg, foreground=self.fg_color, font=self.font
        )
        self.style.configure("TFrame", background=self.frame_bg)
        self.style.configure(
            "TLabel", background=self.frame_bg, foreground=self.fg_color, font=self.font
        )
        self.style.configure(
            "Header.TLabel", font=self.header_font, foreground=self.highlight_color
        )
        self.style.configure(
            "TButton",
            background=self.button_bg,
            foreground=self.button_fg,
            font=self.font,
            padding=6,
        )
        self.style.map(
            "TButton",
            background=[("active", self.button_hover)],
            foreground=[("active", self.button_fg)],
        )
        self.style.configure(
            "Primary.TButton",
            background=self.highlight_color,
            foreground="white",
            font=self.font,
            padding=6,
        )
        self.style.map(
            "Primary.TButton",
            background=[("active", self.button_hover)],
            foreground=[("active", "white")],
        )
        self.style.configure(
            "TRadiobutton",
            background=self.frame_bg,
            foreground=self.fg_color,
            font=self.font,
        )
        self.style.configure(
            "TCheckbutton",
            background=self.frame_bg,
            foreground=self.fg_color,
            font=self.font,
        )
        self.style.configure(
            "TEntry",
            background=self.text_bg,
            foreground=self.text_fg,
            font=self.font,
            padding=3,
        )
        self.style.configure(
            "TProgressbar",
            background=self.highlight_color,
            troughcolor=self.button_bg,
            bordercolor=self.border_color,
        )
        self.style.configure(
            "TLabelframe",
            background=self.frame_bg,
            foreground=self.fg_color,
            bordercolor=self.border_color,
        )
        self.style.configure(
            "TLabelframe.Label",
            background=self.frame_bg,
            foreground=self.fg_color,
            font=self.header_font,
        )
        self.root.configure(bg=self.bg_color)

    # ── 消息框 ────────────────────────────────────────────

    def show_message(self, title, message, message_type="info"):
        formatted = message.strip()
        if self.logger:
            self.logger.info(f"显示消息框: {title} - {message}")
        if message_type == "info":
            return messagebox.showinfo(title, formatted)
        elif message_type == "warning":
            return messagebox.showwarning(title, formatted)
        elif message_type == "error":
            return messagebox.showerror(title, formatted)
        elif message_type == "yesno":
            return messagebox.askyesno(title, formatted)
        elif message_type == "okcancel":
            return messagebox.askokcancel(title, formatted)
        else:
            return messagebox.showinfo(title, formatted)

    # ── 菜单栏 ────────────────────────────────────────────

    def create_menu_bar(self):
        menubar = tk.Menu(
            self.root,
            bg=self.menu_bg,
            fg=self.menu_fg,
            activebackground=self.menu_selected,
            activeforeground="white",
            relief=tk.FLAT,
        )

        # 文件菜单
        file_menu = tk.Menu(
            menubar,
            tearoff=0,
            bg=self.menu_bg,
            fg=self.menu_fg,
            activebackground=self.menu_selected,
            activeforeground="white",
        )
        file_menu.add_command(label="新建", command=self.new_text, accelerator="Ctrl+N")
        file_menu.add_command(label="打开", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="保存", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="恢复上次输入", command=self.restore_last_input_prompt)

        file_menu.add_separator()
        recent_files = self.sim.config.get("recent_files", [])[: self.max_recent_files]
        if recent_files:
            for i, fp in enumerate(recent_files, 1):
                filename = os.path.basename(fp)
                file_menu.add_command(
                    label=f"{i}. {filename}",
                    command=lambda path=fp: self.open_file_by_path(path),
                )
        else:
            file_menu.add_command(label="无最近文件", state=tk.DISABLED)

        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.on_closing, accelerator="Alt+F4")
        menubar.add_cascade(label="文件", menu=file_menu)

        # 编辑菜单
        edit_menu = tk.Menu(
            menubar,
            tearoff=0,
            bg=self.menu_bg,
            fg=self.menu_fg,
            activebackground=self.menu_selected,
            activeforeground="white",
        )
        edit_menu.add_command(label="清空", command=self.clear_text, accelerator="Ctrl+X")
        edit_menu.add_command(
            label="全选",
            command=lambda: self.text_input.tag_add(tk.SEL, "1.0", tk.END),
            accelerator="Ctrl+A",
        )
        edit_menu.add_separator()
        edit_menu.add_command(
            label="复制",
            command=lambda: self.text_input.event_generate("<<Copy>>"),
            accelerator="Ctrl+C",
        )
        edit_menu.add_command(
            label="粘贴",
            command=lambda: self.text_input.event_generate("<<Paste>>"),
            accelerator="Ctrl+V",
        )
        edit_menu.add_command(
            label="剪切",
            command=lambda: self.text_input.event_generate("<<Cut>>"),
            accelerator="Ctrl+X",
        )
        menubar.add_cascade(label="编辑", menu=edit_menu)

        # 操作菜单
        action_menu = tk.Menu(
            menubar,
            tearoff=0,
            bg=self.menu_bg,
            fg=self.menu_fg,
            activebackground=self.menu_selected,
            activeforeground="white",
        )
        action_menu.add_command(label="开始输入", command=self.start_input, accelerator="F5")
        action_menu.add_command(label="停止输入", command=self.stop_input, accelerator="ESC")
        action_menu.add_separator()
        action_menu.add_command(
            label="分析文本", command=self.analyze_current_text, accelerator="Ctrl+Shift+A"
        )
        menubar.add_cascade(label="操作", menu=action_menu)

        # 设置菜单
        settings_menu = tk.Menu(
            menubar,
            tearoff=0,
            bg=self.menu_bg,
            fg=self.menu_fg,
            activebackground=self.menu_selected,
            activeforeground="white",
        )
        theme_menu = tk.Menu(
            settings_menu,
            tearoff=0,
            bg=self.menu_bg,
            fg=self.menu_fg,
            activebackground=self.menu_selected,
            activeforeground="white",
        )
        theme_menu.add_radiobutton(
            label="浅色主题", variable=self.theme_var, value="light", command=self.toggle_theme
        )
        theme_menu.add_radiobutton(
            label="深色主题", variable=self.theme_var, value="dark", command=self.toggle_theme
        )
        settings_menu.add_cascade(label="主题", menu=theme_menu)
        settings_menu.add_checkbutton(
            label="自动保存", variable=self.auto_save_var, command=self.toggle_auto_save
        )
        settings_menu.add_separator()
        settings_menu.add_command(label="输入设置", command=self.show_input_settings_dialog)
        menubar.add_cascade(label="设置", menu=settings_menu)

        # 帮助菜单
        help_menu = tk.Menu(
            menubar,
            tearoff=0,
            bg=self.menu_bg,
            fg=self.menu_fg,
            activebackground=self.menu_selected,
            activeforeground="white",
        )
        help_menu.add_command(label="使用帮助", command=self.show_help)
        help_menu.add_command(label="关于", command=self.show_about)
        menubar.add_cascade(label="帮助", menu=help_menu)

        self.root.config(menu=menubar)

    # ── 界面组件 ──────────────────────────────────────────

    def create_widgets(self):
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        text_frame = ttk.Frame(main_container, padding=1, relief=tk.SUNKEN, borderwidth=1)
        text_frame.pack(fill=tk.BOTH, expand=True)

        self.text_input = scrolledtext.ScrolledText(
            text_frame,
            font=self.monospace_font,
            wrap=tk.WORD,
            undo=True,
            maxundo=-1,
            relief=tk.FLAT,
        )
        self.text_input.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        self.text_input.configure(bg=self.text_bg, fg=self.text_fg)

        # 底部信息区域
        bottom_frame = ttk.Frame(main_container)
        bottom_frame.pack(fill=tk.X, pady=(10, 0))

        # 进度条
        progress_container = ttk.Frame(bottom_frame, padding=5)
        progress_container.pack(fill=tk.X)
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            progress_container, variable=self.progress_var, length=0, mode="determinate"
        )
        self.progress_bar.pack(fill=tk.X)

        # 状态栏
        status_frame = ttk.Frame(self.root, relief=tk.SUNKEN, padding=(8, 5))
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)

        self.status_var = tk.StringVar(value="就绪")
        status_label = ttk.Label(
            status_frame,
            textvariable=self.status_var,
            anchor=tk.W,
            font=(self.font[0], self.font[1] - 1),
        )
        status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.char_count_var = tk.StringVar(value="字符数: 0")
        char_count_label = ttk.Label(
            status_frame,
            textvariable=self.char_count_var,
            anchor=tk.E,
            font=(self.font[0], self.font[1] - 1),
        )
        char_count_label.pack(side=tk.RIGHT, padx=5)

        shortcuts_var = tk.StringVar(value="Ctrl+N/Ctrl+O/Ctrl+S/F5开始")
        shortcuts_label = ttk.Label(
            status_frame,
            textvariable=shortcuts_var,
            anchor=tk.CENTER,
            font=(self.font[0], self.font[1] - 1),
        )
        shortcuts_label.pack(side=tk.RIGHT, padx=5)

    # ── 事件绑定 ──────────────────────────────────────────

    def bind_events(self):
        self.root.bind("<F5>", lambda event: self.start_input())
        self.root.bind("<Control-o>", lambda event: self.open_file())
        self.root.bind("<Control-s>", lambda event: self.save_file())
        self.root.bind("<Control-n>", lambda event: self.new_text())
        self.root.bind("<Control-x>", lambda event: self.clear_text())
        self.root.bind(
            "<Control-a>",
            lambda event: self.text_input.tag_add(tk.SEL, "1.0", tk.END),
        )
        self.root.bind("<Control-Shift-A>", lambda event: self.analyze_current_text())
        self.text_input.bind("<KeyRelease>", self.update_char_count)
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def update_char_count(self, event=None):
        text = self.text_input.get(1.0, tk.END).strip()
        char_count = len(text)
        self.char_count_var.set(f"字符数: {char_count}")

        if self.sim.config["auto_save"] and text != self.last_text:
            self.last_text = text
            try:
                with open("last_input.txt", "w", encoding="utf-8") as f:
                    f.write(text)
            except Exception as e:
                print(f"自动保存失败: {e}")

    # ── 文件操作 ──────────────────────────────────────────

    def new_text(self):
        current_text = self.text_input.get(1.0, tk.END).strip()
        if current_text and not self.show_message("确认", "当前有未保存的内容，确定要新建吗？", "yesno"):
            return
        self.text_input.delete(1.0, tk.END)
        self.status_var.set("已新建空白文档")
        self.update_char_count()
        self.current_file_path = None
        self.root.title("键盘输入模拟器 v2.2.0")

    def add_to_recent_files(self, file_path):
        recent = self.sim.config.setdefault("recent_files", [])
        if file_path in recent:
            recent.remove(file_path)
        recent.insert(0, file_path)
        if len(recent) > self.max_recent_files:
            self.sim.config["recent_files"] = recent[: self.max_recent_files]
        self.sim.save_config()

    def open_file_by_path(self, file_path):
        current_text = self.text_input.get(1.0, tk.END).strip()
        if current_text and not self.show_message("确认", "当前有未保存的内容，确定要打开新文件吗？", "yesno"):
            return
        self._load_file_content(file_path)

    def open_file(self):
        current_text = self.text_input.get(1.0, tk.END).strip()
        if current_text and not self.show_message("确认", "当前有未保存的内容，确定要打开新文件吗？", "yesno"):
            return

        file_types = [
            ("所有支持的文件", "*.txt;*.py;*.java;*.c;*.cpp;*.h;*.hpp;*.js;*.html;*.css;*.json;*.xml;*.md;*.csv;*.log"),
            ("文本文件", "*.txt;*.log"),
            ("Python文件", "*.py"),
            ("Java文件", "*.java"),
            ("C/C++文件", "*.c;*.cpp;*.h;*.hpp"),
            ("JavaScript文件", "*.js"),
            ("HTML/CSS文件", "*.html;*.css"),
            ("JSON/XML文件", "*.json;*.xml"),
            ("Markdown文件", "*.md"),
            ("CSV文件", "*.csv"),
            ("所有文件", "*.*"),
        ]

        file_path = filedialog.askopenfilename(title="选择文件", filetypes=file_types)
        if file_path:
            self._load_file_content(file_path)
            self.root.title(f"键盘输入模拟器 v2.2.0 - {os.path.basename(file_path)}")
            self.add_to_recent_files(file_path)
            self.update_menubar_recent_files()

    def _load_file_content(self, file_path):
        try:
            text, enc = self.sim.read_file(file_path)
            self.text_input.delete(1.0, tk.END)
            self.text_input.insert(tk.END, text)
            self.current_file_path = file_path

            encoding_info = f" (使用{enc}编码)" if enc != "utf-8" else ""
            self.status_var.set(
                f"已加载文件: {os.path.basename(file_path)}{encoding_info} ({len(text)}字符)"
            )
            self.update_char_count()
            self.analyze_current_text()
            self.last_text = text
        except Exception as e:
            self.show_message("打开失败", f"无法打开文件: {file_path}\n{str(e)}", "error")
            self.status_var.set("文件打开失败")

    def update_menubar_recent_files(self):
        try:
            self.root.configure(menu=None)
            self.create_menu_bar()
        except Exception as e:
            print(f"更新菜单栏失败: {e}")

    def save_file(self):
        text = self.text_input.get(1.0, tk.END).strip()
        if not text:
            self.show_message("警告", "没有内容可以保存", "warning")
            return

        if self.current_file_path and os.path.exists(self.current_file_path):
            if self.show_message("保存", f"是否保存到当前文件？\n{self.current_file_path}", "yesno"):
                file_path = self.current_file_path
            else:
                file_path = filedialog.asksaveasfilename(
                    title="保存文本文件",
                    filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
                    initialfile=os.path.basename(self.current_file_path),
                    defaultextension=".txt",
                )
        else:
            file_path = filedialog.asksaveasfilename(
                title="保存文本文件",
                filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
                defaultextension=".txt",
            )

        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(text)
                self.current_file_path = file_path
                filename = os.path.basename(file_path)
                self.root.title(f"键盘输入模拟器 v2.2.0 - {filename}")
                self.status_var.set(f"已保存到: {filename}")
                self.show_message("成功", "文件保存成功！", "info")
                self.add_to_recent_files(file_path)
                self.update_menubar_recent_files()
            except Exception as e:
                self.show_message("错误", f"保存文件失败: {str(e)}", "error")

    def clear_text(self):
        if self.show_message("确认", "确定要清空所有文本吗?", "yesno"):
            self.text_input.delete(1.0, tk.END)
            self.status_var.set("文本已清空")
            self.update_char_count()
            self.last_text = ""

    def restore_last_input_prompt(self):
        try:
            last_input_file = "last_input.txt"
            if os.path.exists(last_input_file):
                file_size = os.path.getsize(last_input_file)
                if file_size > 1024 * 1024:
                    if self.logger:
                        self.logger.warning(f"上次输入文件过大: {file_size}字节")
                    return

                with open(last_input_file, "r", encoding="utf-8") as f:
                    last_text = f.read().strip()

                if last_text:
                    def restore_text():
                        if self.show_message("恢复文本", "检测到上次未保存的文本，是否恢复？", "yesno"):
                            self.text_input.delete(1.0, tk.END)
                            self.text_input.insert(tk.END, last_text)
                            self.last_text = last_text
                            self.update_char_count()
                            self.status_var.set("已恢复上次输入的内容")
                            self.root.title("键盘输入模拟器 v2.2.0 - [上次输入]")

                    self.root.after(100, restore_text)
        except Exception as e:
            if self.logger:
                self.logger.error(f"恢复上次输入失败: {e}")

    # ── 文本分析 ──────────────────────────────────────────

    def analyze_current_text(self):
        text = self.text_input.get(1.0, tk.END).strip()
        if not text:
            self.show_message("提示", "没有文本可以分析", "info")
            return

        analysis = self.sim.analyze_text(text)
        result = (
            f"文本分析结果:\n\n"
            f"总字符数: {analysis['total_chars']}\n"
            f"ASCII字符: {analysis['ascii_chars']}\n"
            f"非ASCII字符: {analysis['non_ascii_chars']}\n"
            f"行数: {analysis['line_count']}\n"
            f"单词数: {analysis['word_count']}\n\n"
            f"使用输入法模式进行输入"
        )
        self.show_message("文本分析", result, "info")

    # ── 设置操作 ──────────────────────────────────────────

    def toggle_theme(self):
        new_theme = self.theme_var.get()
        if new_theme != self.sim.config["theme"]:
            self.sim.config["theme"] = new_theme
            self.setup_theme()
            self.sim.save_config()
            self.status_var.set(f"已切换到{new_theme}主题")

    def toggle_auto_save(self):
        self.sim.config["auto_save"] = self.auto_save_var.get()
        self.sim.save_config()
        status = "已开启" if self.sim.config["auto_save"] else "已关闭"
        self.status_var.set(f"自动保存功能{status}")

    def stop_input(self):
        if self.stop_event:
            self.stop_event.set()
            self.status_var.set("输入已停止")
        elif not self.is_inputting:
            self.status_var.set("没有正在进行的输入操作")

    def update_config(self):
        """从界面读取配置并更新到核心引擎"""
        cfg = self.sim.config
        try:
            cfg["delay"] = max(0.01, min(float(self.delay_var.get()), 2.0))
            cfg["countdown"] = max(1, min(int(self.countdown_var.get()), 15))
            cfg["en_delay"] = max(0.01, min(float(self.en_delay_var.get()), 2.0))
            cfg["cn_delay"] = max(0.01, min(float(self.cn_delay_var.get()), 2.0))
            cfg["line_delay"] = max(0.1, min(float(self.line_delay_var.get()), 5.0))
            cfg["batch_delay"] = max(0.1, min(float(self.batch_delay_var.get()), 5.0))
            cfg["sleep_interval"] = max(10, min(int(self.sleep_interval_var.get()), 500))
            cfg["sleep_duration"] = max(0.1, min(float(self.sleep_duration_var.get()), 5.0))
            self.sim.save_config()
            return True
        except ValueError:
            self.show_message("错误", "无效的配置值，请输入数字", "error")
            return False

    def show_input_settings_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("输入设置")
        dialog.geometry("450x750")
        dialog.resizable(False, True)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.bg_color)

        content = ttk.Frame(dialog, padding=20)
        content.pack(fill=tk.BOTH, expand=True)

        params_frame = ttk.LabelFrame(content, text="输入参数")
        params_frame.pack(fill=tk.X, pady=(0, 20), padx=10)

        form_frame = ttk.Frame(params_frame, padding=15)
        form_frame.pack(fill=tk.X)

        # 参数行配置
        fields = [
            ("基本延迟 (秒):", self.delay_var, "0.01-2.0"),
            ("倒计时 (秒):", self.countdown_var, "1-15"),
            ("英文字符延迟 (秒):", self.en_delay_var, "0.01-2.0"),
            ("中文字符延迟 (秒):", self.cn_delay_var, "0.01-2.0"),
            ("换行延迟 (秒):", self.line_delay_var, "0.1-5.0"),
            ("批量处理延迟 (秒):", self.batch_delay_var, "0.1-5.0"),
            ("休息间隔 (字符):", self.sleep_interval_var, "10-500"),
            ("休息时长 (秒):", self.sleep_duration_var, "0.1-5.0"),
        ]

        for label_text, var, hint in fields:
            frame = ttk.Frame(form_frame)
            frame.pack(fill=tk.X, pady=8)
            ttk.Label(frame, text=label_text, width=18, anchor=tk.W).pack(side=tk.LEFT, padx=(0, 10))
            ttk.Entry(frame, textvariable=var, width=15, font=self.monospace_font).pack(
                side=tk.LEFT, padx=5
            )
            ttk.Label(frame, text=f"({hint})", font=(self.font[0], self.font[1] - 1)).pack(
                side=tk.LEFT, padx=5
            )

        # 说明
        info_frame = ttk.Frame(content, padding=15)
        info_frame.pack(fill=tk.X, pady=(0, 20), padx=10)
        ttk.Label(
            info_frame,
            text="提示：调整延迟时间可以平衡输入速度和系统资源占用。\n较高的延迟可以避免系统资源占用过高。",
            wraplength=380,
            justify=tk.LEFT,
        ).pack(fill=tk.X)

        # 按钮
        btn_frame = ttk.Frame(dialog, padding=15)
        btn_frame.pack(fill=tk.X, side=tk.BOTTOM)
        ttk.Button(
            btn_frame,
            text="保存",
            command=lambda: [self.update_config(), dialog.destroy()],
            style="Primary.TButton",
        ).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="取消", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)

    # ── 输入模拟 ──────────────────────────────────────────

    def start_input(self):
        text = self.text_input.get(1.0, tk.END).strip()
        if not text:
            self.show_message("警告", "请输入或加载要模拟输入的文本", "warning")
            return
        if self.is_inputting:
            self.show_message("提示", "已有输入任务在进行中，请等待完成或点击停止", "info")
            return
        if not self.update_config():
            return
        if len(text) > self.sim.config["max_file_size"]:
            self.show_message(
                "警告", f"文本过长（{len(text)}字符），建议分批处理", "warning"
            )
            return

        estimated = self.sim.estimate_time(text)
        preview = (
            f"输入预览:\n\n"
            f"文本长度: {len(text)}字符\n"
            f"预计耗时: ~{estimated:.1f}秒\n"
            f"基本延迟: {self.delay_var.get()}秒\n"
            f"英文字符延迟: {self.en_delay_var.get()}秒\n"
            f"中文字符延迟: {self.cn_delay_var.get()}秒\n"
            f"换行延迟: {self.line_delay_var.get()}秒\n"
            f"批量处理延迟: {self.batch_delay_var.get()}秒\n"
            f"倒计时: {self.countdown_var.get()}秒\n"
            f"块大小: {self.sim.config['chunk_size']}字符"
        )

        if not self.show_message("确认开始", preview, "okcancel"):
            return

        self.cancel_event.clear()
        self.input_thread = threading.Thread(
            target=self._simulate_typing_thread, args=(text,), daemon=True
        )
        self.input_thread.start()

    def _simulate_typing_thread(self, text):
        """输入模拟线程"""
        try:
            self.stop_event.clear()
            self.is_inputting = True

            if self.logger:
                self.logger.info(f"开始输入模拟，文本长度: {len(text)}字符")

            # 倒计时
            countdown = self.sim.config["countdown"]
            for i in range(countdown, 0, -1):
                if self.stop_event.is_set() or self.cancel_event.is_set():
                    self.status_var.set("输入已取消")
                    return
                self.status_var.set(f"准备开始... {i}秒")
                time.sleep(1)

            self.status_var.set("开始输入...")

            # 进度回调
            def progress_callback(current, total):
                pct = int((current / total) * 100)
                self.root.after(0, lambda: self.progress_var.set(pct))
                self.root.after(0, lambda: self.status_var.set(f"输入中... {pct}%"))

            success = self.sim.ime_type_unicode(
                text,
                progress_callback=progress_callback,
                cancel_event=self.stop_event,
            )

            if success:
                self.status_var.set("输入完成！")
                self.root.after(0, lambda: self.show_message("完成", "文本输入已成功完成！", "info"))
            else:
                self.status_var.set("输入过程中遇到问题")
                self.root.after(
                    0,
                    lambda: self.show_message("警告", "输入过程中可能有部分字符未成功输入！", "warning"),
                )
        except Exception as e:
            self.status_var.set(f"发生错误: {str(e)}")
            if self.logger:
                self.logger.error(f"输入模拟发生错误: {e}")
            self.root.after(0, lambda: self.show_message("错误", f"发生错误: {str(e)}", "error"))
        finally:
            self.root.after(0, lambda: self.progress_var.set(0))
            self.is_inputting = False

    # ── 帮助与关于 ────────────────────────────────────────

    def show_help(self):
        help_text = (
            "键盘输入模拟器使用帮助\n\n"
            "功能说明：\n"
            "1. 新建：创建新的空白文档\n"
            "2. 打开：打开现有文件，支持多种编程语言格式\n"
            "3. 最近文件：在文件菜单中快速访问最近打开的文件\n"
            "4. 保存：将当前文本保存为文件\n"
            "5. 清空：清空当前编辑区域的文本\n"
            "6. 分析：分析文本并提供输入模式建议\n"
            "7. 开始输入：开始模拟键盘输入\n"
            "8. 主题：切换明暗主题\n"
            "9. 自动保存：自动保存上次输入的文本\n\n"
            "快捷键说明：\n"
            "Ctrl+N: 新建文档\n"
            "Ctrl+O: 打开文件\n"
            "Ctrl+S: 保存文件\n"
            "Ctrl+X: 清空文本\n"
            "Ctrl+A: 全选文本\n"
            "F5: 开始输入\n\n"
            "提示：可以在设置中调整字符延迟、换行延迟、休息间隔和休息时长等参数。"
        )
        self.show_message("使用帮助", help_text, "info")

    def show_about(self):
        about_text = (
            "键盘输入模拟器 v2.2.0\n\n"
            "一个简单易用的键盘输入模拟工具，可以帮助您自动输入文本内容。\n\n"
            "支持多种文件格式，包括文本文件、Python、Java、C/C++等程序代码。\n"
            "提供统一的输入法模式，支持所有字符类型，可灵活调整各种延迟参数。\n\n"
            "主要特性：\n"
            "• 智能字符分类和延迟优化\n"
            "• 分块处理和批量更新\n"
            "• 重试机制和错误处理\n"
            "• 性能监控和统计\n"
            "• 命令行交互模式\n"
            "• 异步UI更新\n\n"
            '作者：站着跑的火车\n'
            "目前已使用AI重构，具体实现方式没看（闹麻了）\n"
            "版本：v2.2.0\n"
            "更新日期：2026年5月10日\n"
        )
        self.show_message("关于", about_text, "info")

    def on_closing(self):
        if self.logger:
            self.logger.info("应用程序关闭中...")
        self.sim.save_config()

        if self.sim.config.get("auto_save", True):
            text = self.text_input.get(1.0, tk.END).strip()
            try:
                with open("last_input.txt", "w", encoding="utf-8") as f:
                    f.write(text)
            except Exception as e:
                print(f"关闭时保存失败: {e}")

        self.root.destroy()
