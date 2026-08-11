
# Video Format Converter

A Python tool for changing video parameters using FFmpeg.

## Features
- Change video bitrate, resolution, codec, framerate
- Change audio bitrate, sample rate, codec, channels
- Convert container format (MP4, MKV, AVI, etc.)

## Requirements
- Python 3.11 or higher
- Windows 10 or higher


## Installation
```bash
git clone https://github.com/ILIA-Motamed/Video-Format-Converter.git
cd Video-Format-Converter
pip install -r requirements.txt
python src/main.py
```

## Screenshots

<table>
<tr>
  <td align="center" width="60%"><img src="screenshots/Main_Window.png" alt="Main Window Picture"><br><b>Main Window</b><br></td>

  <td align="center" width="40%"  hight="100%"><img src="screenshots/Update_Window.png" alt="Update_Window"><br><b>Update Window</b><br></td>


</tr>
<table>
<table>
<tr>
  <td align="center" width="40%"><img src="screenshots/Info_Window.png" alt="About Window"><br><b>About Window</b><br></td>


  <td align="center" width="70%"  hight="100%"><img src="screenshots/Converting_Window.png" alt="Converting_Window"><br><b>Converting Window</b><br></td>



</tr>
<table>




## Third-Party Licenses

This project includes the following third-party tools:

- **FFmpeg**: Licensed under the GNU Lesser General Public License (LGPL) version 2.1 or later.  
  Source code and license information: [https://ffmpeg.org/](https://ffmpeg.org/)

- **7-Zip**: Licensed under the GNU Lesser General Public License (LGPL) with additional restrictions for RAR decompression (unRAR restriction).  
  Source code and license information: [https://www.7-zip.org/](https://www.7-zip.org/)

Full license texts for both tools are included in the `src/temp/` folder as `FFMPEG_LICENSE.txt` and `7ZIP_LICENSE.txt`.
