# main.py





# ============================================
# Libraries
# ============================================
from tkinter import ttk , messagebox
from tkinter import *
from CTkMessagebox import *
from customtkinter import *
from PIL import Image
from CTkScrollableDropdown import *
from InfoWindow import show_Info_Window
from SummaryWindow import show_Summary_Window
from FuncS import *
import VarS
import re
import subprocess
import os
import threading  # <--- برای اجرای غیرهمزمان
import time
import jdatetime


now_shamsi = jdatetime.datetime.now()
print(now_shamsi)  # 1405-05-02 14:30:45

new_date = now_shamsi.replace(year=now_shamsi.year + 1180)
print(new_date.strftime("%Y/%m/%d %H:%M"))  # 2585/05/02 14:30

# ============================================
# Variables
# ============================================
UserHomePath = os.path.expanduser("~")



ffmpegPath = 'engin/bin/ffmpeg.exe'  # مسیر فایل ffmpeg.exe


inputFilePath = ""
outputFolderPath = f'{os.path.join(UserHomePath, "Videos", "ILIA VideoConvertor Output")}\\'
outputFileName = f'VID_{new_date.strftime("%Y%m%d%H%M%S")}'
output_videoBitrate = ""
output_videoResolution = ""
output_videoFramerate = ""
output_videoCodec = ""
output_videoFormat = "MP4"
output_videoPreset = ""
output_audioBitrate = ""
output_audioSampleRate = ""
output_audioChannels = ""
output_audioCodec = ""

# متغیرهای کنترل ترد (برای اجرای غیرهمزمان)
conversion_thread = None
is_converting = False

# ============================================
# Lists & Dictionaries
# ============================================
FramerateList = ["24", "25", "30", "50", "60", "90", "120"]

VideoCodecList = [
    "libx264 (H.264)",
    "libx265 (H.265 / HEVC)",
    "libvpx-vp9 (VP9)",
    "libsvtav1 (AV1)",
    "mpeg4 (MPEG-4 / Xvid)",
    "prores_ks (Apple ProRes)",
    "dnxhd (Avid DNxHD)",
    "ffv1 (FFV1 Lossless)",
    "gif (GIF Animation)",
    "mjpeg (Motion JPEG)"
]

AudioCodecList = [
    "aac (AAC)",
    "libmp3lame (MP3)",
    "libopus (Opus)",
    "libvorbis (Vorbis)",
    "flac (FLAC)",
    "alac (ALAC)",
    "ac3 (Dolby Digital)",
    "eac3 (Dolby Digital Plus)",
    "pcm_s16le (WAV)",
    "wmav2 (WMA)"
]

# دیکشنری سازگاری کدک با فرمت‌ها
CODEC_TO_FORMAT = {
    "libx264": ["mp4", "mkv", "mov", "avi", "ts", "flv", "m4v", "3gp"],
    "libx265": ["mp4", "mkv", "mov", "ts"],
    "libvpx-vp9": ["webm", "mkv"],
    "libsvtav1": ["mp4", "mkv", "webm"],
    "mpeg4": ["avi", "mp4", "mkv"],
    "prores_ks": ["mov", "mkv"],
    "dnxhd": ["mov", "mkv"],
    "ffv1": ["mkv", "avi"],
    "gif": ["gif"],
    "mjpeg": ["avi", "mov", "mkv"]
}

# دیکشنری فرمت به کدک‌های پیشنهادی
FORMAT_TO_CODEC = {
    "MP4": ["libx264", "libx265", "libsvtav1", "mpeg4"],
    "MKV": ["libx264", "libx265", "libvpx-vp9", "libsvtav1", "mpeg4", "prores_ks", "dnxhd", "ffv1", "mjpeg"],
    "MOV": ["libx264", "libx265", "prores_ks", "dnxhd", "mjpeg"],
    "AVI": ["libx264", "mpeg4", "ffv1", "mjpeg"],
    "WEBM": ["libvpx-vp9", "libsvtav1"],
    "FLV": ["libx264"],
    "GIF": ["gif"],
    "MPEG": ["mpeg4"],
    "TS": ["libx264", "libx265"],
    "M4V": ["libx264"],
    "3GP": ["libx264"],
    "OGV": ["libvpx-vp9"]
}

PresetList = ["ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"]

ChannelsList = ['Mono', 'Stereo', "5.1 Surround"]


# ============================================
# Functions
# ============================================

# function to load the image and resize it to the given size
def pic(path, size=(64, 64)):
    picture = CTkImage(Image.open(path), size=size)
    return picture

def showFileDialog():
    global inputFilePath
    filePath = Get_input_fileDialog()
    inputFilePath = filePath
    win.title(filePath)

def showFolderDialog():
    global outputFolderPath
    outputFolderPath = Get_output_folderDialog()
    outputPath.configure(text=f"{outputFolderPath}{outputFileName}.{output_videoFormat}")

def update_output_filename(filename):
    global outputFileName , output_videoFormat

    Entry_Text_UP = str(filename).upper()

    if Entry_Text_UP.endswith(".MP4") : 
        File_Format_Combo.set("MP4") 
        output_videoFormat = "MP4"
        outputFileName = filename
        outputPath.configure(text=f"{outputFolderPath}{outputFileName}")
    else:

        outputFileName = filename
        outputPath.configure(text=f"{outputFolderPath}{outputFileName}.{output_videoFormat}")

    


def update_output_format(choice):
    global output_videoFormat
    File_Format_Combo.set(choice)
    output_videoFormat = choice
    outputPath.configure(text=f"{outputFolderPath}{outputFileName}.{output_videoFormat}")
    print(f"[ log ]   Stored value: {output_videoFormat}")

def openPath (file_path):
    """
    اگر فایل وجود داشت: پوشه را باز کرده و فایل را هایلایت می‌کند
    اگر فایل وجود نداشت: فقط خود پوشه را باز می‌کند
    """
    # تبدیل به مسیر مطلق و فرمت ویندوز
    file_path = os.path.abspath(file_path)
    file_path = os.path.normpath(file_path)
    
    # گرفتن مسیر پوشه
    folder_path = os.path.dirname(file_path)
    
    # بررسی وجود پوشه
    if not os.path.exists(folder_path):
        print(f"❌ پوشه '{folder_path}' وجود ندارد!")
        return False
    
    # بررسی وجود فایل
    if os.path.exists(file_path) and not os.path.isdir(file_path):
        # فایل وجود دارد → باز کردن پوشه با فایل انتخاب شده
        print(f"✅ فایل پیدا شد: {os.path.basename(file_path)}")
        print(f"📁 باز کردن پوشه: {folder_path}")
        try:
            subprocess.run(['explorer', '/select,', file_path])
            return True
        except Exception as e:
            print(f"❌ خطا در باز کردن: {e}")
            # اگر خطا داد، حداقل پوشه را باز کن
            os.startfile(folder_path)
            return True
    else:
        # فایل وجود ندارد → فقط پوشه را باز کن
        print(f"⚠️ فایل '{os.path.basename(file_path)}' پیدا نشد!")
        print(f"📁 فقط پوشه باز می‌شود: {folder_path}")
        try:
            os.startfile(folder_path)
            return True
        except Exception as e:
            print(f"❌ خطا در باز کردن پوشه: {e}")
            return False


def start_convert():
    """تابع اصلی که با کلیک روی دکمه Convert صدا زده می‌شود"""
    global output_videoBitrate, output_videoResolution, output_videoFramerate, output_videoCodec, output_videoFormat, output_videoPreset
    global output_audioBitrate, output_audioSampleRate, output_audioChannels, output_audioCodec
    global is_converting, conversion_thread

    # اگر در حال اجراست، دوباره شروع نکن
    if is_converting:
        print("⚠️ در حال حاضر یک تبدیل در حال اجراست!")
        return

    # گرفتن مقادیر از UI
    output_videoBitrate = Vid_Bitrate_Entey.get()
    output_videoResolution = f"{Vid_Resolution_W_Entey.get()}x{Vid_Resolution_H_Entey.get()}"
    output_videoFramerate = Vid_Framerate_Combo.get()
    output_videoCodec = (re.sub(r'\([^)]*\)', '', re.sub(r'\s+', '', Vid_Codec_Combo.get())))
    output_videoFormat = File_Format_Combo.get()
    output_videoPreset = File_Preset_Combo.get()
    output_audioBitrate = Aud_Bitrate_Entey.get()
    output_audioSampleRate = Aud_SampleRate_Entey.get()
    output_audioChannels = Aud_Channels_Combo.get()
    output_audioCodec = (re.sub(r'\([^)]*\)', '', re.sub(r'\s+', '', Aud_Codec_Combo.get())))

    # چاپ تنظیمات در کنسول
    print("\n" + "="*60)
    print("[ log ]   Starting conversion with settings:")
    print(f"Input File:          ", inputFilePath)
    print(f"Output Folder:       ", outputFolderPath)
    print(f"Output File Name:    ", outputFileName)
    print(f"Output Video Format: ", output_videoFormat)
    print(f"Video Bitrate:       ", output_videoBitrate)
    print(f"Video Resolution:    ", output_videoResolution)
    print(f"Video Framerate:     ", output_videoFramerate)
    print(f"Video Codec:         ", output_videoCodec)
    print(f"Video Preset:        ", output_videoPreset)
    print(f"Audio Bitrate:       ", output_audioBitrate)
    print(f"Audio Sample Rate:   ", output_audioSampleRate)
    print(f"Audio Channels:      ", output_audioChannels)
    print(f"Audio Codec:         ", output_audioCodec)
    print("="*60 + "\n")

    oputputFileInfo = {
        "File Path": f"{outputFolderPath}/{outputFileName}.{output_videoFormat}",
        "File Name": outputFileName,
        "Video Format": output_videoFormat,
        "Video Bitrate": output_videoBitrate,
        "Video Resolution": output_videoResolution,
        "Video Framerate": output_videoFramerate,
        "Video Codec": output_videoCodec,
        "Video Preset": output_videoPreset,
        "Audio Bitrate": output_audioBitrate,
        "Audio Sample Rate": output_audioSampleRate,
        "Audio Channels": output_audioChannels,
        "Audio Codec": output_audioCodec

    }


    if Aud_Bitrate_Entey.get() and Vid_Bitrate_Entey.get() and Vid_Resolution_W_Entey.get() and Vid_Resolution_H_Entey.get() :
        # غیرفعال کردن دکمه Start
        # Start_Convert_Button.configure(state="disabled", text="⏳ Converting...")
        # win.withdraw()
        show_Summary_Window(oputputFileInfo , inputFilePath)
    
    elif inputFilePath == "" :
        msg = CTkMessagebox(title="Warning Message!",  message="You have not selected an input file!", icon="warning", option_1="Cancel" , font=("Tahoma",16) , fade_in_duration=90 , sound=1 )

    else:
        msg = CTkMessagebox(title="Warning Message!",  message="Please enter all values ​​for all sections.", icon="warning", option_1="Cancel" , font=("Tahoma",16) , fade_in_duration=90 , sound=1 )
    # win.deiconify()
    # شروع ترد جدید برای تبدیل
    # is_converting = True
    # conversion_thread = threading.Thread(target=show_Summary_Window, daemon=True)
    # conversion_thread.start()

# ============================================
# Window Settings & UI
# ============================================
try:
    with open("AppScalingFix", "r", encoding="utf-8") as file:
        File = file.readline()
        print("File ",File)
        content =  ''.join(filter(str.isdigit, File ))
        print(content)
        if int(content) < 80 : content = 80
        if int(content) > 200: content = 200
        new_scaling_float = int(content) / 100


        

        if content != "100" :
            S = Tk()
            if "." in File :
                Label(S , text="Error in 'AppScalingFix' file. ( line [1] )" , font=("consolas",14 , 'bold') , fg="#FF0000" ,bg='#000000', anchor="w").pack(fill=X , padx=10) 
                Label(S , text="Set Sclaing value to defualt" , font=("consolas",14 , 'bold') , fg="#FFFF00" ,bg='#000000', anchor="w").pack(fill=X , padx=10) 
                content = "100"
                new_scaling_float = 1


            
            S.iconbitmap("icons/ICO/DisplayX.ico")
            S.configure(bg="#000000")
            S.title(f"AppScalingFix [ Set Scaling: {new_scaling_float} ]")
            S.resizable(False, False)
            S.protocol("WM_DELETE_WINDOW", lambda:print("wait to finish progress."))


            # S.geometry(f"{int(350*new_scaling_float)}x{int(150*new_scaling_float)}")
            S.geometry(f"460x260")

            set_widget_scaling(new_scaling_float)
            print("Set Scaling: ", new_scaling_float)
            VarS._SCALE_= new_scaling_float
            S.after(500 , lambda: Label(S , text=f"Set app scle to {content}%" , font=("consolas",14 , 'bold') , fg='#00FF00' ,bg='#000000', anchor="w").pack(fill=X , padx=10) )
            S.after(600 , lambda: Label(S , text=f"Chaingin all widgets size..." , font=("consolas",14 , 'bold') , fg='#00FF00' ,bg='#000000', anchor="w").pack(fill=X , padx=10) )

            VarS._MAIN_WINDOW_SUZE_ = f"{int(705*new_scaling_float)}x{int(555*new_scaling_float)}"
            S.after(700 , lambda: Label(S , text=f"Set app main window size to {VarS._MAIN_WINDOW_SUZE_}" , font=("consolas",14 , 'bold') , fg='#00FF00' ,bg='#000000', anchor="w").pack(fill=X , padx=10) )
            
            VarS._INFO_WINDOW_SIZE_= f"{int(520*new_scaling_float)}x{int(400*new_scaling_float)}"
            S.after(800 , lambda: Label(S , text=f"Set info window size to {VarS._INFO_WINDOW_SIZE_}" , font=("consolas",14 , 'bold') , fg='#00FF00' ,bg='#000000', anchor="w").pack(fill=X , padx=10) )
            
            VarS._CONVERT_WINDOW_SIZE_= f"{int(860*new_scaling_float)}x{int(660*new_scaling_float)}"
            S.after(900 , lambda: Label(S , text=f"Set convering window size to {VarS._CONVERT_WINDOW_SIZE_}" , font=("consolas",14 , 'bold') , fg='#00FF00' ,bg='#000000', anchor="w").pack(fill=X , padx=10) )

            S.after(2000 , lambda: Label(S , text="\nDone." , font=("consolas",14 , 'bold') , fg="#00FFFF" ,bg='#000000', anchor="w").pack(fill=X , padx=10 ,pady=10, side='bottom') )
    
            
            S.after(4500 , lambda: S.destroy())
            S.mainloop()

except:
    new_scaling_float=1


    




def UI ():
    global win
    win = CTk()
    # win.geometry("705x555")
    win.geometry(f"{int(705*new_scaling_float)}x{int(555*new_scaling_float)}")
    win.title("ILIA Motamed - Video Converter")
    win.resizable(False, False)
    win.configure(fg_color="#FFFFFF")
    win.iconbitmap("icons/ICO/icon.ico")
    set_appearance_mode("light")


    win.update()

if __name__ == "__main__":
    import platform

    def detect_windows_version():
        sys_name = platform.system()
        if sys_name != "Windows":
            return f"سیستم ویندوز نیست: {sys_name}"
        
        # روش دقیق‌تر برای گرفتن نسخه اصلی ویندوز
        version = platform.win32_ver()[0]  # خروجی: '7', '8', '10', '11'
        
        if version == '7':
            Update.WinW = 480
            Update.WinH = 470
            messagebox.showerror("ILIA Motamed - Video Converter" , "This program is not suitable for Windows 7.")
            B = messagebox.askyesno("ILIA Motamed - Video Converter", "There may be a version for your system. Would you like to go to the download section?")
            if B :
                import Update
                R = subprocess.run(
                [sys.executable, "-m", "pip", "install", "Pillow , requests" ],
                capture_output=True,
                text=True,
                timeout=300  # 5 minutes timeout
                )
                print(R)


                Update.ShowUpdateWindow()
        else:
            UI ()
            return f"این سیستم ویندوز {version} است."

    print(detect_windows_version())
    print(123)
    



# ============================================
# Title Frame
# ============================================
Tile_Frame = CTkFrame(win, fg_color="#03A600", height=40, corner_radius=0)
Tile_Frame.pack(fill=X, padx=0, pady=0)

App_Lable = CTkLabel(Tile_Frame, text=" Video Format Convertor", bg_color="transparent", text_color="#FFFFFF", font=("", 25), height=40, anchor='w')
App_Lable.pack(side=LEFT, padx=(5, 0), pady=(0, 0))

Info_Button = CTkButton(Tile_Frame, text="", image=pic('icons/info0.png', (32, 32)), width=0, height=0, fg_color='transparent', hover=False, command=lambda: show_Info_Window(win))
Info_Button.pack(side=RIGHT, padx=(0, 1), pady=(0, 0))

# ============================================
# Input / Output Frame
# ============================================
IO_Frame = LabelFrame(win, text="Input / Output", height=100, font=('Arial', 12, 'bold'))
IO_Frame.pack(fill=X, padx=5, pady=5)

Input_File_Button = CTkButton(IO_Frame, text="Input File ", width=130, height=55, font=("", 18), image=pic("icons/file0.png", (40, 40)), compound=LEFT, command=showFileDialog)
Input_File_Button.pack(side=LEFT, padx=(10, 5), pady=(5, 10))

Output_Folder_Button = CTkButton(IO_Frame, text="Output Folder ", width=130, height=55, font=("", 18), image=pic("icons/folder0.png", (40, 40)), compound=LEFT, command=showFolderDialog)
Output_Folder_Button.pack(side=LEFT, padx=5, pady=(5, 10))

Output_Folder_Entry = CTkEntry(IO_Frame, placeholder_text="Enter the Output File Name", height=55, font=("Tahoma", 18))
Output_Folder_Entry.pack(fill=X, expand=1, side=LEFT, padx=(5, 10), pady=(5, 10))
Output_Folder_Entry.bind("<KeyRelease>", lambda event: update_output_filename(Output_Folder_Entry.get()))

# ============================================
# Video Settings Frame
# ============================================
Video_Settings_Frame = LabelFrame(win, text="Video Settings", height=100, font=('Arial', 12, 'bold'))
Video_Settings_Frame.pack(fill=X, padx=5, pady=5)

Video_Settings_Frame.grid_columnconfigure(1, weight=0)
Video_Settings_Frame.grid_columnconfigure(2, weight=1)
Video_Settings_Frame.grid_rowconfigure(0, weight=1)

# Bitrate
Video_Bitrate_FRM = CTkFrame(Video_Settings_Frame, fg_color="transparent", height=60)
Video_Bitrate_FRM.grid(row=1, column=1, sticky="nsew", padx=5, pady=10)

Vid_Bitrate_Lable = CTkLabel(Video_Bitrate_FRM, text="Bitrate:       ", font=("", 18), anchor='w')
Vid_Bitrate_Lable.pack(side=LEFT, padx=(5, 0))
Vid_Bitrate_Entey = CTkEntry(Video_Bitrate_FRM, placeholder_text="Enter the Bitrate", height=40, font=("", 18), width=200)
Vid_Bitrate_Entey.pack(side=LEFT, fill=X, expand=1, padx=(0, 5))

# Resolution
Video_Resolution_FRM = CTkFrame(Video_Settings_Frame, fg_color="transparent", height=60)
Video_Resolution_FRM.grid(row=2, column=1, sticky="nsew", padx=5, pady=10)

Vid_Resolution_Lable = CTkLabel(Video_Resolution_FRM, text="Resolution: ", font=("", 18), anchor='w')
Vid_Resolution_Lable.pack(side=LEFT, padx=(5, 0))
Vid_Resolution_W_Entey = CTkEntry(Video_Resolution_FRM, placeholder_text="Width", height=40, font=("", 18), width=90, justify='center')
Vid_Resolution_W_Entey.pack(side=LEFT, fill=X, expand=1, padx=0)
Vid_Resolution_X_Lable = CTkLabel(Video_Resolution_FRM, text=" ✕ ", font=("consolas", 17, "bold"))
Vid_Resolution_X_Lable.pack(side=LEFT)
Vid_Resolution_H_Entey = CTkEntry(Video_Resolution_FRM, placeholder_text="Height", height=40, font=("", 18), width=90, justify='center')
Vid_Resolution_H_Entey.pack(side=LEFT, fill=X, expand=1, padx=(0, 5))

# Framerate
Video_Framerate_FRM = CTkFrame(Video_Settings_Frame, fg_color="transparent", height=60)
Video_Framerate_FRM.grid(row=2, column=2, sticky="nsew", padx=5, pady=10)

Vid_Framerate_Lable = CTkLabel(Video_Framerate_FRM, text="Framerate: ", font=("", 18), anchor='w')
Vid_Framerate_Lable.pack(side=LEFT, padx=(5, 0))
Vid_Framerate_Combo = CTkComboBox(Video_Framerate_FRM, height=40, font=("", 18))
Vid_Framerate_Combo.pack(side=LEFT, fill=X, expand=1, padx=(0, 5))
Vid_Framerate_Combo.set("30")

CTkScrollableDropdown(Vid_Framerate_Combo, values=FramerateList, justify="left", button_color="transparent", width=260, frame_corner_radius=8, button_height=30, font=("", 15), hover_color="#3B8ED0", alpha=0.93)

# Codec
Video_Codec_FRM = CTkFrame(Video_Settings_Frame, fg_color="transparent", height=60)
Video_Codec_FRM.grid(row=1, column=2, sticky="nsew", padx=5, pady=10)

Vid_Codec_Lable = CTkLabel(Video_Codec_FRM, text="Codec:       ", font=("", 18), anchor='w')
Vid_Codec_Lable.pack(side=LEFT, padx=(5, 0))
Vid_Codec_Combo = CTkOptionMenu(Video_Codec_FRM, height=40, font=("", 18), width=260)
Vid_Codec_Combo.pack(side=LEFT, fill=X, expand=1, padx=(0, 5))
Vid_Codec_Combo.set(VideoCodecList[0])

CTkScrollableDropdown(Vid_Codec_Combo, values=VideoCodecList, justify="left", button_color="transparent", width=260, frame_corner_radius=8, button_height=30, font=("", 15), hover_color="#3B8ED0", alpha=0.93)

# ============================================
# Audio Settings Frame
# ============================================
Audio_Settings_Frame = LabelFrame(win, text="Audio Settings", height=100, font=('Arial', 12, 'bold'))
Audio_Settings_Frame.pack(fill=X, padx=5, pady=5)

Audio_Settings_Frame.grid_columnconfigure(1, weight=0)
Audio_Settings_Frame.grid_columnconfigure(2, weight=1)
Audio_Settings_Frame.grid_rowconfigure(0, weight=1)

# Bitrate
Audio_Bitrate_FRM = CTkFrame(Audio_Settings_Frame, fg_color="transparent", height=60)
Audio_Bitrate_FRM.grid(row=1, column=1, sticky="nsew", padx=5, pady=10)

Aud_Bitrate_Lable = CTkLabel(Audio_Bitrate_FRM, text="Bitrate:          ", font=("", 18), anchor='w')
Aud_Bitrate_Lable.pack(side=LEFT, padx=(5, 0))
Aud_Bitrate_Entey = CTkEntry(Audio_Bitrate_FRM, placeholder_text="Enter the Bitrate", height=40, font=("", 18), width=200)
Aud_Bitrate_Entey.pack(side=LEFT, fill=X, expand=1, padx=(0, 5))

# Sample Rate
Audio_SampleRate_FRM = CTkFrame(Audio_Settings_Frame, fg_color="transparent", height=60)
Audio_SampleRate_FRM.grid(row=2, column=1, sticky="nsew", padx=5, pady=10)

Aud_SampleRate_Lable = CTkLabel(Audio_SampleRate_FRM, text="SampleRate: ", font=("", 18), anchor='w')
Aud_SampleRate_Lable.pack(side=LEFT, padx=(5, 0))
Aud_SampleRate_Entey = CTkEntry(Audio_SampleRate_FRM, placeholder_text="Enter the Sample Rate", height=40, font=("", 18), width=200)
Aud_SampleRate_Entey.pack(side=LEFT, fill=X, expand=1, padx=(0, 5))

# Audio Channels
Audio_Channels_FRM = CTkFrame(Audio_Settings_Frame, fg_color="transparent", height=60)
Audio_Channels_FRM.grid(row=2, column=2, sticky="nsew", padx=5, pady=10)

Aud_Channels_Lable = CTkLabel(Audio_Channels_FRM, text="Channels:   ", font=("", 18), anchor='w')
Aud_Channels_Lable.pack(side=LEFT, padx=(5, 0))
Aud_Channels_Combo = CTkOptionMenu(Audio_Channels_FRM, height=40, font=("", 18))
Aud_Channels_Combo.pack(side=LEFT, fill=X, expand=1, padx=(0, 5))
Aud_Channels_Combo.set(ChannelsList[0])

CTkScrollableDropdown(Aud_Channels_Combo, values=ChannelsList, justify="left", button_color="transparent", width=260, frame_corner_radius=8, button_height=30, font=("", 15), hover_color="#3B8ED0", alpha=0.93, scrollbar=False)

# Codec
Audio_Codec_FRM = CTkFrame(Audio_Settings_Frame, fg_color="transparent", height=60)
Audio_Codec_FRM.grid(row=1, column=2, sticky="nsew", padx=5, pady=10)

Aud_Codec_Lable = CTkLabel(Audio_Codec_FRM, text="Codec:       ", font=("", 18), anchor='w')
Aud_Codec_Lable.pack(side=LEFT, padx=(5, 0))
Aud_Codec_Combo = CTkOptionMenu(Audio_Codec_FRM, height=40, font=("", 18), width=260)
Aud_Codec_Combo.pack(side=LEFT, fill=X, expand=1, padx=(0, 5))
Aud_Codec_Combo.set(AudioCodecList[0])

CTkScrollableDropdown(Aud_Codec_Combo, values=AudioCodecList, justify="left", button_color="transparent", width=260, frame_corner_radius=8, button_height=30, font=("", 15), hover_color="#3B8ED0", alpha=0.93)

# ============================================
# Convert Settings Frame
# ============================================
Convert_Settings_Frame = LabelFrame(win, text="Convert Settings", height=100, font=('Arial', 12, 'bold'))
Convert_Settings_Frame.pack(fill=BOTH, expand=1, padx=5, pady=5)

Convert_Settings_Frame.grid_columnconfigure(1, weight=0)
Convert_Settings_Frame.grid_columnconfigure(2, weight=1)
Convert_Settings_Frame.grid_rowconfigure(0, weight=1)

File_Format_Lable = CTkLabel(Convert_Settings_Frame, text=" Format: ", font=("", 18), anchor='w')
File_Format_Lable.pack(side=LEFT, padx=(5, 0))
File_Format_Combo = CTkOptionMenu(Convert_Settings_Frame, height=40, font=("", 18), width=160)
File_Format_Combo.pack(side=LEFT, padx=(0, 20))
File_Format_Combo.set(list(FORMAT_TO_CODEC.keys())[0])
CTkScrollableDropdown(File_Format_Combo, values=FORMAT_TO_CODEC.keys(), justify="left", button_color="transparent", width=160, frame_corner_radius=8, button_height=30, font=("", 15), hover_color="#3B8ED0", height=150, alpha=0.93, command=update_output_format)

File_Preset_Lable = CTkLabel(Convert_Settings_Frame, text=" Preset: ", font=("", 18), anchor='w')
File_Preset_Lable.pack(side=LEFT, padx=(5, 0))
File_Preset_Combo = CTkOptionMenu(Convert_Settings_Frame, height=40, font=("", 18), width=160)
File_Preset_Combo.pack(side=LEFT, padx=(0, 10))
File_Preset_Combo.set("medium")
CTkScrollableDropdown(File_Preset_Combo, values=PresetList, justify="left", button_color="transparent", width=160, frame_corner_radius=8, button_height=30, font=("", 15), hover_color="#3B8ED0", height=150, alpha=0.93)

Start_Convert_Button = CTkButton(Convert_Settings_Frame, text=" Convert ", width=130, height=43, font=("", 18), compound=LEFT, fg_color="#03A600", hover_color="Green", image=pic('icons/convert0.png', (20, 20)), command=start_convert)
Start_Convert_Button.pack(side=RIGHT, padx=(40, 10), pady=(5, 5))

# ============================================
# Status Frame (پایین صفحه)
# ============================================
Status_Frame = CTkFrame(win, fg_color="transparent", height=20)
Status_Frame.pack(fill=X, side=BOTTOM, padx=0, pady=0)

outputPathLabel = CTkLabel(Status_Frame, text="Output File: ", font=("", 12, 'bold'), anchor='w')
outputPathLabel.pack(side=LEFT, padx=(7, 0))
# file_path = os.path.join(UserHomePath, "Videos", "ILIA VideoConvertor Output", "NewVideo.mp4")
outputPath = CTkLabel(Status_Frame, text=outputFolderPath, font=("", 12), anchor='w')
outputPath.pack(side=LEFT, padx=(1, 1))
openOutputPath = CTkButton(Status_Frame, text="", image=pic('icons/folder.png', (15, 15)), width=0, height=0, fg_color='transparent', hover=False , command=lambda:openPath(outputPath.cget('text')))
openOutputPath.pack(side=RIGHT, padx=(0, 7))

# ============================================
# اجرای برنامه
# ============================================
win.mainloop()





# main.py END