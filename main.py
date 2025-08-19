"""
AI课件处理工具 v4.0 主程序

整合音频处理和字幕处理功能，提供统一的用户界面。
"""

import sys
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from audio_organizer import AudioOrganizer
from subtitle_processor import TimeCalculator, ContentMerger, SRTGenerator
from utils import ConfigManager, FileUtils


class MainApplication:
    """主应用程序类"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("AI课件处理工具 v4.0")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        self.root.minsize(800, 600)
        
        # 初始化配置管理器
        self.config_manager = ConfigManager()
        
        # 创建主界面
        self.create_main_interface()
        
        # 初始化状态
        self.audio_organizer = None
        self.subtitle_processor = None
    
    def create_main_interface(self):
        """创建主界面"""
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(title_frame, text="AI课件处理工具", 
                 font=("Microsoft YaHei", 20, "bold")).pack(side=tk.LEFT)
        ttk.Label(title_frame, text="v4.0", 
                 font=("Microsoft YaHei", 12), foreground="blue").pack(side=tk.LEFT, padx=(10, 0))
        
        # 创建标签页
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # 音频处理标签页
        self.create_audio_tab()
        
        # 字幕处理标签页
        self.create_subtitle_tab()
        
        # 配置标签页
        self.create_config_tab()
        
        # 状态栏
        self.create_status_bar(main_frame)
    
    def create_audio_tab(self):
        """创建音频处理标签页"""
        audio_frame = ttk.Frame(self.notebook)
        self.notebook.add(audio_frame, text="音频处理")
        
        # 说明
        instructions = (
            "音频处理模块 - 支持4种间隔音频类型和智能间隔选择\n"
            "将按照预设规律重新组织音频文件并重命名"
        )
        ttk.Label(audio_frame, text=instructions, 
                 font=("Microsoft YaHei", 10), foreground="blue").pack(pady=10)
        
        # 源文件夹选择
        src_frame = ttk.LabelFrame(audio_frame, text="源文件夹", padding=10)
        src_frame.pack(fill=tk.X, pady=5, padx=10)
        
        self.audio_src_path = tk.StringVar(value=self.config_manager.get_audio_config('source_directory'))
        ttk.Entry(src_frame, textvariable=self.audio_src_path, width=60).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        ttk.Button(src_frame, text="浏览", command=self.select_audio_source).pack(side=tk.RIGHT)
        
        # 目标文件夹
        dst_frame = ttk.LabelFrame(audio_frame, text="目标文件夹", padding=10)
        dst_frame.pack(fill=tk.X, pady=5, padx=10)
        
        self.audio_dst_path = tk.StringVar(value=self.config_manager.get_audio_config('output_directory'))
        ttk.Entry(dst_frame, textvariable=self.audio_dst_path, width=60).pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # 处理模式
        mode_frame = ttk.LabelFrame(audio_frame, text="处理模式", padding=10)
        mode_frame.pack(fill=tk.X, pady=5, padx=10)
        
        self.audio_mode_var = tk.StringVar(value=self.config_manager.get_audio_config('processing_mode'))
        ttk.Radiobutton(mode_frame, text="自动检测最大序号", 
                       variable=self.audio_mode_var, value="auto").pack(anchor=tk.W)
        ttk.Radiobutton(mode_frame, text="处理指定数量文件", 
                       variable=self.audio_mode_var, value="fixed").pack(anchor=tk.W, pady=(5, 0))
        
        self.audio_count_frame = ttk.Frame(mode_frame)
        self.audio_count_frame.pack(fill=tk.X, padx=20, pady=(5, 0))
        ttk.Label(self.audio_count_frame, text="处理数量:").pack(side=tk.LEFT)
        self.audio_count_var = tk.StringVar(value=str(self.config_manager.get_audio_config('default_count')))
        ttk.Entry(self.audio_count_frame, textvariable=self.audio_count_var, width=5).pack(side=tk.LEFT, padx=5)
        
        # 间隔策略配置
        interval_frame = ttk.LabelFrame(audio_frame, text="间隔策略配置", padding=10)
        interval_frame.pack(fill=tk.X, pady=5, padx=10)
        
        interval_strategy = self.config_manager.get_interval_strategy()
        self.interval_vars = {}
        
        for i, (context, default_type) in enumerate(interval_strategy.items()):
            row = i // 2
            col = i % 2
            
            if col == 0:
                frame = ttk.Frame(interval_frame)
                frame.pack(fill=tk.X, pady=2)
            
            context_names = {
                'female_first': '女音频第一次后',
                'male_first': '男音频第一次后',
                'chinese': '中音频后',
                'female_second': '女音频第二次后',
                'male_second': '男音频第二次后'
            }
            
            ttk.Label(frame, text=f"{context_names.get(context, context)}:").pack(side=tk.LEFT)
            
            var = tk.StringVar(value=default_type)
            self.interval_vars[context] = var
            
            combo = ttk.Combobox(frame, textvariable=var, values=['none', 'short', 'medium', 'long'], 
                                width=8, state="readonly")
            # 为无间隔选项添加说明
            if context == 'female_first':
                ttk.Label(frame, text="(无间隔=不添加间隔)", font=("Microsoft YaHei", 8), foreground="gray").pack(side=tk.LEFT, padx=(5, 0))
            combo.pack(side=tk.LEFT, padx=(5, 15))
        
        # 状态区域
        status_frame = ttk.LabelFrame(audio_frame, text="处理日志", padding=10)
        status_frame.pack(fill=tk.BOTH, expand=True, pady=10, padx=10)
        
        self.audio_status_text = tk.Text(status_frame, height=8, state="disabled", wrap=tk.WORD)
        self.audio_status_text.pack(fill=tk.BOTH, expand=True)
        
        # 进度条
        self.audio_progress = ttk.Progressbar(audio_frame, orient=tk.HORIZONTAL, mode='determinate')
        self.audio_progress.pack(fill=tk.X, pady=(5, 0), padx=10)
        
        # 按钮
        btn_frame = ttk.Frame(audio_frame)
        btn_frame.pack(fill=tk.X, pady=(15, 0), padx=10)
        
        self.audio_start_btn = ttk.Button(btn_frame, text="开始处理", command=self.start_audio_processing, width=15)
        self.audio_start_btn.pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(btn_frame, text="验证环境", command=self.validate_audio_environment, width=15).pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(btn_frame, text="保存配置", command=self.save_audio_config, width=15).pack(side=tk.RIGHT, padx=5)
    
    def create_subtitle_tab(self):
        """创建字幕处理标签页"""
        subtitle_frame = ttk.Frame(self.notebook)
        self.notebook.add(subtitle_frame, text="字幕处理")
        
        # 说明
        instructions = (
            "字幕处理模块 - 支持SRT文件解析、时间轴处理和内容合并\n"
            "将生成完整的序号1-173字幕文件"
        )
        ttk.Label(subtitle_frame, text=instructions, 
                 font=("Microsoft YaHei", 10), foreground="blue").pack(pady=10)
        
        # 文件选择区域
        files_frame = ttk.LabelFrame(subtitle_frame, text="文件选择", padding=10)
        files_frame.pack(fill=tk.X, pady=5, padx=10)
        
        # 附时间轴文稿
        base_frame = ttk.Frame(files_frame)
        base_frame.pack(fill=tk.X, pady=2)
        ttk.Label(base_frame, text="附时间轴文稿:", width=15).pack(side=tk.LEFT)
        self.base_srt_path = tk.StringVar(value=self.config_manager.get_subtitle_config('base_srt_file'))
        ttk.Entry(base_frame, textvariable=self.base_srt_path, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 10))
        ttk.Button(base_frame, text="浏览", command=lambda: self.select_file(self.base_srt_path, [("SRT文件", "*.srt")])).pack(side=tk.RIGHT)
        
        # 完整字幕参考
        content_frame = ttk.Frame(files_frame)
        content_frame.pack(fill=tk.X, pady=2)
        ttk.Label(content_frame, text="完整字幕参考:", width=15).pack(side=tk.LEFT)
        self.content_srt_path = tk.StringVar(value=self.config_manager.get_subtitle_config('content_srt_file'))
        ttk.Entry(content_frame, textvariable=self.content_srt_path, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 10))
        ttk.Button(content_frame, text="浏览", command=lambda: self.select_file(self.content_srt_path, [("SRT文件", "*.srt")])).pack(side=tk.RIGHT)
        
        # 整理文稿
        text_frame = ttk.Frame(files_frame)
        text_frame.pack(fill=tk.X, pady=2)
        ttk.Label(text_frame, text="整理文稿:", width=15).pack(side=tk.LEFT)
        self.content_text_path = tk.StringVar(value=self.config_manager.get_subtitle_config('content_text_file'))
        ttk.Entry(text_frame, textvariable=self.content_text_path, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 10))
        ttk.Button(text_frame, text="浏览", command=lambda: self.select_file(self.content_text_path, [("文本文件", "*.txt")])).pack(side=tk.RIGHT)
        
        # 输出设置
        output_frame = ttk.LabelFrame(subtitle_frame, text="输出设置", padding=10)
        output_frame.pack(fill=tk.X, pady=5, padx=10)
        
        # 输出目录
        out_dir_frame = ttk.Frame(output_frame)
        out_dir_frame.pack(fill=tk.X, pady=2)
        ttk.Label(out_dir_frame, text="输出目录:", width=15).pack(side=tk.LEFT)
        self.subtitle_output_path = tk.StringVar(value=self.config_manager.get_subtitle_config('output_directory'))
        ttk.Entry(out_dir_frame, textvariable=self.subtitle_output_path, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 10))
        ttk.Button(out_dir_frame, text="浏览", command=self.select_subtitle_output_dir).pack(side=tk.RIGHT)
        
        # 输出格式
        format_frame = ttk.Frame(output_frame)
        format_frame.pack(fill=tk.X, pady=2)
        ttk.Label(format_frame, text="输出格式:", width=15).pack(side=tk.LEFT)
        self.output_format_var = tk.StringVar(value=self.config_manager.get_subtitle_config('output_format'))
        ttk.Combobox(format_frame, textvariable=self.output_format_var, 
                     values=['srt', 'txt'], width=10, state="readonly").pack(side=tk.LEFT, padx=(5, 0))
        
        # 状态区域
        subtitle_status_frame = ttk.LabelFrame(subtitle_frame, text="处理日志", padding=10)
        subtitle_status_frame.pack(fill=tk.BOTH, expand=True, pady=10, padx=10)
        
        self.subtitle_status_text = tk.Text(subtitle_status_frame, height=8, state="disabled", wrap=tk.WORD)
        self.subtitle_status_text.pack(fill=tk.BOTH, expand=True)
        
        # 按钮
        subtitle_btn_frame = ttk.Frame(subtitle_frame)
        subtitle_btn_frame.pack(fill=tk.X, pady=(15, 0), padx=10)
        
        ttk.Button(subtitle_btn_frame, text="开始处理", command=self.start_subtitle_processing, width=15).pack(side=tk.RIGHT, padx=5)
        ttk.Button(subtitle_btn_frame, text="验证文件", command=self.validate_subtitle_files, width=15).pack(side=tk.RIGHT, padx=5)
        ttk.Button(subtitle_btn_frame, text="保存配置", command=self.save_subtitle_config, width=15).pack(side=tk.RIGHT, padx=5)
    
    def create_config_tab(self):
        """创建配置标签页"""
        config_frame = ttk.Frame(self.notebook)
        self.notebook.add(config_frame, text="配置管理")
        
        # 配置信息
        config_info_frame = ttk.LabelFrame(config_frame, text="配置信息", padding=10)
        config_info_frame.pack(fill=tk.X, pady=5, padx=10)
        
        config_summary = self.config_manager.get_config_summary()
        
        # 主配置
        ttk.Label(config_info_frame, text="主配置:", font=("Microsoft YaHei", 10, "bold")).pack(anchor=tk.W, pady=(0, 5))
        for key, value in config_summary['main_config'].items():
            ttk.Label(config_info_frame, text=f"  {key}: {value}").pack(anchor=tk.W)
        
        # 音频配置
        ttk.Label(config_info_frame, text="\n音频配置:", font=("Microsoft YaHei", 10, "bold")).pack(anchor=tk.W, pady=(10, 5))
        for key, value in config_summary['audio_config'].items():
            ttk.Label(config_info_frame, text=f"  {key}: {value}").pack(anchor=tk.W)
        
        # 字幕配置
        ttk.Label(config_info_frame, text="\n字幕配置:", font=("Microsoft YaHei", 10, "bold")).pack(anchor=tk.W, pady=(10, 5))
        for key, value in config_summary['subtitle_config'].items():
            ttk.Label(config_info_frame, text=f"  {key}: {value}").pack(anchor=tk.W)
        
        # 配置操作按钮
        config_btn_frame = ttk.Frame(config_frame)
        config_btn_frame.pack(fill=tk.X, pady=20, padx=10)
        
        ttk.Button(config_btn_frame, text="导出配置", command=self.export_config, width=15).pack(side=tk.RIGHT, padx=5)
        ttk.Button(config_btn_frame, text="导入配置", command=self.import_config, width=15).pack(side=tk.RIGHT, padx=5)
        ttk.Button(config_btn_frame, text="重置配置", command=self.reset_config, width=15).pack(side=tk.RIGHT, padx=5)
        ttk.Button(config_btn_frame, text="验证配置", command=self.validate_config, width=15).pack(side=tk.RIGHT, padx=5)
    
    def create_status_bar(self, parent):
        """创建状态栏"""
        status_frame = ttk.Frame(parent)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.status_label = ttk.Label(status_frame, text="就绪", relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(fill=tk.X)
    
    def select_audio_source(self):
        """选择音频源文件夹"""
        folder = tk.filedialog.askdirectory(title="选择音频源文件夹", initialdir=self.audio_src_path.get())
        if folder:
            self.audio_src_path.set(folder)
    
    def select_file(self, path_var, file_types):
        """选择文件"""
        file_path = tk.filedialog.askopenfilename(title="选择文件", filetypes=file_types)
        if file_path:
            path_var.set(file_path)
    
    def select_subtitle_output_dir(self):
        """选择字幕输出目录"""
        folder = tk.filedialog.askdirectory(title="选择字幕输出目录", initialdir=self.subtitle_output_path.get())
        if folder:
            self.subtitle_output_path.set(folder)
    
    def start_audio_processing(self):
        """开始音频处理"""
        try:
            # 获取配置
            src_dir = self.audio_src_path.get()
            dst_dir = self.audio_dst_path.get()
            mode = self.audio_mode_var.get()
            count = int(self.audio_count_var.get()) if mode == "fixed" else None
            
            # 更新间隔策略
            interval_strategy = {}
            for context, var in self.interval_vars.items():
                interval_strategy[context] = var.get()
            
            # 创建音频整理器
            self.audio_organizer = AudioOrganizer(src_dir, dst_dir)
            self.audio_organizer.set_processing_mode(mode, count)
            self.audio_organizer.set_custom_interval_strategy(interval_strategy)
            self.audio_organizer.set_callbacks(
                self.update_audio_progress,
                self.update_audio_status
            )
            
            # 开始处理
            if self.audio_organizer.start_processing():
                self.audio_start_btn.config(state=tk.DISABLED)
                self.status_label.config(text="音频处理进行中...")
            else:
                messagebox.showerror("错误", "无法启动音频处理")
        
        except Exception as e:
            messagebox.showerror("错误", f"启动音频处理失败: {str(e)}")
    
    def start_subtitle_processing(self):
        """开始字幕处理"""
        try:
            # 获取文件路径
            base_srt = self.base_srt_path.get()
            content_srt = self.content_srt_path.get()
            content_text = self.content_text_path.get()
            output_dir = self.subtitle_output_path.get()
            
            if not all([base_srt, content_srt, content_text, output_dir]):
                messagebox.showerror("错误", "请选择所有必要的文件")
                return
            
            # 验证文件存在
            for file_path in [base_srt, content_srt, content_text]:
                if not os.path.exists(file_path):
                    messagebox.showerror("错误", f"文件不存在: {file_path}")
                    return
            
            # 开始处理
            self.process_subtitle_files(base_srt, content_srt, content_text, output_dir)
        
        except Exception as e:
            messagebox.showerror("错误", f"启动字幕处理失败: {str(e)}")
    
    def process_subtitle_files(self, base_srt, content_srt, content_text, output_dir):
        """处理字幕文件"""
        try:
            self.update_subtitle_status("开始处理字幕文件...")
            
            # 创建输出目录
            FileUtils.ensure_directory(output_dir)
            
            # 解析整理文稿
            content_merger = ContentMerger()
            content_entries = content_merger.parse_content_file(content_text)
            self.update_subtitle_status(f"解析整理文稿完成，共 {len(content_entries)} 个条目")
            
            # 计算时间轴
            time_calculator = TimeCalculator()
            timeline = time_calculator.calculate_complete_timeline(base_srt, content_srt)
            self.update_subtitle_status(f"时间轴计算完成，共 {len(timeline)} 个条目")
            
            # 合并内容
            merged_timeline = content_merger.merge_content_with_timeline(timeline, content_entries)
            self.update_subtitle_status("内容合并完成")
            
            # 生成SRT文件
            srt_generator = SRTGenerator()
            
            # 动态生成文件名，根据实际条目数量
            actual_count = len(merged_timeline)
            if actual_count > 0:
                output_filename = f"完整字幕_序号1-{actual_count}.srt"
            else:
                output_filename = "完整字幕.srt"
            
            output_file = os.path.join(output_dir, output_filename)
            
            if srt_generator.save_srt_file(merged_timeline, output_file):
                self.update_subtitle_status(f"SRT文件生成成功: {output_file}")
                self.update_subtitle_status(f"实际生成条目数量: {actual_count}")
                messagebox.showinfo("成功", f"字幕处理完成！\n输出文件: {output_filename}\n实际条目数量: {actual_count}")
                
                # 自动打开输出目录
                try:
                    os.startfile(output_dir)
                except:
                    pass
            else:
                self.update_subtitle_status("SRT文件生成失败")
                messagebox.showerror("错误", "SRT文件生成失败")
        
        except Exception as e:
            self.update_subtitle_status(f"处理失败: {str(e)}")
            messagebox.showerror("错误", f"字幕处理失败: {str(e)}")
    
    def update_audio_progress(self, value):
        """更新音频处理进度"""
        self.audio_progress["value"] = value
        if value == 0:
            self.audio_start_btn.config(state=tk.NORMAL)
            self.status_label.config(text="音频处理完成")
    
    def update_audio_status(self, message):
        """更新音频处理状态"""
        self.audio_status_text.config(state="normal")
        self.audio_status_text.insert(tk.END, f"• {message}\n")
        self.audio_status_text.see(tk.END)
        self.audio_status_text.config(state="disabled")
    
    def update_subtitle_status(self, message):
        """更新字幕处理状态"""
        self.subtitle_status_text.config(state="normal")
        self.subtitle_status_text.insert(tk.END, f"• {message}\n")
        self.subtitle_status_text.see(tk.END)
        self.subtitle_status_text.config(state="disabled")
    
    def validate_audio_environment(self):
        """验证音频处理环境"""
        try:
            src_dir = self.audio_src_path.get()
            if not src_dir:
                messagebox.showwarning("警告", "请先选择音频源文件夹")
                return
            
            # 创建临时音频整理器进行验证
            temp_organizer = AudioOrganizer(src_dir, "")
            validation = temp_organizer.validate_environment()
            
            if validation['can_process']:
                messagebox.showinfo("验证结果", "音频处理环境验证通过！")
            else:
                messagebox.showerror("验证失败", validation['error_message'])
        
        except Exception as e:
            messagebox.showerror("错误", f"验证失败: {str(e)}")
    
    def validate_subtitle_files(self):
        """验证字幕文件"""
        try:
            base_srt = self.base_srt_path.get()
            content_srt = self.content_srt_path.get()
            content_text = self.content_text_path.get()
            
            if not all([base_srt, content_srt, content_text]):
                messagebox.showwarning("警告", "请先选择所有必要的文件")
                return
            
            # 验证文件存在
            missing_files = []
            for file_path in [base_srt, content_srt, content_text]:
                if not os.path.exists(file_path):
                    missing_files.append(file_path)
            
            if missing_files:
                messagebox.showerror("验证失败", f"以下文件不存在:\n" + "\n".join(missing_files))
                return
            
            # 验证SRT文件格式
            from subtitle_processor import SRTParser
            parser = SRTParser()
            
            try:
                base_entries = parser.parse_file(base_srt)
                content_entries = parser.parse_file(content_srt)
                
                messagebox.showinfo("验证结果", 
                    f"文件验证通过！\n"
                    f"附时间轴文稿: {len(base_entries)} 个条目\n"
                    f"完整字幕参考: {len(content_entries)} 个条目")
            
            except Exception as e:
                messagebox.showerror("验证失败", f"SRT文件格式错误: {str(e)}")
        
        except Exception as e:
            messagebox.showerror("错误", f"验证失败: {str(e)}")
    
    def save_audio_config(self):
        """保存音频配置"""
        try:
            self.config_manager.set_audio_config('source_directory', self.audio_src_path.get())
            self.config_manager.set_audio_config('output_directory', self.audio_dst_path.get())
            self.config_manager.set_audio_config('processing_mode', self.audio_mode_var.get())
            self.config_manager.set_audio_config('default_count', int(self.audio_count_var.get()))
            
            # 更新间隔策略
            interval_strategy = {}
            for context, var in self.interval_vars.items():
                interval_strategy[context] = var.get()
            self.config_manager.update_interval_strategy(interval_strategy)
            
            messagebox.showinfo("成功", "音频配置已保存")
        
        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败: {str(e)}")
    
    def save_subtitle_config(self):
        """保存字幕配置"""
        try:
            self.config_manager.set_subtitle_config('base_srt_file', self.base_srt_path.get())
            self.config_manager.set_subtitle_config('content_srt_file', self.content_srt_path.get())
            self.config_manager.set_subtitle_config('content_text_file', self.content_text_path.get())
            self.config_manager.set_subtitle_config('output_directory', self.subtitle_output_path.get())
            self.config_manager.set_subtitle_config('output_format', self.output_format_var.get())
            
            messagebox.showinfo("成功", "字幕配置已保存")
        
        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败: {str(e)}")
    
    def export_config(self):
        """导出配置"""
        try:
            file_path = tk.filedialog.asksaveasfilename(
                title="导出配置",
                defaultextension=".json",
                filetypes=[("JSON文件", "*.json")]
            )
            
            if file_path:
                if self.config_manager.export_config(file_path):
                    messagebox.showinfo("成功", f"配置已导出到: {file_path}")
                else:
                    messagebox.showerror("错误", "配置导出失败")
        
        except Exception as e:
            messagebox.showerror("错误", f"导出配置失败: {str(e)}")
    
    def import_config(self):
        """导入配置"""
        try:
            file_path = tk.filedialog.askopenfilename(
                title="导入配置",
                filetypes=[("JSON文件", "*.json")]
            )
            
            if file_path:
                if self.config_manager.import_config(file_path):
                    messagebox.showinfo("成功", "配置导入成功，请重启应用程序")
                else:
                    messagebox.showerror("错误", "配置导入失败")
        
        except Exception as e:
            messagebox.showerror("错误", f"导入配置失败: {str(e)}")
    
    def reset_config(self):
        """重置配置"""
        if messagebox.askyesno("确认", "确定要重置所有配置为默认值吗？"):
            try:
                if self.config_manager.reset_to_defaults():
                    messagebox.showinfo("成功", "配置已重置为默认值，请重启应用程序")
                else:
                    messagebox.showerror("错误", "配置重置失败")
            except Exception as e:
                messagebox.showerror("错误", f"重置配置失败: {str(e)}")
    
    def validate_config(self):
        """验证配置"""
        try:
            validation = self.config_manager.validate_config()
            
            if validation['is_valid']:
                messagebox.showinfo("验证结果", "配置验证通过！")
            else:
                error_msg = "\n".join(validation['errors'])
                warning_msg = "\n".join(validation['warnings'])
                
                msg = ""
                if error_msg:
                    msg += f"错误:\n{error_msg}\n\n"
                if warning_msg:
                    msg += f"警告:\n{warning_msg}"
                
                messagebox.showwarning("验证结果", msg)
        
        except Exception as e:
            messagebox.showerror("错误", f"配置验证失败: {str(e)}")


def main():
    """主函数"""
    try:
        root = tk.Tk()
        app = MainApplication(root)
        root.mainloop()
    except Exception as e:
        print(f"应用程序启动失败: {str(e)}")
        messagebox.showerror("错误", f"应用程序启动失败: {str(e)}")


if __name__ == "__main__":
    main() 