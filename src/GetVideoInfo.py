# GetVideoInfo.py

import subprocess
import json
import os
import re

def get_video_info_ffprobe(file_path):
    """
    گرفتن اطلاعات دقیق و کامل فایل ویدیویی با استفاده از ffprobe
    این روش دقیق‌ترین روش ممکن است و اطلاعات را از خود فایل استخراج می‌کند
    """
    
    # بررسی وجود فایل
    if not os.path.exists(file_path):
        print(f"❌ فایل '{file_path}' پیدا نشد!")
        return None
    
    # مسیر ffprobe
    ffprobe_path = "bin/ffprobe.exe"
    if not os.path.exists(ffprobe_path):
        # اگر در مسیر مشخص شده نبود، از PATH استفاده کن
        ffprobe_path = "ffprobe"
    
    # ساخت دستور ffprobe با خروجی JSON کامل
    command = [
        ffprobe_path,
        "-v", "quiet",                    # بدون پیام‌های اضافی
        "-print_format", "json",          # خروجی JSON
        "-show_format",                   # اطلاعات فرمت (حجم، مدت، بیت‌ریت کلی)
        "-show_streams",                  # اطلاعات جریان‌ها (ویدیو، صدا، زیرنویس)
        "-show_data",                     # اطلاعات اضافی (اختیاری)
        file_path
    ]
    
    try:
        # اجرای دستور
        result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8')
        
        # بررسی خطا
        if result.returncode != 0:
            print(f"❌ خطا در اجرای ffprobe: {result.stderr}")
            return None
        
        # تبدیل خروجی JSON به دیکشنری
        data = json.loads(result.stdout)
        
        # استخراج اطلاعات
        info = extract_video_info(data, file_path)
        
        return info
        
    except json.JSONDecodeError as e:
        print(f"❌ خطا در پردازش JSON: {e}")
        return None
    except Exception as e:
        print(f"❌ خطا: {e}")
        return None


def extract_video_info(data, file_path):
    """
    استخراج اطلاعات مفید از خروجی JSON ffprobe
    """
    info = {
        "file_name": os.path.basename(file_path),
        "file_size": 0,
        "duration": 0,
        "duration_str": "",
        "overall_bitrate": 0,
        "video_codec": "",
        "video_profile": "",
        "video_level": "",
        "video_bitrate": 0,
        "video_bitrate_str": "",
        "video_resolution": "",
        "video_width": 0,
        "video_height": 0,
        "video_framerate": 0,
        "video_framerate_str": "",
        "video_pixel_format": "",
        "video_color_space": "",
        "video_color_range": "",
        "video_bit_depth": 0,
        "audio_codec": "",
        "audio_profile": "",
        "audio_bitrate": 0,
        "audio_bitrate_str": "",
        "audio_sample_rate": 0,
        "audio_channels": 0,
        "audio_channel_layout": "",
        "audio_bit_depth": 0,
        "has_video": False,
        "has_audio": False
    }
    
    # ============================================
    # اطلاعات فرمت (Format)
    # ============================================
    if "format" in data:
        

        fmt = data["format"]
        info["file_size"] = int(fmt.get("size", 0))
        info["duration"] = float(fmt.get("duration", 0))
        info["overall_bitrate"] = int(fmt.get("bit_rate", 0))
        info["duration_str"] = format_duration(info["duration"])

        print(type(fmt))
        print(type(info))
    
    # ============================================
    # اطلاعات جریان‌ها (Streams)
    # ============================================
    if "streams" in data:
        for stream in data["streams"]:
            codec_type = stream.get("codec_type", "")
            
            if codec_type == "video":
                info["has_video"] = True
                
                # کدک ویدیو
                info["video_codec"] = stream.get("codec_name", "")
                info["video_profile"] = stream.get("profile", "")
                info["video_level"] = stream.get("level", "")
                
                # ابعاد
                info["video_width"] = int(stream.get("width", 0))
                info["video_height"] = int(stream.get("height", 0))
                info["video_resolution"] = f"{info['video_width']}x{info['video_height']}"
                
                # فریم‌ریت (با دقت بالا)
                framerate_str = stream.get("r_frame_rate", "0/0")
                info["video_framerate"] = parse_framerate(framerate_str)
                info["video_framerate_str"] = format_framerate(info["video_framerate"])
                
                # فرمت پیکسل و رنگ
                info["video_pixel_format"] = stream.get("pix_fmt", "")
                info["video_color_space"] = stream.get("color_space", "")
                info["video_color_range"] = stream.get("color_range", "")
                
                # عمق رنگ
                bits_per_raw_sample = stream.get("bits_per_raw_sample", 0)
                if bits_per_raw_sample:
                    info["video_bit_depth"] = int(bits_per_raw_sample)
                else:
                    # حدس زدن از روی pix_fmt
                    if "10" in info["video_pixel_format"]:
                        info["video_bit_depth"] = 10
                    elif "12" in info["video_pixel_format"]:
                        info["video_bit_depth"] = 12
                    else:
                        info["video_bit_depth"] = 8
                
                # بیت‌ریت ویدیو (اگر وجود داشت)
                video_bitrate = stream.get("bit_rate", 0)
                if video_bitrate:
                    info["video_bitrate"] = int(video_bitrate)
                    info["video_bitrate_str"] = format_bitrate(info["video_bitrate"])
            
            elif codec_type == "audio":
                info["has_audio"] = True
                
                # کدک صدا
                info["audio_codec"] = stream.get("codec_name", "")
                info["audio_profile"] = stream.get("profile", "")
                
                # بیت‌ریت صدا
                audio_bitrate = stream.get("bit_rate", 0)
                if audio_bitrate:
                    info["audio_bitrate"] = int(audio_bitrate)
                    info["audio_bitrate_str"] = format_bitrate(info["audio_bitrate"])
                else:
                    # اگر بیت‌ریت در stream نبود، از فرمت بگیر
                    if info["overall_bitrate"] > 0 and info["video_bitrate"] > 0:
                        info["audio_bitrate"] = info["overall_bitrate"] - info["video_bitrate"]
                        if info["audio_bitrate"] > 0:
                            info["audio_bitrate_str"] = format_bitrate(info["audio_bitrate"])
                    else:
                        info["audio_bitrate_str"] = "N/A"
                
                # نرخ نمونه‌برداری
                info["audio_sample_rate"] = int(stream.get("sample_rate", 0))
                
                # تعداد کانال‌ها
                info["audio_channels"] = int(stream.get("channels", 0))
                info["audio_channel_layout"] = stream.get("channel_layout", "")
                
                # عمق بیت صدا
                bits_per_sample = stream.get("bits_per_sample", 0)
                if bits_per_sample:
                    info["audio_bit_depth"] = int(bits_per_sample)
                else:
                    # حدس زدن از روی کدک
                    if "pcm" in info["audio_codec"] or "flac" in info["audio_codec"]:
                        info["audio_bit_depth"] = 16
                    else:
                        info["audio_bit_depth"] = 0
    
    # ============================================
    # اگر بیت‌ریت ویدیو پیدا نشد، از روی حجم و مدت محاسبه کن
    # ============================================
    if not info["video_bitrate"] and info["duration"] > 0 and info["file_size"] > 0:
        total_bitrate = (info["file_size"] * 8) / info["duration"]
        if info["audio_bitrate"]:
            info["video_bitrate"] = int(total_bitrate - info["audio_bitrate"])
        else:
            info["video_bitrate"] = int(total_bitrate)
        if info["video_bitrate"] > 0:
            info["video_bitrate_str"] = format_bitrate(info["video_bitrate"])
    
    return info


# ============================================
# توابع کمکی
# ============================================

def parse_framerate(framerate_str):
    """
    تبدیل فریم‌ریت از رشته به عدد اعشاری
    مثال: "30000/1001" → 29.97
    """
    if not framerate_str or framerate_str == "0/0":
        return 0
    
    if '/' in framerate_str:
        parts = framerate_str.split('/')
        if len(parts) == 2:
            try:
                num = float(parts[0])
                den = float(parts[1])
                if den != 0:
                    return num / den
            except ValueError:
                pass
    
    try:
        return float(framerate_str)
    except ValueError:
        return 0


def format_framerate(framerate):
    """
    فرمت کردن فریم‌ریت برای نمایش
    """
    if not framerate or framerate == 0:
        return "N/A"
    
    if abs(framerate - round(framerate)) < 0.01:
        return str(int(round(framerate)))
    return f"{framerate:.2f}"


def format_bitrate(bitrate_bps):
    """
    تبدیل بیت‌ریت به واحد مناسب
    """
    if not bitrate_bps or bitrate_bps == 0:
        return "N/A"
    
    if bitrate_bps >= 1_000_000:
        return f"{bitrate_bps/1_000_000:.2f} Mb/s"
    elif bitrate_bps >= 1_000:
        return f"{bitrate_bps/1_000:.0f} kb/s"
    else:
        return f"{bitrate_bps} bps"


def format_file_size(size_bytes):
    """
    تبدیل حجم فایل به واحد مناسب
    """
    if size_bytes == 0:
        return "0 B"
    
    units = ['B', 'KB', 'MB', 'GB', 'TB']
    i = 0
    while size_bytes >= 1024 and i < len(units)-1:
        size_bytes /= 1024
        i += 1
    
    return f"{size_bytes:.2f} {units[i]}"


def format_duration(seconds):
    """
    تبدیل مدت زمان به HH:MM:SS
    """
    if seconds == 0:
        return "N/A"
    
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes:02d}:{secs:02d}"


def format_channels(channels):
    """
    فرمت کردن تعداد کانال‌ها
    """
    channel_map = {
        1: "Mono",
        2: "Stereo",
        6: "5.1 Surround",
        8: "7.1 Surround"
    }
    return channel_map.get(channels, str(channels))


# ============================================
# تابع چاپ اطلاعات
# ============================================

def print_video_info(info):
    """
    چاپ زیبای اطلاعات ویدیو (نسخه ffprobe)
    """
    print("\n" + "="*70)
    print("📹 VIDEO INFORMATION (ffprobe)")
    print("="*70)
    
    print(f"File Name:          {info['file_name']}")
    print(f"File Size:          {format_file_size(info['file_size'])}")
    print(f"Duration:           {info['duration_str']}")
    print(f"Overall Bitrate:    {format_bitrate(info['overall_bitrate'])}")
    print("-"*70)
    
    # اطلاعات ویدیو
    print("🎬 VIDEO STREAM:")
    if info['has_video']:
        print(f"  Codec:            {info['video_codec']} {info['video_profile']} (Level {info['video_level']})")
        print(f"  Resolution:       {info['video_resolution']}")
        print(f"  Framerate:        {info['video_framerate_str']} fps")
        print(f"  Bitrate:          {info['video_bitrate_str']}")
        print(f"  Pixel Format:     {info['video_pixel_format']}")
        print(f"  Color Space:      {info['video_color_space']}")
        print(f"  Color Range:      {info['video_color_range']}")
        print(f"  Bit Depth:        {info['video_bit_depth']}-bit")
    else:
        print("  ❌ No video stream found")
    print("-"*70)
    
    # اطلاعات صدا
    print("🔊 AUDIO STREAM:")
    if info['has_audio']:
        print(f"  Codec:            {info['audio_codec']} {info['audio_profile']}")
        print(f"  Bitrate:          {info['audio_bitrate_str']}")
        print(f"  Sample Rate:      {info['audio_sample_rate']} Hz")
        print(f"  Channels:         {format_channels(info['audio_channels'])}")
        if info['audio_channel_layout']:
            print(f"  Channel Layout:   {info['audio_channel_layout']}")
        if info['audio_bit_depth']:
            print(f"  Bit Depth:        {info['audio_bit_depth']}-bit")
    else:
        print("  ❌ No audio stream found")
    print("="*70 + "\n")


# ============================================
# مثال استفاده
# ============================================
if __name__ == "__main__":
    video_path = "C:/Users/ILIA/Desktop/I.M Converter 25850811_105732.mp4"
    
    # گرفتن اطلاعات با ffprobe
    info = get_video_info_ffprobe(video_path)
    
    if info:
        # چاپ کامل
        print_video_info(info)
        
        # دسترسی به مقادیر
        print("\n📌 دسترسی به مقادیر:")
        print(f"File Name:          {info['file_name']}")
        print(f"Video Codec:        {info['video_codec']}")
        print(f"Resolution:         {info['video_resolution']}")
        print(f"Framerate:          {info['video_framerate_str']} fps")
        print(f"Video Bitrate:      {info['video_bitrate_str']}")
        print(f"Audio Codec:        {info['audio_codec']}")
        print(f"Audio Bitrate:      {info['audio_bitrate_str']}")
        print(f"Audio Channels:     {format_channels(info['audio_channels'])}")
        print(f"Sample Rate:        {info['audio_sample_rate']} Hz")
    else:
        print("❌ اطلاعاتی یافت نشد!")



# GetVideoInfo.py END