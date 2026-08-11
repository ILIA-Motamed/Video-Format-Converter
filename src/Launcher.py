# Launcher.py
import sys
import os
import subprocess
import importlib.util
import threading

R = subprocess.run(
                [sys.executable, "-m", "pip", "install", "Pillow , requests" ],
                capture_output=True,
                text=True,
                timeout=300  # 5 minutes timeout
            )

print(R)


def check_and_install_dependencies():
    """بررسی و نصب کتابخانه‌های مورد نیاز"""
    required_packages = [
        'customtkinter',
        'Pillow',
        'CTkMessagebox',
        'CTkScrollableDropdown'
    ]
    
    missing_packages = []
    for package in required_packages:
        if not is_package_installed(package):
            missing_packages.append(package)
    
    if missing_packages:
        print(f"کتابخانه‌های زیر پیدا نشدند: {missing_packages}")
        # در نسخه exe، کتابخانه‌ها از قبل وجود دارند
        return False
    return True

def is_package_installed(package_name):
    """بررسی نصب بودن یک کتابخانه"""
    try:
        spec = importlib.util.find_spec(package_name)
        return spec is not None
    except ImportError:
        return False

def run_source_file(path):
    try:
        with open(path, 'r', encoding='utf-8') as file:
            code = file.read()
            # ایجاد یک فضای نام جداگانه برای جلوگیری از تداخل
            namespace = {}
            exec(code, namespace)  # اجرا در فضای جداگانه
        return True
    except Exception as e:
        print(f"خطا: {e}")
        return False

def run_with_subprocess(path):
    """اجرای فایل به عنوان فرآیند جداگانه (پایدارتر)"""
    try:
        # اجرای فایل با Python interpreter فعلی
        subprocess.run([sys.executable, path], check=True)
        return True
    except Exception as e:
        print(f"خطا در اجرا: {e}")
        return False

# ============================================
# GUI لانچر (کد شما با کمی تغییرات)
# ============================================
from tkinter import ttk, Frame, Label, Text, END , messagebox
from tkinter import *
from customtkinter import *
from PIL import Image, ImageTk
import VarS
import Update.Update

def picTk(path, size):
    """بارگذاری تصویر"""
    try:
        image = Image.open(path)
        image = image.resize(size, Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(image)
    except:
        return None
    


def check_files():
    """بررسی فایل‌های مورد نیاز"""
    import FileChecker
    FileChecker.Check()

def update_app():
    """بروزرسانی برنامه (نمونه)"""
    print("بروزرسانی...")
    # import Update.Update
    Update.Update.ShowUpdateWindow()

def install_libs():
    """
    Install required libraries one by one
    Libraries are read from requirements.txt file or internal list
    """
    
    # List of required libraries
    required_libraries = [
        "tkinter",
        "CTkTreeview",
        "CTkMessagebox",
        "customtkinter",
        "PIL",
        "re",
        "subprocess",
        "os",
        "threading",
        "time",
        "jdatetime",
        "importlib.util"
    ]
    
    # Path to requirements.txt file next to the program
    script_dir = os.path.dirname(os.path.abspath(__file__))
    requirements_file = os.path.join(script_dir, "requirements.txt")
    
    # If requirements.txt exists, use it
    if os.path.exists(requirements_file):
        with open(requirements_file, 'r', encoding='utf-8') as f:
            libs_from_file = [line.strip() for line in f.readlines() if line.strip() and not line.startswith('#')]
        if libs_from_file:
            required_libraries = libs_from_file
    
    # Libraries that don't need installation (built-in)
    built_in_libs = {"re", "subprocess", "os", "threading", "time", "importlib.util", "tkinter"}
    
    print("=" * 50)
    print("Starting library installation process...")
    print("=" * 50)
    
    installed_count = 0
    failed_count = 0
    
    for lib in required_libraries:
        lib_name = lib.strip()
        if not lib_name:
            continue
            
        # Check if library is already installed
        if is_library_installed(lib_name):
            print(f"✅ {lib_name} - Already installed")
            installed_count += 1
            continue
        
        # If library is built-in, no need to install
        if lib_name in built_in_libs:
            print(f"ℹ️ {lib_name} - Python built-in library, no installation needed")
            installed_count += 1
            continue
        
        # Install library
        print(f"⬇️ Installing {lib_name}...")
        try:
            # Real library name for pip installation
            pip_name = get_pip_name(lib_name)
            
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", pip_name],
                capture_output=True,
                text=True,
                timeout=300  # 5 minutes timeout
            )
            
            if result.returncode == 0:
                print(f"✅ {lib_name} - Successfully installed")
                installed_count += 1
            else:
                print(f"❌ {lib_name} - Installation failed: {result.stderr[:200]}")
                failed_count += 1
                
        except subprocess.TimeoutExpired:
            print(f"❌ {lib_name} - Installation timed out")
            failed_count += 1
        except Exception as e:
            print(f"❌ {lib_name} - Error: {str(e)[:200]}")
            failed_count += 1
        
        print("-" * 40)
    
    # Display final result
    print("=" * 50)
    print(f"Final Result:")
    print(f"✅ Installed: {installed_count}")
    print(f"❌ Failed: {failed_count}")
    print(f"📦 Total: {len(required_libraries)}")
    print("=" * 50)
    
    return installed_count, failed_count




def is_library_installed(lib_name):
    """
    Check if a library is installed or not
    """
    try:
        # For libraries whose import name differs from package name
        import_name = get_import_name(lib_name)
        
        if import_name and importlib.util.find_spec(import_name) is not None:
            return True
        return False
    except (ImportError, AttributeError):
        return False


def get_import_name(lib_name):
    """
    Return the actual import name for the library
    """
    # Mapping for special names
    special_names = {
        "customtkinter": "customtkinter",
        "CTkTreeview": "CTkTreeview",
        "CTkMessagebox": "CTkMessagebox",
        "PIL": "PIL",
        "jdatetime": "jdatetime",
        "tkinter": "tkinter"
    }
    
    return special_names.get(lib_name, lib_name)


def get_pip_name(lib_name):
    """
    Return the actual pip installation name for the library
    """
    # Some libraries have different names in pip
    pip_names = {
        "PIL": "pillow",
        "CTkTreeview": "CTkTreeview",
        "CTkMessagebox": "CTkMessagebox",
        "customtkinter": "customtkinter",
        "jdatetime": "jdatetime"
    }
    
    return pip_names.get(lib_name, lib_name)


def is_library_installed(lib_name):
    """
    بررسی می‌کند که آیا کتابخانه نصب شده است یا خیر
    """
    try:
        # برای کتابخانه‌هایی که نام آنها با نام import متفاوت است
        import_name = get_import_name(lib_name)
        
        if import_name and importlib.util.find_spec(import_name) is not None:
            return True
        return False
    except (ImportError, AttributeError):
        return False


def get_import_name(lib_name):
    """
    نام واقعی برای import کردن کتابخانه را برمی‌گرداند
    """
    # نگاشت نام‌های خاص
    special_names = {
        "customtkinter": "customtkinter",
        "CTkTreeview": "CTkTreeview",
        "CTkMessagebox": "CTkMessagebox",
        "PIL": "PIL",
        "jdatetime": "jdatetime",
        "tkinter": "tkinter"
    }
    
    return special_names.get(lib_name, lib_name)


def get_pip_name(lib_name):
    """
    نام واقعی کتابخانه برای نصب با pip را برمی‌گرداند
    """
    # بعضی کتابخانه‌ها نام متفاوتی در pip دارند
    pip_names = {
        "PIL": "pillow",
        "CTkTreeview": "CTkTreeview",
        "CTkMessagebox": "CTkMessagebox",
        "customtkinter": "customtkinter",
        "jdatetime": "jdatetime"
    }
    
    return pip_names.get(lib_name, lib_name)

def run_source():
    """اجرای فایل سورس"""
    source_path = str(RunFileEntry.get(1.0 , END).strip())
    print(source_path)
    if not os.path.exists(source_path):
        print(f"فایل {source_path} پیدا نشد!")
        return
    
    # روش 1: اجرا در همان فرآیند (دسترسی به کتابخانه‌ها)
    # run_source_file(source_path)
    
    # روش 2: اجرا به عنوان فرآیند جداگانه (پایدارتر)
    # win.after(500 , lambda:win.destroy())
    win.after(700 , lambda:run_with_subprocess(source_path))
    
    
    


BG = "#F6F5EE"
def UI ():
    global win
    win = Tk()
    win.iconbitmap("icons/ICO/emblem-system.ico")
    win.title("Launcher v1.0.0")

    winX=int(     (win.winfo_screenwidth()/2) - (380/2)         )
    winY=int(     (win.winfo_screenheight()/2) - (185/2)-80     )
    WinW=int(380)
    WinH=int(185)


    win.geometry(f"{WinW}x{WinH}+{winX}+{winY}")
    win.resizable(0,0)
    win.config(bg=BG)
    win.update()
    print(win.winfo_width() ,win.winfo_height())
    print(win.winfo_screenwidth() , win.winfo_screenheight() , )

if __name__ == "__main__":
    import platform

    def detect_windows_version():
        sys_name = platform.system()
        if sys_name != "Windows":
            return f"سیستم ویندوز نیست: {sys_name}"
        
        # روش دقیق‌تر برای گرفتن نسخه اصلی ویندوز
        version = platform.win32_ver()[0]  # خروجی: '7', '8', '10', '11'
        
        if version == '7':
            Update.Update.WinW = 480
            Update.Update.WinH = 470
            R = subprocess.run(
            [sys.executable, "-m", "pip", "install", "Pillow , requests" ],
            capture_output=True,
            text=True,
            timeout=300  # 5 minutes timeout
            )
            print(R)


            # Update.Update.ShowUpdateWindow()
        else:
            UI ()
            return f"این سیستم ویندوز {version} است."

    print(detect_windows_version())
    print(123)
    



# Header
ttk.Label(win, padding=5, text="Source Code Launcher", foreground="Orange", background="#FFFAC9", font=("Tahoma", 16, 'bold'), anchor='center').pack(fill=X)

# App Version
AppVersion = ttk.Label(win, text=f"App version: checking...", foreground="Blue", font=("Consolas", 12), anchor='w', background=BG)
AppVersion.pack(fill=X, padx=10, pady=(20, 0))
AppVersion.after(2000, lambda: AppVersion.config(text=f"App version: {VarS._APP_VERSION_}"))

# File path
FrameF = Frame(win, background=BG)
FrameF.pack(fill=X, padx=10, pady=10)

RunFileLable = Label(FrameF, text="File path: ", font=("Consolas", 12), anchor='w', background=BG)
RunFileLable.pack(side="left" ,)

D = picTk("icons/ICO/run.ico" , (28,28))
RunFileButton = Button(FrameF , bd=0 , image=D , background=BG , command=run_source)
RunFileButton.pack(side='right'  )

RunFileEntry = Text(FrameF, font=("Consolas", 12), height=0, padx=5, pady=2)
RunFileEntry.pack(side="left", fill='x', expand=1, padx=(0,5))
RunFileEntry.after(2200, lambda: RunFileEntry.insert(END, VarS._MAIN_FILE_NAME_))
# RunFileEntry.after(2210, lambda: RunFileEntry.config(state='disabled'))



# Buttons
FrameB = Frame(win, background=BG)
FrameB.pack(fill=X, padx=10, pady=10, side='bottom')


A = picTk('icons/system-search.png', (20, 20))
B = picTk('icons/view-refresh.png', (20, 20))
C = picTk('icons/utilities-terminal.png', (20, 20))

ChackFilesButton = ttk.Button(FrameB, padding=3, text="Check Files", image=A, compound='left', command=check_files)
ChackFilesButton.pack(side="left", fill='both', expand=1, padx=2)

UpdateAppButton = ttk.Button(FrameB, padding=3, text="Update App", image=B, compound='left', command=update_app)
UpdateAppButton.pack(side="left", fill='both', expand=1, padx=2)

InstallLibsButton = ttk.Button(FrameB, padding=3, text="Install Libs", image=C, compound='left' , command=install_libs) #, command=run_source
InstallLibsButton.pack(side="left", fill='both', expand=1, padx=2)

win.mainloop()




# Launcher.py END