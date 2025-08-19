import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading

class AudioOrganizer:
    def __init__(self, root):
        self.root = root
        self.root.title("AI课件音频整理工具 v3.0")
        self.root.geometry("700x550")
        self.root.resizable(True, True)
        self.root.minsize(650, 500)
        
        # 主框架
        main_frame = ttk.Frame(root, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        ttk.Label(main_frame, text="AI课件音频整理工具", font=("Microsoft YaHei", 16, "bold")).pack(pady=(0, 10))
        ttk.Label(main_frame, text="专为 D:\\AI制作\\脚本用音频 设计", foreground="blue").pack(pady=(0, 15))
        
        # 说明
        instructions = (
            "本工具专为以下结构设计：\n"
            "D:\\AI制作\\脚本用音频\\\n"
            "├── 女音频\\  (AI脚本课件-0001.mp3 等)\n"
            "├── 男音频\\  (AI脚本课件-0001.mp3 等)\n"
            "├── 中音频\\  (AI脚本课件-0001.mp3 等)\n"
            "└── 间隔音频\\ (短间隔.mp3, 长间隔.mp3)\n\n"
            "整理后文件将保存到：D:\\AI制作\\输出音频\\"
        )
        ttk.Label(main_frame, text=instructions, wraplength=610, justify=tk.LEFT, 
                 font=("Microsoft YaHei", 9)).pack(pady=(0, 15), anchor=tk.W)
        
        # 源文件夹选择
        src_frame = ttk.LabelFrame(main_frame, text="源文件夹 (自动检测)", padding=10)
        src_frame.pack(fill=tk.X, pady=5)
        self.src_path = tk.StringVar(value=r"D:\AI制作\脚本用音频")
        ttk.Entry(src_frame, textvariable=self.src_path, width=55, state="readonly").pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        ttk.Button(src_frame, text="更改", command=self.select_source).pack(side=tk.RIGHT)
        
        # 目标文件夹
        dst_frame = ttk.LabelFrame(main_frame, text="目标文件夹", padding=10)
        dst_frame.pack(fill=tk.X, pady=5)
        self.dst_path = tk.StringVar(value=r"D:\AI制作\输出音频")
        ttk.Entry(dst_frame, textvariable=self.dst_path, width=55, state="readonly").pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # 处理模式
        mode_frame = ttk.LabelFrame(main_frame, text="处理模式", padding=10)
        mode_frame.pack(fill=tk.X, pady=10)
        
        self.mode_var = tk.StringVar(value="auto")
        ttk.Radiobutton(mode_frame, text="自动检测最大序号 (推荐)", 
                       variable=self.mode_var, value="auto").pack(anchor=tk.W)
        ttk.Radiobutton(mode_frame, text="处理指定数量文件 (输入数字)", 
                       variable=self.mode_var, value="fixed").pack(anchor=tk.W, pady=(5,0))
        
        self.count_frame = ttk.Frame(mode_frame)
        self.count_frame.pack(fill=tk.X, padx=20, pady=(5,0))
        ttk.Label(self.count_frame, text="处理数量:").pack(side=tk.LEFT)
        self.count_var = tk.StringVar(value="30")
        ttk.Entry(self.count_frame, textvariable=self.count_var, width=5).pack(side=tk.LEFT, padx=5)
        ttk.Label(self.count_frame, text="(例如: 30 表示处理0001-0030)").pack(side=tk.LEFT)
        
        # 状态区域
        status_frame = ttk.LabelFrame(main_frame, text="处理日志", padding=10)
        status_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        self.status_text = tk.Text(status_frame, height=8, state="disabled", wrap=tk.WORD)
        self.status_text.pack(fill=tk.BOTH, expand=True)
        
        # 进度条
        self.progress = ttk.Progressbar(main_frame, orient=tk.HORIZONTAL, mode='determinate')
        self.progress.pack(fill=tk.X, pady=(5, 0))
        
        # 按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(15, 0))
        self.start_btn = ttk.Button(btn_frame, text="开始整理", command=self.start_organizing, width=15)
        self.start_btn.pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="退出", command=root.quit, width=15).pack(side=tk.RIGHT, padx=5)
        
        # 初始化
        self.add_status("就绪 - 源文件夹: " + self.src_path.get())
        self.add_status("目标文件夹: " + self.dst_path.get())
        self.add_status("\n提示: 程序将按以下顺序整理音频:")
        self.add_status("女0001 → 短间隔 → 男0001 → 短间隔 → 中0001 → 短间隔 → 女0001 → 短间隔 → 男0001 → 长间隔 → 女0002 → ...")
        
        # 自动检查文件夹
        self.check_folders()
    
    def add_status(self, message):
        self.status_text.config(state="normal")
        self.status_text.insert(tk.END, f"• {message}\n")
        self.status_text.see(tk.END)
        self.status_text.config(state="disabled")
    
    def check_folders(self):
        """自动检查必要文件夹"""
        src_dir = self.src_path.get()
        required = ["女音频", "男音频", "中音频", "间隔音频"]
        found = []
        missing = []
        
        for folder in required:
            path = os.path.join(src_dir, folder)
            if os.path.exists(path):
                found.append(folder)
            else:
                missing.append(folder)
        
        if found:
            self.add_status(f"✅ 检测到: {', '.join(found)}")
        if missing:
            self.add_status(f"❌ 缺少: {', '.join(missing)}")
        
        # 检查间隔文件
        if "间隔音频" in found:
            short_interval = os.path.join(src_dir, "间隔音频", "短间隔.mp3")
            long_interval = os.path.join(src_dir, "间隔音频", "长间隔.mp3")
            if os.path.exists(short_interval) and os.path.exists(long_interval):
                self.add_status("✅ 找到短间隔和长间隔音频文件")
            else:
                missing_files = []
                if not os.path.exists(short_interval):
                    missing_files.append("短间隔.mp3")
                if not os.path.exists(long_interval):
                    missing_files.append("长间隔.mp3")
                self.add_status(f"❌ 间隔音频文件缺失: {', '.join(missing_files)}")
    
    def select_source(self):
        folder = filedialog.askdirectory(title="选择源文件夹", initialdir=r"D:\AI制作")
        if folder:
            self.src_path.set(folder)
            self.add_status(f"✓ 源文件夹已更改为: {folder}")
            self.check_folders()
    
    def start_organizing(self):
        src_dir = self.src_path.get()
        dst_dir = self.dst_path.get()
        
        # 检查必要文件夹
        required_folders = ["女音频", "男音频", "中音频", "间隔音频"]
        missing = []
        for folder in required_folders:
            if not os.path.exists(os.path.join(src_dir, folder)):
                missing.append(folder)
        
        if missing:
            messagebox.showerror("错误", f"缺少必要文件夹: {', '.join(missing)}\n请确保源文件夹包含所有4个子文件夹")
            return
        
        # 检查间隔音频文件
        short_interval = os.path.join(src_dir, "间隔音频", "短间隔.mp3")
        long_interval = os.path.join(src_dir, "间隔音频", "长间隔.mp3")
        if not os.path.exists(short_interval) or not os.path.exists(long_interval):
            missing_files = []
            if not os.path.exists(short_interval):
                missing_files.append("短间隔.mp3")
            if not os.path.exists(long_interval):
                missing_files.append("长间隔.mp3")
            messagebox.showerror("错误", f"间隔音频文件不存在: {', '.join(missing_files)}")
            return
        
        # 创建目标目录
        try:
            os.makedirs(dst_dir, exist_ok=True)
            self.add_status(f"✓ 创建目标文件夹: {dst_dir}")
        except Exception as e:
            messagebox.showerror("错误", f"无法创建目标文件夹:\n{str(e)}")
            return
        
        # 开始处理
        self.start_btn.config(state=tk.DISABLED)
        self.progress["value"] = 0
        threading.Thread(target=self.process_audio, args=(src_dir, dst_dir), daemon=True).start()
    
    def process_audio(self, src_dir, dst_dir):
        try:
            # 定义源文件夹路径
            female_dir = os.path.join(src_dir, "女音频")
            male_dir = os.path.join(src_dir, "男音频")
            chinese_dir = os.path.join(src_dir, "中音频")
            interval_dir = os.path.join(src_dir, "间隔音频")
            short_interval_file = os.path.join(interval_dir, "短间隔.mp3")
            long_interval_file = os.path.join(interval_dir, "长间隔.mp3")
            
            # 确定处理范围
            if self.mode_var.get() == "auto":
                # 自动检测最大序号
                max_index = 0
                for folder in [female_dir, male_dir, chinese_dir]:
                    for file in os.listdir(folder):
                        if file.startswith("AI脚本课件-") and file.endswith(".mp3"):
                            try:
                                num = int(file.split("-")[1].split(".")[0])
                                if num > max_index:
                                    max_index = num
                            except:
                                pass
                if max_index == 0:
                    raise ValueError("未找到有效音频文件，请检查文件命名格式")
                self.add_status(f"✓ 自动检测到最大序号: {max_index}")
                indices = range(1, max_index + 1)
            else:
                # 固定数量
                try:
                    count = int(self.count_var.get())
                    if count < 1 or count > 9999:
                        raise ValueError("数量必须在1-9999之间")
                    indices = range(1, count + 1)
                    self.add_status(f"✓ 将处理 {count} 个文件 (0001-{count:04d})")
                except Exception as e:
                    raise ValueError(f"处理数量无效: {str(e)}")
            
            # 处理每个序号
            total_files = len(indices) * 11  # 每个序号11个文件（5个音频+6个间隔）
            processed = 0
            
            for i in indices:
                # 生成文件名
                filename = f"AI脚本课件-{i:04d}.mp3"
                base_counter = processed * 11 + 1
                
                # 1. 女音频
                src_path = os.path.join(female_dir, filename)
                if os.path.exists(src_path):
                    dst_filename = f"{base_counter:05d}-AI脚本课件-{i:04d}(女).mp3"
                    shutil.copy2(src_path, os.path.join(dst_dir, dst_filename))
                    self.add_status(f"✓ {dst_filename}")
                    base_counter += 1
                else:
                    self.add_status(f"⚠ 跳过: {filename} (女音频不存在)")
                
                # 1.1 女音频后的短间隔
                if os.path.exists(short_interval_file):
                    dst_filename = f"{base_counter:05d}-间隔(短间隔).mp3"
                    shutil.copy2(short_interval_file, os.path.join(dst_dir, dst_filename))
                    self.add_status(f"✓ {dst_filename}")
                    base_counter += 1
                else:
                    self.add_status("⚠ 跳过: 短间隔.mp3 (文件不存在)")
                
                # 2. 男音频
                src_path = os.path.join(male_dir, filename)
                if os.path.exists(src_path):
                    dst_filename = f"{base_counter:05d}-AI脚本课件-{i:04d}(男).mp3"
                    shutil.copy2(src_path, os.path.join(dst_dir, dst_filename))
                    self.add_status(f"✓ {dst_filename}")
                    base_counter += 1
                else:
                    self.add_status(f"⚠ 跳过: {filename} (男音频不存在)")
                
                # 2.1 男音频后的短间隔
                if os.path.exists(short_interval_file):
                    dst_filename = f"{base_counter:05d}-间隔(短间隔).mp3"
                    shutil.copy2(short_interval_file, os.path.join(dst_dir, dst_filename))
                    self.add_status(f"✓ {dst_filename}")
                    base_counter += 1
                else:
                    self.add_status("⚠ 跳过: 短间隔.mp3 (文件不存在)")
                
                # 3. 中音频
                src_path = os.path.join(chinese_dir, filename)
                if os.path.exists(src_path):
                    dst_filename = f"{base_counter:05d}-AI脚本课件-{i:04d}(中).mp3"
                    shutil.copy2(src_path, os.path.join(dst_dir, dst_filename))
                    self.add_status(f"✓ {dst_filename}")
                    base_counter += 1
                else:
                    self.add_status(f"⚠ 跳过: {filename} (中音频不存在)")
                
                # 3.1 中音频后的短间隔
                if os.path.exists(short_interval_file):
                    dst_filename = f"{base_counter:05d}-间隔(短间隔).mp3"
                    shutil.copy2(short_interval_file, os.path.join(dst_dir, dst_filename))
                    self.add_status(f"✓ {dst_filename}")
                    base_counter += 1
                else:
                    self.add_status("⚠ 跳过: 短间隔.mp3 (文件不存在)")
                
                # 4. 女音频（第二次）
                src_path = os.path.join(female_dir, filename)
                if os.path.exists(src_path):
                    dst_filename = f"{base_counter:05d}-AI脚本课件-{i:04d}(女).mp3"
                    shutil.copy2(src_path, os.path.join(dst_dir, dst_filename))
                    self.add_status(f"✓ {dst_filename}")
                    base_counter += 1
                else:
                    self.add_status(f"⚠ 跳过: {filename} (女音频不存在)")
                
                # 4.1 女音频后的短间隔
                if os.path.exists(short_interval_file):
                    dst_filename = f"{base_counter:05d}-间隔(短间隔).mp3"
                    shutil.copy2(short_interval_file, os.path.join(dst_dir, dst_filename))
                    self.add_status(f"✓ {dst_filename}")
                    base_counter += 1
                else:
                    self.add_status("⚠ 跳过: 短间隔.mp3 (文件不存在)")
                
                # 5. 男音频（第二次）
                src_path = os.path.join(male_dir, filename)
                if os.path.exists(src_path):
                    dst_filename = f"{base_counter:05d}-AI脚本课件-{i:04d}(男).mp3"
                    shutil.copy2(src_path, os.path.join(dst_dir, dst_filename))
                    self.add_status(f"✓ {dst_filename}")
                    base_counter += 1
                else:
                    self.add_status(f"⚠ 跳过: {filename} (男音频不存在)")
                
                # 5.1 男音频后的长间隔（每第二个男音频后，即要到下一句时）
                if os.path.exists(long_interval_file):
                    dst_filename = f"{base_counter:05d}-间隔(长间隔).mp3"
                    shutil.copy2(long_interval_file, os.path.join(dst_dir, dst_filename))
                    self.add_status(f"✓ {dst_filename}")
                    base_counter += 1
                else:
                    self.add_status("⚠ 跳过: 长间隔.mp3 (文件不存在)")
                
                # 更新进度
                processed += 1
                self.progress["value"] = (processed / len(indices)) * 100
                self.root.update()
            
            # 完成
            total_copied = processed * 11
            self.add_status(f"\n🎉 整理完成！共处理 {processed} 组音频 ({total_copied} 个文件)")
            self.add_status(f"📁 结果保存在: {dst_dir}")
            
            # 自动打开结果文件夹
            try:
                os.startfile(dst_dir)
            except:
                self.add_status("⚠ 无法自动打开文件夹，请手动查看")
            
        except Exception as e:
            self.add_status(f"❌ 处理失败: {str(e)}")
            messagebox.showerror("错误", f"处理过程中出错:\n{str(e)}")
        finally:
            self.start_btn.config(state=tk.NORMAL)

def main():
    root = tk.Tk()
    app = AudioOrganizer(root)
    root.mainloop()

if __name__ == "__main__":
    main()