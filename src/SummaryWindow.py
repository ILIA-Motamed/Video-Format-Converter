# SummaryWindow.py

from tkinter import ttk
from tkinter import *
from customtkinter import *
from FuncS import pic
import VarS
from GetVideoInfo import *
import os
import subprocess
import threading
import time
import re
from ShowCode import show_Code_Window


show = False
is_converting = False
total_duration = None
input_info = None
start_time = None

# ارجاع به ویجت‌ها برای به‌روزرسانی
progress_bar = None
percent_button = None
elapsed_label = None
remaining_label = None


def on_closing():
    global show
    show = False
    win.destroy()


def build_ffmpeg_command(inputFilePath, outputFolderPath, outputFileName,
                         output_videoFormat, output_videoBitrate,
                         output_videoResolution, output_videoFramerate,
                         output_videoCodec, output_videoPreset,
                         output_audioBitrate, output_audioSampleRate,
                         output_audioChannels, output_audioCodec,
                         ffmpegPath="bin/ffmpeg.exe"):
    # ساخت مسیر کامل خروجی
    # outputFilePath = os.path.join(outputFolderPath, f"{outputFileName}.{output_videoFormat.lower()}")
    outputFilePath = f"{outputFolderPath}/{outputFileName}.{output_videoFormat.lower()}"

    # جدا کردن عرض و ارتفاع از Resolution
    try:
        width, height = output_videoResolution.split('x')
        scale_filter = f"scale={width}:{height}"
    except:
        scale_filter = ""

    # تبدیل Channels به عدد
    channels_map = {
        "Mono": "1",
        "Stereo": "2",
        "5.1 Surround": "6"
    }
    audio_channels = channels_map.get(output_audioChannels, "2")

    # ساخت لیست دستور FFmpeg
    command = [
        ffmpegPath,
        "-i", inputFilePath,
        "-c:v", output_videoCodec,
        "-b:v", f"{output_videoBitrate}k",
        "-vf", scale_filter,
        "-r", output_videoFramerate,
        "-preset", output_videoPreset,
        "-c:a", output_audioCodec,
        "-b:a", f"{output_audioBitrate}k",
        "-ar", str(output_audioSampleRate),
        "-ac", audio_channels,
        "-y",
        outputFilePath
    ]

    print("\n" + "="*60)
    print("🔧 FFmpeg Command:")
    print(" ".join(command))
    print("="*60 + "\n")

    return command, outputFilePath


def fill_table_with_info(OutputInfo, InputPath):
    global total_duration, input_info
    if InputPath:
        info = get_video_info_ffprobe(InputPath)
        input_info = info
        total_duration = info['duration']  # مدت زمان کل بر حسب ثانیه

        I_FilePath.insert(END, InputPath)
        I_FileName.insert(END, info.get('file_name', 'N/A'))
        I_VideoBitrate.insert(END, info['video_bitrate_str'])
        I_VideoResolution.insert(END, info['video_resolution'])
        I_VideoFramerate.insert(END, format_framerate(info["video_framerate"]))
        I_VideoCodec.insert(END, info["video_codec"])
        I_AudioBitrate.insert(END, info.get('audio_bitrate', 'N/A'))
        I_AudioSampleRate.insert(END, f"{info['audio_sample_rate']} Hz")
        I_AudioChannels.insert(END, format_channels(info['audio_channels']))
        I_AudioCodec.insert(END, info['audio_codec'])
        I_FileSize.insert(END, format_file_size(info['file_size']))

    O_FilePath.insert(END, OutputInfo["File Path"])
    O_FileName.insert(END, f"{OutputInfo['File Name']}.{OutputInfo['Video Format']}")
    O_VideoBitrate.insert(END, f"{OutputInfo['Video Bitrate']} kb/s")
    O_VideoResolution.insert(END, OutputInfo["Video Resolution"])
    O_VideoFramerate.insert(END, f"{OutputInfo['Video Framerate']} fps")
    O_VideoCodec.insert(END, OutputInfo["Video Codec"])
    O_AudioBitrate.insert(END, f"{OutputInfo['Audio Bitrate']} kb/s")
    O_AudioSampleRate.insert(END, f"{OutputInfo['Audio Sample Rate']} Hz")
    O_AudioChannels.insert(END, OutputInfo['Audio Channels'])
    O_AudioCodec.insert(END, OutputInfo['Audio Codec'])


def update_gui(progress, elapsed_sec, remaining_sec=None):
    """به‌روزرسانی ویجت‌ها در ترد اصلی"""
    if progress_bar:
        progress_bar.set(progress)

    if percent_button:
        percent_button.configure(text=f"{int(progress * 100)}%")

    if elapsed_label:
        elapsed_label.configure(text=f"Elapsed time: {time.strftime('%H:%M:%S', time.gmtime(elapsed_sec))}")

    if remaining_label and remaining_sec is not None:
        remaining_label.configure(text=f"Time left: {time.strftime('%H:%M:%S', time.gmtime(remaining_sec))}")


def run_conversion():
    global is_converting, start_time

    try:
        # دریافت مسیر فایل ورودی
        input_path = I_FilePath.get("1.0", END).strip()

        # دریافت مسیر فایل خروجی (کامل) از ویجت O_FilePath
        output_full_path = O_FilePath.get("1.0", END).strip()
        # استخراج پوشه و نام فایل از مسیر کامل
        output_folder = os.path.dirname(output_full_path)
        output_filename_with_ext = os.path.basename(output_full_path)

        # اگر پوشه خروجی وجود ندارد، ایجاد کن
        if output_folder and not os.path.exists(output_folder):
            os.makedirs(output_folder, exist_ok=True)

        # جدا کردن نام پایه و پسوند از نام فایل
        base_name, ext = os.path.splitext(output_filename_with_ext)
        output_video_format = ext.lstrip('.') if ext else 'mp4'

        # پارامترهای خروجی (از ویجت‌های جدول)
        video_bitrate = O_VideoBitrate.get("1.0", END).strip().replace(" kb/s", "")
        video_resolution = O_VideoResolution.get("1.0", END).strip()
        video_framerate = O_VideoFramerate.get("1.0", END).strip().replace(" fps", "")
        video_codec = O_VideoCodec.get("1.0", END).strip()
        audio_bitrate = O_AudioBitrate.get("1.0", END).strip().replace(" kb/s", "")
        audio_sample_rate = O_AudioSampleRate.get("1.0", END).strip().replace(" Hz", "")
        audio_channels = O_AudioChannels.get("1.0", END).strip()
        audio_codec = O_AudioCodec.get("1.0", END).strip()

        preset = "medium"  # یا از تنظیمات کاربر دریافت کنید

        # ساخت دستور FFmpeg با پوشهٔ صحیح و نام پایه
        command, output_path = build_ffmpeg_command(
            input_path, output_folder, base_name,
            output_video_format, video_bitrate,
            video_resolution, video_framerate,
            video_codec, preset,
            audio_bitrate, audio_sample_rate,
            audio_channels, audio_codec
        )

        # اجرای FFmpeg (بقیهٔ کد مانند قبل)
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            errors='replace'
        )

        start_time = time.time()
        last_update_time = start_time
        current_time_sec = 0.0

        while True:
            line = process.stderr.readline()
            if not line and process.poll() is not None:
                break
            if line:
                match = re.search(r'time=(\d{2}):(\d{2}):(\d{2}\.\d+)', line)
                if match:
                    h, m, s = match.groups()
                    current_time_sec = int(h) * 3600 + int(m) * 60 + float(s)
                    if total_duration and total_duration > 0:
                        progress = min(current_time_sec / total_duration, 1.0)
                    else:
                        progress = 0.0
                    elapsed = time.time() - start_time
                    remaining = (total_duration - current_time_sec) * (elapsed / current_time_sec) if current_time_sec > 0 else 0
                    if time.time() - last_update_time >= 0.5:
                        win.after(0, update_gui, progress, elapsed, remaining)
                        last_update_time = time.time()

        if process.returncode == 0:
            win.after(0, update_gui, 1.0, time.time() - start_time, 0)
            def done():
                percent_button.configure(text="Done")
                progress_bar.set(1.0)
                remaining_label.configure(text="Time left: 00:00:00")
            win.after(0, done)
        else:
            win.after(0, lambda: percent_button.configure(text="Error"))

    except Exception as e:
        print(f"❌ خطا در تبدیل: {e}")
        win.after(0, lambda: percent_button.configure(text="Error"))
    finally:
        is_converting = False
        win.after(0, lambda: StartButton.configure(state="normal", text="START"))


def start_conversion():
    global is_converting
    if is_converting:
        return
    is_converting = True
    StartButton.configure(state="disabled", text="Converting...")
    threading.Thread(target=run_conversion, daemon=True).start()


def show_Summary_Window(OutputInfo, InputInfo):
    global show, win
    global I_FilePath, I_FileName, I_VideoBitrate, I_VideoResolution, I_VideoFramerate, I_VideoCodec
    global I_AudioBitrate, I_AudioSampleRate, I_AudioChannels, I_AudioCodec, I_FileSize
    global O_FilePath, O_FileName, O_VideoBitrate, O_VideoResolution, O_VideoFramerate, O_VideoCodec
    global O_AudioBitrate, O_AudioSampleRate, O_AudioChannels, O_AudioCodec, O_FileSize
    global progress_bar, percent_button, elapsed_label, remaining_label, StartButton

    if show == False:
        show = True
        win = CTkToplevel()
        win.title("ILIA Motamed - Video Convertor")
        win.geometry(VarS._CONVERT_WINDOW_SIZE_)
        win.minsize(width=int(650*VarS._SCALE_), height=int(640 * VarS._SCALE_))
        win.after(210, lambda: win.iconbitmap("icons/ICO/convert.ico"))
        set_appearance_mode('light')
        win.protocol("WM_DELETE_WINDOW", on_closing)
        win.attributes('-topmost', True)
        win.update()
        win.after(500, lambda: win.attributes('-topmost', False))

        # ========== هدر ==========
        Tile_Frame = CTkFrame(win, fg_color="#E05D00", height=40, corner_radius=0)
        Tile_Frame.pack(fill=X, padx=0, pady=0)

        App_Lable = CTkLabel(Tile_Frame, text=" Converting", bg_color="transparent",
                             text_color="#FFFFFF", font=("", 25), height=40, anchor='w')
        App_Lable.pack(side=LEFT, padx=(5, 0), pady=(0, 0))

        codeicon = pic('icons/code0.png', (25, 25))

        # ✅ تابع داخلی برای ساخت دستور FFmpeg و ارسال به ShowCode
        def show_ffmpeg_command():
            try:
                # خواندن مقادیر از ویجت‌ها (همانند تابع run_conversion)
                input_path = I_FilePath.get("1.0", END).strip()
                output_full_path = O_FilePath.get("1.0", END).strip()
                output_folder = os.path.dirname(output_full_path)
                output_filename_with_ext = os.path.basename(output_full_path)
                base_name, ext = os.path.splitext(output_filename_with_ext)
                output_video_format = ext.lstrip('.') if ext else 'mp4'

                video_bitrate = O_VideoBitrate.get("1.0", END).strip().replace(" kb/s", "")
                video_resolution = O_VideoResolution.get("1.0", END).strip()
                video_framerate = O_VideoFramerate.get("1.0", END).strip().replace(" fps", "")
                video_codec = O_VideoCodec.get("1.0", END).strip()
                audio_bitrate = O_AudioBitrate.get("1.0", END).strip().replace(" kb/s", "")
                audio_sample_rate = O_AudioSampleRate.get("1.0", END).strip().replace(" Hz", "")
                audio_channels = O_AudioChannels.get("1.0", END).strip()
                audio_codec = O_AudioCodec.get("1.0", END).strip()

                command, _ = build_ffmpeg_command(
                    input_path, output_folder, base_name,
                    output_video_format, video_bitrate,
                    video_resolution, video_framerate,
                    video_codec, "medium",
                    audio_bitrate, audio_sample_rate,
                    audio_channels, audio_codec
                )
                # نمایش دستور در پنجره ShowCode
                show_Code_Window(command)
            except Exception as e:
                print(f"❌ خطا در ساخت دستور: {e}")

        # دکمه کد با تابع اصلاح‌شده
        Code_Button = CTkButton(Tile_Frame, text="", image=codeicon, width=0, height=0,
                                fg_color='transparent', hover=False, command=show_ffmpeg_command)
        Code_Button.pack(side=RIGHT, padx=(0, 4), pady=(0, ))

        # ========== جدول اطلاعات ==========
        Converting_Info = LabelFrame(win, text="Information Summary", height=100,
                                     font=('Arial', 12, 'bold'))
        Converting_Info.pack(fill=X, padx=5, pady=5)

        Converting_Info.grid_columnconfigure(1, weight=0)
        Converting_Info.grid_columnconfigure(2, weight=1)
        Converting_Info.grid_columnconfigure(3, weight=1)
        Converting_Info.grid_rowconfigure(1, weight=1)

        # سطر عنوان
        CTkLabel(Converting_Info, text="Name", font=('Arial', 17, "bold"),
                 text_color="Blue", width=0, fg_color="#F2FC39", height=40)\
            .grid(row=0, column=1, sticky="nsew", padx=(10,1), pady=(10,1))
        CTkLabel(Converting_Info, text="Input File", font=('Arial', 17, "bold"),
                 text_color="Blue", fg_color="#60FF60", height=40)\
            .grid(row=0, column=2, sticky="nsew", padx=(1,1), pady=(10,1))
        CTkLabel(Converting_Info, text="Output File", font=('Arial', 17, "bold"),
                 text_color="Blue", fg_color="#78DDFF", height=40)\
            .grid(row=0, column=3, sticky="nsew", padx=(1,10), pady=(10,1))

        # برچسب‌های سمت چپ
        labels = [
            ("   File Path:  ", 1), ("   File Name:  ", 2),
            ("   Video Bitrate:  ", 3), ("   Video Resolution:  ", 4),
            ("   Video Framerate:  ", 5), ("   Video Codec:  ", 6),
            ("   Audio Bitrate:  ", 7), ("   Audio Sample Rate:  ", 8),
            ("   Audio Channels:  ", 9), ("   Audio Codec:  ", 10)
        
        ]
        for text, row in labels:
            CTkLabel(Converting_Info, text=text, font=('Arial', 15, 'bold'),anchor='w', width=0, fg_color='#F8FF70').grid(row=row, column=1, sticky="nsew", padx=(10,1), pady=1)
            
        CTkLabel(Converting_Info, text="   File Size:  ", font=('Arial', 15, 'bold'),anchor='w', width=0, fg_color='#F8FF70').grid(row=11, column=1, sticky="nsew", padx=(10,1), pady=10)

        # ویجت‌های ورودی (ستون دوم)
        I_FilePath = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=80,
                                corner_radius=0, fg_color='LightGreen')
        I_FilePath.grid(row=1, column=2, sticky="nsew", padx=1, pady=1)

        I_FileName = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                corner_radius=0, fg_color='LightGreen')
        I_FileName.grid(row=2, column=2, sticky="nsew", padx=1, pady=1)

        I_VideoBitrate = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                    corner_radius=0, fg_color='LightGreen')
        I_VideoBitrate.grid(row=3, column=2, sticky="nsew", padx=1, pady=1)

        I_VideoResolution = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                       corner_radius=0, fg_color='LightGreen')
        I_VideoResolution.grid(row=4, column=2, sticky="nsew", padx=1, pady=1)

        I_VideoFramerate = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                      corner_radius=0, fg_color='LightGreen')
        I_VideoFramerate.grid(row=5, column=2, sticky="nsew", padx=1, pady=1)

        I_VideoCodec = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                  corner_radius=0, fg_color='LightGreen')
        I_VideoCodec.grid(row=6, column=2, sticky="nsew", padx=1, pady=1)

        I_AudioBitrate = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                    corner_radius=0, fg_color='LightGreen')
        I_AudioBitrate.grid(row=7, column=2, sticky="nsew", padx=1, pady=1)

        I_AudioSampleRate = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                       corner_radius=0, fg_color='LightGreen')
        I_AudioSampleRate.grid(row=8, column=2, sticky="nsew", padx=1, pady=1)

        I_AudioChannels = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                     corner_radius=0, fg_color='LightGreen')
        I_AudioChannels.grid(row=9, column=2, sticky="nsew", padx=1, pady=1)

        I_AudioCodec = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                  corner_radius=0, fg_color='LightGreen')
        I_AudioCodec.grid(row=10, column=2, sticky="nsew", padx=1, pady=1)

        I_FileSize = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                corner_radius=0, fg_color='LightGreen')
        I_FileSize.grid(row=11, column=2, sticky="nsew", padx=1, pady=(1,10))

        # ویجت‌های خروجی (ستون سوم)
        O_FilePath = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=80,
                                corner_radius=0, fg_color='LightBlue')
        O_FilePath.grid(row=1, column=3, sticky="nsew", padx=(1,10), pady=1)

        O_FileName = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                corner_radius=0, fg_color='LightBlue')
        O_FileName.grid(row=2, column=3, sticky="nsew", padx=(1,10), pady=1)

        O_VideoBitrate = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                    corner_radius=0, fg_color='LightBlue')
        O_VideoBitrate.grid(row=3, column=3, sticky="nsew", padx=(1,10), pady=1)

        O_VideoResolution = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                       corner_radius=0, fg_color='LightBlue')
        O_VideoResolution.grid(row=4, column=3, sticky="nsew", padx=(1,10), pady=1)

        O_VideoFramerate = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                      corner_radius=0, fg_color='LightBlue')
        O_VideoFramerate.grid(row=5, column=3, sticky="nsew", padx=(1,10), pady=1)

        O_VideoCodec = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                  corner_radius=0, fg_color='LightBlue')
        O_VideoCodec.grid(row=6, column=3, sticky="nsew", padx=(1,10), pady=1)

        O_AudioBitrate = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                    corner_radius=0, fg_color='LightBlue')
        O_AudioBitrate.grid(row=7, column=3, sticky="nsew", padx=(1,10), pady=1)

        O_AudioSampleRate = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                       corner_radius=0, fg_color='LightBlue')
        O_AudioSampleRate.grid(row=8, column=3, sticky="nsew", padx=(1,10), pady=1)

        O_AudioChannels = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                     corner_radius=0, fg_color='LightBlue')
        O_AudioChannels.grid(row=9, column=3, sticky="nsew", padx=(1,10), pady=1)

        O_AudioCodec = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                  corner_radius=0, fg_color='LightBlue')
        O_AudioCodec.grid(row=10, column=3, sticky="nsew", padx=(1,10), pady=1)

        O_FileSize = CTkTextbox(Converting_Info, font=('Consolas', 15), width=500, height=30,
                                corner_radius=0, fg_color='LightBlue')
        O_FileSize.grid(row=11, column=3, sticky="nsew", padx=(1,10), pady=(1,10))

        fill_table_with_info(OutputInfo, InputInfo)

        # ========== بخش پایین ==========
        BottomFrame = CTkFrame(win, fg_color='transparent', height=0)
        BottomFrame.pack(fill=X, side=BOTTOM)

        ProgressBar = CTkProgressBar(win, height=18, corner_radius=5)
        ProgressBar.set(0.0)
        ProgressBar.pack(fill=X, padx=5, pady=10, side=BOTTOM)
        progress_bar = ProgressBar

        InfoFrame = CTkFrame(BottomFrame, width=300, height=70)
        InfoFrame.pack(side=LEFT, padx=5, pady=(0,5))

        elapsed_label = CTkLabel(InfoFrame, text="Elapsed time: 00:00:00",
                                 font=("Consolas", 20), anchor='w')
        elapsed_label.pack(fill=X, padx=6, pady=3)

        remaining_label = CTkLabel(InfoFrame, text="Time left: 00:00:00",
                                   font=("Consolas", 20), anchor='w')
        remaining_label.pack(fill=X, padx=6, pady=3)

        StartButton = CTkButton(BottomFrame, text="START", font=("", 15, 'bold'),
                                width=65, corner_radius=10, height=65,
                                command=start_conversion)
        StartButton.pack(side=RIGHT, fill=Y, padx=5, pady=(0,5))

        percent_button = CTkButton(BottomFrame, text="0%", font=("Consolas", 20, 'bold'),
                                   width=70, height=65, fg_color="#939BA2",
                                   border_color="#939BA2", border_width=4,
                                   text_color="White", hover=0, corner_radius=10)
        percent_button.pack(side=RIGHT, fill=Y, padx=0, pady=(0,5))

        win.mainloop()








# SummaryWindow.py END