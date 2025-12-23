import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import yt_dlp
import threading
import os
import sys
import time

COLOR_MAIN_BG = "#121212"
COLOR_CONTAINER = "#1E1E1E"
COLOR_ENTRY_BG = "#2C2C2C"
COLOR_TEXT = "#E0E0E0"
COLOR_ACCENT = "#3A86FF"
COLOR_PROGRESS = "#00E676"

FONT_MAIN = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_TITLE = ("Segoe UI", 12, "bold")

if getattr(sys, 'frozen', False):
    APP_PATH = sys._MEIPASS
else:
    APP_PATH = os.path.dirname(os.path.abspath(__file__))

FFMPEG_PATH = os.path.join(APP_PATH, "ffmpeg.exe")

class TurboDownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Twitter Broadcast Downloader v1")
        self.root.geometry("600x550")
        self.root.resizable(False, False)
        
        self.root.configure(bg=COLOR_MAIN_BG)
        
        icon_path = os.path.join(APP_PATH, "icon.ico")
        if os.path.exists(icon_path):
            try:
                self.root.iconbitmap(icon_path)
            except: pass

        self.converting = False

        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("Custom.Horizontal.TProgressbar",
                        troughcolor=COLOR_ENTRY_BG, 
                        background=COLOR_PROGRESS,
                        bordercolor=COLOR_ENTRY_BG,
                        lightcolor=COLOR_PROGRESS,
                        darkcolor=COLOR_PROGRESS)

        header_frame = tk.Frame(root, bg=COLOR_MAIN_BG)
        header_frame.pack(fill="x", pady=(20, 10))
        tk.Label(header_frame, text="VIDEO DOWNLOADER", font=("Segoe UI", 16, "bold"), 
                 bg=COLOR_MAIN_BG, fg=COLOR_TEXT).pack()

        container_input = tk.Frame(root, bg=COLOR_CONTAINER, padx=20, pady=20)
        container_input.pack(fill="x", padx=20, pady=10)

        tk.Label(container_input, text="Video Link:", font=FONT_BOLD, 
                 bg=COLOR_CONTAINER, fg=COLOR_TEXT).pack(anchor="w")
        
        self.url_entry = tk.Entry(container_input, font=FONT_MAIN, 
                                  bg=COLOR_ENTRY_BG, fg=COLOR_TEXT, 
                                  insertbackground=COLOR_TEXT, relief="flat", bd=5)
        self.url_entry.pack(fill="x", pady=(5, 15))

        tk.Label(container_input, text="Save Location:", font=FONT_BOLD, 
                 bg=COLOR_CONTAINER, fg=COLOR_TEXT).pack(anchor="w")
        
        folder_frame = tk.Frame(container_input, bg=COLOR_CONTAINER)
        folder_frame.pack(fill="x", pady=5)
        
        self.folder_path = tk.StringVar(value=os.path.join(os.path.expanduser("~"), "Downloads"))
        
        self.folder_entry = tk.Entry(folder_frame, textvariable=self.folder_path, font=FONT_MAIN, 
                                     bg=COLOR_ENTRY_BG, fg=COLOR_TEXT, relief="flat", bd=5)
        self.folder_entry.pack(side="left", fill="x", expand=True)
        
        self.btn_browse = tk.Button(folder_frame, text="📂", font=FONT_MAIN, 
                                    bg=COLOR_ACCENT, fg="#FFFFFF", 
                                    activebackground="#2563EB", activeforeground="#FFFFFF",
                                    relief="flat", cursor="hand2", command=self.browse_folder)
        self.btn_browse.pack(side="right", padx=(5, 0), ipadx=5)

        container_progress = tk.Frame(root, bg=COLOR_CONTAINER, padx=20, pady=20)
        container_progress.pack(fill="x", padx=20, pady=10)

        self.lbl_dl = tk.Label(container_progress, text="1. Download Waiting...", font=FONT_MAIN, 
                               bg=COLOR_CONTAINER, fg=COLOR_TEXT)
        self.lbl_dl.pack(anchor="w")
        
        self.progress_dl = ttk.Progressbar(container_progress, orient="horizontal", 
                                           length=100, mode="determinate", style="Custom.Horizontal.TProgressbar")
        self.progress_dl.pack(fill="x", pady=(5, 15))

        self.lbl_conv = tk.Label(container_progress, text="2. Conversion Waiting...", font=FONT_MAIN, 
                                 bg=COLOR_CONTAINER, fg=COLOR_TEXT)
        self.lbl_conv.pack(anchor="w")
        
        self.progress_conv = ttk.Progressbar(container_progress, orient="horizontal", 
                                             length=100, mode="determinate", style="Custom.Horizontal.TProgressbar")
        self.progress_conv.pack(fill="x", pady=5)

        self.btn_start = tk.Button(root, text="🚀 START DOWNLOAD", font=FONT_TITLE, 
                                   bg=COLOR_ACCENT, fg="#FFFFFF",
                                   activebackground="#2563EB", activeforeground="#FFFFFF",
                                   relief="flat", cursor="hand2", pady=10,
                                   command=self.start_thread)
        self.btn_start.pack(fill="x", padx=40, pady=20)

    def browse_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.folder_path.set(folder_selected)

    def start_thread(self):
        url = self.url_entry.get()
        if not url:
            messagebox.showwarning("Error", "Please paste a link first.")
            return

        if not os.path.exists(FFMPEG_PATH):
            messagebox.showerror("Missing Tool", "ffmpeg.exe not found!\nPlease put it in the same folder as this app.")
            return

        self.btn_start.config(state="disabled", text="⏳ WORKING...", bg="#444444")
        self.progress_dl['value'] = 0
        self.progress_conv['value'] = 0
        self.converting = False
        
        t = threading.Thread(target=self.run_process, args=(url, self.folder_path.get()))
        t.start()

    def get_unique_filename(self, folder, title):
        filename = f"{title}.mp4"
        counter = 1
        filename = "".join([c for c in filename if c.isalpha() or c.isdigit() or c in " ._-()"]).rstrip()
        full_path = os.path.join(folder, filename)
        base_name = os.path.splitext(filename)[0]
        while os.path.exists(full_path):
            new_name = f"{base_name}_{counter}.mp4"
            full_path = os.path.join(folder, new_name)
            counter += 1
        return full_path

    def fake_loading_animation(self):
        step = 0
        while self.converting:
            step += 2
            if step > 100: step = 0
            self.root.after(0, lambda s=step: self.progress_conv.config(value=s))
            time.sleep(0.05)
        self.root.after(0, lambda: self.progress_conv.config(value=100))

    def run_process(self, url, folder):
        try:
            with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                info_dict = ydl.extract_info(url, download=False)
                video_title = info_dict.get('title', 'video')

            safe_path = self.get_unique_filename(folder, video_title)
            save_template = os.path.splitext(safe_path)[0]

            ydl_opts = {
                'outtmpl': f'{save_template}.%(ext)s',
                'concurrent_fragment_downloads': 16,
                'format': 'bestvideo[vcodec^=avc]+bestaudio[acodec^=mp4a]/best[ext=mp4]/best',
                'ffmpeg_location': FFMPEG_PATH,
                'progress_hooks': [self.update_dl_progress],
                'postprocessor_hooks': [self.update_conv_progress],
                'postprocessors': [{'key': 'FFmpegVideoConvertor', 'preferedformat': 'mp4'}],
                'postprocessor_args': {'videoconvertor': ['-vcodec', 'libx264', '-acodec', 'aac', '-ar', '48000']}
            }

            self.root.after(0, lambda: self.lbl_dl.config(text=f"1. Download: Saving '{os.path.basename(safe_path)}'..."))

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            self.root.after(0, lambda: messagebox.showinfo("Success", "✅ Download & Fix Complete!"))

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", str(e)))
        
        finally:
            self.converting = False
            self.root.after(0, self.reset_ui)

    def update_dl_progress(self, d):
        if d['status'] == 'downloading':
            try:
                total = d.get('total_bytes') or d.get('total_bytes_estimate')
                downloaded = d.get('downloaded_bytes')
                if total and downloaded:
                    p = (downloaded / total) * 100
                    self.root.after(0, lambda: self.progress_dl.config(value=p))
                    self.root.after(0, lambda: self.lbl_dl.config(text=f"1. Downloading: {p:.1f}%"))
            except: pass
        elif d['status'] == 'finished':
            self.root.after(0, lambda: self.progress_dl.config(value=100))
            self.root.after(0, lambda: self.lbl_dl.config(text="1. Download: Complete ✅"))

    def update_conv_progress(self, d):
        if d['status'] == 'started':
            self.converting = True
            self.root.after(0, lambda: self.lbl_conv.config(text="2. Conversion: Optimizing..."))
            threading.Thread(target=self.fake_loading_animation, daemon=True).start()
        elif d['status'] == 'finished':
            self.converting = False
            self.root.after(0, lambda: self.lbl_conv.config(text="2. Conversion: Complete ✅"))

    def reset_ui(self):
        self.btn_start.config(state="normal", text="🚀 START DOWNLOAD", bg=COLOR_ACCENT)

if __name__ == "__main__":
    root = tk.Tk()
    app = TurboDownloaderApp(root)
    root.mainloop()