# Update\Update.py
# با پشتیبانی از 7z.exe در کنار برنامه (بدون نیاز به نصب)

import os
import sys
import re
import threading
import requests
import subprocess
from tkinter import *
from tkinter import ttk
from customtkinter import *
from PIL import Image, ImageTk


from pathlib import Path
parent_dir = Path(__file__).parent.parent
sys.path.append(str(parent_dir))
from VarS import _APP_VERSION_


# ======== متن توضیحات ========
NOTE_ALPHA = " Latest changes, but may be incomplete.\n May have bugs or crashes.\n Only for developers and testers."
NOTE_BETA  = " Features are complete, but still testing.\n Fewer bugs than Alpha.\n For early adopters who want to try."
NOTE_STABLE= " Fully reviewed and stable.\n Minimal bugs, safe for daily use.\n Recommended for all users."

WinW = 420
WinH = 420

# ======== Password for 7z files ========
ARCHIVE_PASSWORD = "#NewVersion"

# ======== پیدا کردن 7z.exe (بدون نیاز به نصب) ========
def find_7zip():
    """
    پیدا کردن 7z.exe در مسیرهای مختلف
    اولویت: 1. کنار برنامه  2. نصب شده در سیستم
    """
    # مسیر فایل اجرایی برنامه
    if getattr(sys, 'frozen', False):
        # اگر برنامه به صورت exe کامپایل شده باشد
        base_dir = os.path.dirname(sys.executable)
    else:
        # اگر به صورت اسکریپت پایتون اجرا شود
        base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # لیست مسیرهای جستجو
    search_paths = [
        # os.path.join(base_dir, "7z.exe"),  # کنار برنامه
        os.path.join(base_dir, "bin", "7z.exe"),  # در پوشه bin
        # os.path.join(base_dir, "tools", "7z.exe"),  # در پوشه tools
        # os.path.join(base_dir, "7-Zip", "7z.exe"),  # در پوشه 7-Zip
        # r"C:\Program Files\7-Zip\7z.exe",  # نصب شده در سیستم (64-bit)
        # r"C:\Program Files (x86)\7-Zip\7z.exe",  # نصب شده در سیستم (32-bit)
        # r"C:\ProgramData\chocolatey\bin\7z.exe",  # نصب شده با Chocolatey
    ]
    
    for path in search_paths:
        if os.path.exists(path):
            return path
    
    return None

# ======== توابع کمکی ========
def picTk(path, size):
    try:
        image = Image.open(path)
        image = image.resize(size, Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(image)
    except Exception:
        return None

def parse_version_file(content):
    namespace = {}
    try:
        exec(content, namespace)
    except Exception as e:
        raise RuntimeError(f"Failed to parse version file: {e}")
    
    result = {}
    for key in ['Alpha', 'Beta', 'Stable', 'AlphaLink', 'BetaLink', 'StableLink']:
        result[key] = namespace.get(key, None)
    return result

def download_file_with_progress(url, dest_path, progress_callback, chunk_size=8192):
    response = requests.get(url, stream=True, timeout=30)
    response.raise_for_status()
    total_size = int(response.headers.get('content-length', 0))
    downloaded = 0
    with open(dest_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=chunk_size):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    percent = int((downloaded / total_size) * 100)
                else:
                    percent = 0
                progress_callback(percent, total_size)
    return total_size

def extract_7z_with_password(archive_path, extract_to=".", password=None):
    """
    استخراج فایل 7z با استفاده از 7z.exe (بدون نیاز به نصب)
    """
    seven_zip_path = find_7zip()
    
    if seven_zip_path:
        try:
            # ساخت دستور
            cmd = [seven_zip_path, "x", archive_path, f"-o{extract_to}", "-y"]
            if password:
                cmd.append(f"-p{password}")
            
            # اجرا با مخفی کردن پنجره
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                timeout=60,
                startupinfo=startupinfo,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0
            )
            
            if result.returncode == 0:
                return True, "Extraction completed successfully!"
            else:
                return False, f"7z.exe error (code {result.returncode}): {result.stderr}"
        except Exception as e:
            return False, f"7z.exe failed: {str(e)}"
    
    # اگر 7z.exe پیدا نشد
    return False, "7z.exe not found! Please place 7z.exe and 7z.dll next to the program."

# ======== پنجرهٔ دانلود با پیشرفت ========
class DownloadProgressWindow:
    def __init__(self, parent, url, dest_folder="Versions_7z", filename=None, version_type="Beta"):
        self.parent = parent
        self.url = url
        self.dest_folder = dest_folder
        self.version_type = version_type
        if filename is None:
            filename = url.split('/')[-1].split('?')[0] or 'downloaded_file'
        self.filename = filename
        self.dest_path = os.path.join(dest_folder, filename)
        self.cancelled = False
        self.extracted = False
        
        os.makedirs(dest_folder, exist_ok=True)
        
        self.win = Toplevel(parent)
        self.win.title("Downloading...")
        self.win.geometry("450x220")
        self.win.resizable(False, False)
        self.win.transient(parent)
        self.win.grab_set()
        
        self.label_file = Label(self.win, text=f"File: {filename}", font=("Tahoma", 11))
        self.label_file.pack(pady=(10, 5))
        
        self.progress = ttk.Progressbar(self.win, length=370, mode='determinate')
        self.progress.pack(pady=5)

        self.label_status = Label(self.win, text=" ", font=("Tahoma", 10), wraplength=420)
        self.label_status.pack(pady=5)

        self.btn_start = Button(self.win, text="Download & Replace Source Code", 
                               font=("Tahoma", 12, 'bold'), padx=5, pady=5,
                               command=self.start_download, state=NORMAL)
        self.btn_start.pack(pady=(10), side='bottom')
    
    def start_download(self):
        # بررسی وجود 7z.exe قبل از شروع دانلود
        if not find_7zip():
            self.label_status.config(text="Error: 7z.exe not found!", fg="red")
            self.btn_start.config(text="Close", command=self.win.destroy, state=NORMAL)
            return
        
        self.label_status.config(text="Connecting...", fg="Black")
        self.btn_start.config(state='disabled')
        self.thread = threading.Thread(target=self.do_download, daemon=True)
        self.thread.start()
    
    def update_progress(self, percent, total_size):
        self.progress['value'] = percent
        if total_size > 0:
            size_mb = total_size / (1024*1024)
            self.label_status.config(text=f"Downloaded {percent}% of {size_mb:.2f} MB")
        else:
            self.label_status.config(text=f"Downloaded {percent}%")
        self.win.update_idletasks()
    
    def do_download(self):
        try:
            def cb(p, total):
                if not self.cancelled:
                    self.win.after(0, self.update_progress, p, total)
            
            download_file_with_progress(self.url, self.dest_path, cb)
            
            if not self.cancelled:
                self.win.after(0, self.download_finished)
        except Exception as e:
            self.win.after(0, self.download_error, str(e))
    
    def download_finished(self):
        self.progress['value'] = 100
        self.label_status.config(text="Download complete! Extracting...", fg="green")
        self.btn_start.config(text="Extracting...", state='disabled')
        
        self.extract_thread = threading.Thread(target=self.do_extract, daemon=True)
        self.extract_thread.start()
    
    def do_extract(self):
        try:
            extract_to = "."
            success, message = extract_7z_with_password(self.dest_path, extract_to, ARCHIVE_PASSWORD)
            
            if success:
                self.win.after(0, self.extract_finished, message)
            else:
                self.win.after(0, self.extract_error, message)
        except Exception as e:
            self.win.after(0, self.extract_error, str(e))
    
    def extract_finished(self, message):
        self.label_status.config(text="Extraction complete! ✓", fg="green")
        self.btn_start.config(text="Close", command=self.win.destroy, state=NORMAL)
        self.extracted = True
        
        try:
            os.remove(self.dest_path)
        except:
            pass
    
    def extract_error(self, err_msg):
        self.label_status.config(text=f"Error: {err_msg}", fg="red")
        self.btn_start.config(text="Close", command=self.win.destroy, state=NORMAL)
        
        if len(err_msg) >= 80:
            win_height = 300
            self.win.geometry(f"450x{win_height}")
            self.win.update()
    
    def download_error(self, err_msg):
        self.label_status.config(text=f"Error: {err_msg}", fg="red")
        self.btn_start.config(text="Close", command=self.win.destroy, state=NORMAL)
        
        if len(err_msg) >= 80:
            win_height = 300
            self.win.geometry(f"450x{win_height}")
            self.win.update()

# ======== پنجرهٔ اصلی به‌روزرسانی ========
def ShowUpdateWindow():
    BG = "#F6F5EE"
    win = Toplevel()
    win.attributes('-topmost', True)

    try:
        win.iconbitmap("icons/ICO/emblem-system.ico")
    except:
        pass
    win.title(f"Current version: {_APP_VERSION_}")
    
    winX = int((win.winfo_screenwidth()/2) - (380/2))
    winY = int((win.winfo_screenheight()/2) - (185/2) - 80)
    win.geometry(f"{WinW}x{WinH}+{winX}+{winY}")
    win.resizable(0,0)
    win.config(bg=BG)
    win.update()
    
    Internet = picTk("icons/Internet.png", (48, 48))
    Drive = picTk("icons/Google-Drive.png", (150, 150))
    
    Title = Label(win, text=" Connecting to Server...", fg="#00005D", bg="#7C7CFF",
                  font=("Tahoma", 20, 'bold'), image=Internet, compound='left',
                  anchor='w', padx=5, pady=5)
    Title.pack(fill='x')
    
    FrameMain = Frame(win)
    
    # فریم آلفا
    Frame1 = Frame(FrameMain, bg="#FDD04A")
    Frame1.grid_columnconfigure(1, weight=1)
    Frame1.grid_columnconfigure(2, weight=0)
    
    Label1 = Label(Frame1, text="Last alpha version:", font=("", 18, 'bold'), padx=10,
                   anchor='w', bg="#FF7B00")
    Label1.grid(row=1, column=1, sticky="nsew")
    Version1 = Label(Frame1, text="?", font=("", 18, 'bold'), padx=10,
                     anchor='e', bg="#FF7B00")
    Version1.grid(row=1, column=2, sticky="nsew")
    Download1 = Button(Frame1, text="Download", font=("Tahoma", 12, 'bold'), bd=3)
    Download1.grid(row=2, column=2, sticky="nsew", padx=(0,5), pady=(20,0))
    Note1 = Text(Frame1, font=("Tahoma",11), padx=5, width=0, height=3,
                 bd=0, bg="#FDD04A")
    Note1.grid(row=2, column=1, sticky="nsew", padx=(0,5), pady=(5,0))
    Note1.insert(END, NOTE_ALPHA)
    Note1.config(state='disabled')
    
    # فریم بتا
    Frame2 = Frame(FrameMain, bg="#679FFF")
    Frame2.grid_columnconfigure(1, weight=1)
    Frame2.grid_columnconfigure(2, weight=0)
    
    Label2 = Label(Frame2, text="Last beta version:", font=("", 18, 'bold'), padx=10,
                   anchor='w', bg="#0053B9")
    Label2.grid(row=1, column=1, sticky="nsew")
    Version2 = Label(Frame2, text="?", font=("", 18, 'bold'), padx=10,
                     anchor='e', bg="#0053B9")
    Version2.grid(row=1, column=2, sticky="nsew")
    Download2 = Button(Frame2, text="Download", font=("Tahoma", 12, 'bold'), bd=3)
    Download2.grid(row=2, column=2, sticky="nsew", padx=(0,5), pady=(20,0))
    Note2 = Text(Frame2, font=("Tahoma",11), padx=5, width=0, height=3,
                 bd=0, bg="#679FFF")
    Note2.grid(row=2, column=1, sticky="nsew", padx=(0,5), pady=(5,0))
    Note2.insert(END, NOTE_BETA)
    Note2.config(state='disabled')
    
    # فریم استیبل
    Frame3 = Frame(FrameMain, bg="#2EB571")
    Frame3.grid_columnconfigure(1, weight=1)
    Frame3.grid_columnconfigure(2, weight=0)
    
    Label3 = Label(Frame3, text="Last stable version:", font=("", 18, 'bold'), padx=10,
                   anchor='w', bg="#029919")
    Label3.grid(row=1, column=1, sticky="nsew")
    Version3 = Label(Frame3, text="?", font=("", 18, 'bold'), padx=10,
                     anchor='e', bg="#029919")
    Version3.grid(row=1, column=2, sticky="nsew")
    Download3 = Button(Frame3, text="Download", font=("Tahoma", 12, 'bold'), bd=3)
    Download3.grid(row=2, column=2, sticky="nsew", padx=(0,5), pady=(20,0))
    Note3 = Text(Frame3, font=("Tahoma",11), padx=5, width=0, height=3,
                 bd=0, bg="#2EB571")
    Note3.grid(row=2, column=1, sticky="nsew", padx=(0,5), pady=(5,0))
    Note3.insert(END, NOTE_STABLE)
    Note3.config(state='disabled')
    
    Frame1.pack(fill='both', expand=1, pady=(5,5), padx=(5,5))
    Frame2.pack(fill='both', expand=1, pady=(5,5), padx=(5,5))
    Frame3.pack(fill='both', expand=1, pady=(5,5), padx=(5,5))
    
    version_links = {
        'Alpha': None,
        'Beta': None,
        'Stable': None
    }
    
    def start_download(link, filename_hint, version_type):
        if not link:
            return
        DownloadProgressWindow(win, link, filename=filename_hint, version_type=version_type)
    
    def update_gui_with_versions(versions):
        Version1.config(text=versions.get('Alpha', '?'))
        Version2.config(text=versions.get('Beta', '?'))
        Version3.config(text=versions.get('Stable', '?'))
        
        version_links['Alpha'] = versions.get('AlphaLink')
        version_links['Beta'] = versions.get('BetaLink')
        version_links['Stable'] = versions.get('StableLink')
        
        alpha_ver = str(versions.get('Alpha', 'unknown')).replace(".", "-")
        beta_ver = str(versions.get('Beta', 'unknown')).replace(".", "-")
        stable_ver = str(versions.get('Stable', 'unknown')).replace(".", "-")
        
        Download1.config(command=lambda: start_download(version_links['Alpha'], 
                         f"Alpha_{alpha_ver}_.7z", "Alpha"))
        Download2.config(command=lambda: start_download(version_links['Beta'], 
                         f"Beta_{beta_ver}_.7z", "Beta"))
        Download3.config(command=lambda: start_download(version_links['Stable'], 
                         f"Stable_{stable_ver}_.7z", "Stable"))
        
        if versions.get('AlphaLink')  == "NoLink" : Download1.config(state='disabled')
        if versions.get('BetaLink')   == "NoLink" : Download2.config(state='disabled')
        if versions.get('StableLink') == "NoLink" : Download3.config(state='disabled')


        

        
        FrameMain.pack(fill='both', expand=1)
        Title.config(bg="#555555", fg="#35ABFF")
        Title.config(text=" Available versions")
    
    def fetch_and_update():
        try:
            win.after(0, lambda: Title.config(text=" Connecting to Server...", bg="#7C7CFF"))
            test_url = "https://www.dropbox.com/robots.txt"
            resp = requests.get(test_url, timeout=5)
            resp.raise_for_status()
            win.after(0, lambda: Title.config(text=" Connected! "))
            win.after(800, lambda: Title.config(text=" Getting info..."))
            
            version_file_url = "https://www.dropbox.com/scl/fi/lnycq930nadd1rodsj7a1/Latest_Versions.py?rlkey=6e4y3xrt4pofwhy15wwgijokl&dl=1"
            resp2 = requests.get(version_file_url, timeout=30)
            resp2.raise_for_status()
            content = resp2.text
            
            versions = parse_version_file(content)
            required = ['Alpha', 'Beta', 'Stable', 'AlphaLink', 'BetaLink', 'StableLink']
            if not all(k in versions for k in required):
                raise ValueError("Parsed data missing required keys")
            
            win.after(1000, lambda: update_gui_with_versions(versions))
            
        except Exception as e:
            print(e)
            win.after(0, lambda: Title.config(text=" Error: Can't Connect", bg="red", fg="white"))
            
            ErrorFrame = Frame(win)
            ErrorFrame.pack(fill='both', expand=1)
            
            def reTry():
                ErrorFrame.destroy()
                win.after(10, lambda: Title.config(text=" Connecting to Server...", 
                                                   bg="#7C7CFF", fg="#00005D"))
                win.after(100, lambda: fetch_and_update())
            
            A = picTk("icons/error.png", (128,128))
            if A:
                Label(ErrorFrame, image=A).pack(pady=(30,0))
            Button(ErrorFrame, text="Retry", padx=10, pady=5, 
                   font=("Tahoma", 12, 'bold'), command=reTry).pack(side='bottom', padx=5, pady=5)
            ErrorText = Text(ErrorFrame, padx=5, pady=5, width=6, bd=3, 
                             font=("Consolas", 11), fg="red")
            ErrorText.pack(fill='both', expand=1, padx=5, pady=5)
            ErrorText.insert(0.0, str(e))
            ErrorText.config(state='disabled')
    
    threading.Thread(target=fetch_and_update, daemon=True).start()
    win.mainloop()

if __name__ == "__main__":
    WinTK = True
    
    # ShowUpdateWindow()




# Update\Update.py END