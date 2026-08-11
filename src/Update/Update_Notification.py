# Update\Update_Notification.py

from tkinter import *
from customtkinter import *
import requests

import sys
from pathlib import Path
parent_dir = Path(__file__).parent.parent
sys.path.append(str(parent_dir))
from VarS import _APP_VERSION_ , _APP_VERSION_CODE_


FrameB_BG = "#FBF18A"
TagID = 0
DefaultTag = "Normal"







def exitApp ():
    win.destroy()
    quit

import requests

def GetInfo():
    print("Getting Info...")
    file_url = "https://www.dropbox.com/scl/fi/lnycq930nadd1rodsj7a1/Latest_Versions.py?rlkey=6e4y3xrt4pofwhy15wwgijokl&dl=1"
    
    try:
        resp2 = requests.get(file_url, timeout=60)
        resp2.raise_for_status()
        content = resp2.text
        
        namespace = {}
        
        exec(content, namespace)
        
        versions = namespace.get("Last_Info_Dict", None)
        
        if versions is None:
            print("Warning: 'Last_Info_Dict' not found in the file")
        else:
            print("Dictionary retrieved successfully:")
            print(versions)
            return versions
            
    except requests.exceptions.RequestException as e:
        print(f"Network error: {e}")
    except Exception as e:
        print(f"Error: {e}")
        raise RuntimeError(f"Failed to parse version file: {e}")

def GetDescription(url):
    print("Getting Description...")
    try:
        resp = requests.get(url, timeout=60)
        resp.raise_for_status()
        return resp.text
    except requests.exceptions.RequestException as e:
        print(f"Network error: {e}")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def compare_versions(v1, v2):
    """
    مقایسه دو نسخه
    برگرداندن:
    1 اگر v1 > v2
    -1 اگر v1 < v2
    0 اگر برابر باشند
    """
    # تقسیم نسخه‌ها به بخش‌های عددی
    parts1 = [int(x) for x in v1.split('.')]
    parts2 = [int(x) for x in v2.split('.')]

    print("p1" , parts1)
    print("p2" , parts2)

    for i in range(0,3):
        if parts1[i] < parts2[i]:
            return "New"
        
        elif parts1[i] > parts2[i]:
            return "Old"
        
    return "Same"

    



Info = GetInfo()
print("Info: \n", Info , "\n")
Description_Stable = GetDescription(Info["Stable"]["Discreption"])
Description_Beta   = GetDescription(Info["Beta"]["Discreption"])
Description_Alpha  = GetDescription(Info["Alpha"]["Discreption"])

print("Stable Description: \n", Description_Stable , "\n")
print("Beta Description: \n", Description_Beta , "\n")
print("Alpha Description: \n", Description_Alpha , "\n")


if Info:
    print(compare_versions(_APP_VERSION_CODE_ ,Info['Stable']["Version"] ))
    print(compare_versions(_APP_VERSION_CODE_ ,Info['Beta']["Version"] ))
    print(compare_versions(_APP_VERSION_CODE_ ,Info['Alpha']["Version"] ))


    Description = Description_Stable
    Version = f" Stable {Info['Stable']['Version']} "


def SetTag (TagName=""):
    global DefaultTag
    DefaultTag = TagName
    return DefaultTag

def CustomTag (font="Tahoma" ,size=18 , weight="normal" ,slant="roman" , underline=False , overstrike=False , fg="Black" , bg=FrameB_BG  ,Sbg="#0078D4" , Sfg="#FFFFFF"):
    global TagID
    TagID =TagID + 1
    TagName = f"CustomTag{TagID}"
    TEXT.tag_configure(TagName  , font=CTkFont(font ,size ,weight , slant ,underline ,overstrike ), foreground=fg  , background=bg , selectbackground=Sbg , selectforeground=Sfg )
    return(TagName )

def add_Text( enter=False , text=None ,tag=None ):
    global DefaultTag
    if tag == None:
        tag = DefaultTag

    if text != None :
        if enter:
            text = text + "\n"
        TEXT.insert(END, text , tag )

def open_DownloadPage():
    import Update
    Update.ShowUpdateWindow() 
     

def UI ():
    global win , TEXT 
    win = CTk()
    win.geometry("510x510")
    win.resizable(0,0)
    win.title("ILIA Motamed - Video Converter")

    set_appearance_mode("light")

    CTkLabel(win , text="New Update Available!" , fg_color="Green" , text_color="White" , font=("Tahoma" , 40 , 'bold'), height=60).pack(fill=X , padx=0,pady=0)
    CTkLabel(win , text="" , fg_color="Black"  , font=("Tahoma" , 1), height=3).pack(fill=X,pady=(0,1))

    FrameA_BG = "#0048FF"
    FrameA = CTkFrame(win , corner_radius=0  , fg_color=FrameA_BG); FrameA.pack(fill=X)
    CTkLabel(FrameA , text=" Version: " , fg_color=FrameA_BG , text_color="White" , font=("Tahoma" , 25,'bold'), height=35 , anchor='w').pack(side=LEFT , fill=X , expand=1)
    CTkLabel(FrameA , text=  Version   , fg_color=FrameA_BG , text_color="White" , font=("Tahoma" , 25,'bold'), height=35 , anchor='e').pack(side=RIGHT, fill=X , expand=1)

    CTkLabel(win , text="" , fg_color="Black"  , font=("Tahoma" , 1), height=3).pack(fill=X,pady=1)




    
    FrameC_BG = "#FF6A00"
    FrameC = CTkFrame(win , corner_radius=0 , fg_color=FrameC_BG , height=55); FrameC.pack(fill=X , expand=1 , side=BOTTOM)
    CTkLabel(win , text="" , fg_color="Black"  , font=("Tahoma" , 1), height=2).pack(fill=X,pady=0 ,side=BOTTOM)


    BTN_LEFT = Button(FrameC ,   bg="#A7B4FF"  , text="Don't show it again" ,font=CTkFont("Tahoma" , 15,'bold') , bd=3) ; BTN_LEFT.pack(side='left' ,padx=5 ,pady=5)

    BTN_Right1 = Button(FrameC , bg="#84FF31", text="Download page" ,font=CTkFont("Tahoma" , 15,'bold') , bd=3 , command=open_DownloadPage) ; BTN_Right1.pack(side='right' ,padx=5 ,pady=5)
    BTN_Right2 = Button(FrameC , bg="#FF9E7A" , text="Close" ,font=CTkFont("Tahoma" , 15,'bold') , bd=3 , command=exitApp) ; BTN_Right2.pack(side='right' ,padx=(5,0) ,pady=5)








    
    FrameB = CTkFrame(win , corner_radius=0 , fg_color=FrameB_BG); FrameB.pack(fill=BOTH , expand=1)
    
    scrollbar = Scrollbar(FrameB  )
    scrollbar.pack(side=RIGHT, fill=Y)

    FrameB2 = CTkFrame(FrameB , corner_radius=0 , fg_color=FrameB_BG ,width=0 , height=0); FrameB2.pack(fill=BOTH , side=LEFT)

    
    # CTkLabel(FrameB2 , text=" New Features: " , fg_color=FrameB_BG , text_color="Black" , font=( "Tahoma",25,'bold' ), height=35 , anchor='w' ).pack(fill=X , pady=5)
    frame_text = Frame(FrameB2, bg=FrameB_BG)
    frame_text.pack(fill=BOTH, expand=True)

    # ایجاد اسکرول بار
    

    # ایجاد Text با تنظیم yscrollcommand
    TEXT = Text(frame_text, 
                bg=FrameB_BG, 
                font=CTkFont("Tahoma", 18), 
                bd=0, 
                padx=(30), 
                pady=15, 
                wrap=WORD,
                spacing3=15,
                insertbackground="red",
                selectbackground="#0078D4",
                selectforeground="#FFFFFF",
                # spacing1=20,
                yscrollcommand=scrollbar.set)  # اتصال به اسکرول
    TEXT.pack(side=LEFT, fill=BOTH, expand=True)

    # اتصال اسکرول به Text
    scrollbar.config(command=TEXT.yview)

    # تگ‌ها
    TEXT.tag_configure("header" , font=CTkFont( "Tahoma",25,'bold' ), foreground="Black", background=FrameB_BG ,selectbackground="#0078D4" , selectforeground="#FFFFFF")
    TEXT.tag_configure("Normal" , font=CTkFont( "Tahoma",18, ), foreground="Black" , background=FrameB_BG ,selectbackground="#0078D4" , selectforeground="#FFFFFF")

    TEXT.tag_configure("bold", font=CTkFont("Tahoma", 18, "bold"))
    TEXT.tag_configure("sub", font=("Tahoma", 16, "italic"), foreground="#7F8C8D")


    exec(Description)




    



    







    # TEXT.insert(END, Note)
    TEXT.config(state='disabled')




    
















    win.mainloop()


if __name__ == '__main__' :
    import platform

    def detect_windows_version():
        sys_name = platform.system()
        if sys_name != "Windows":
            return f"Not a Windows system: {sys_name}"
    
        version = platform.win32_ver()[0]  # خروجی: '7', '8', '10', '11'
        
        if version != '7':
                set_window_scaling(0.8)
                set_widget_scaling(0.8)
                print(f"This is Windows {version}. Scaling is set.")
        else:
            return f"This is Windows {version}."

    print(detect_windows_version())
    UI()
    


    
# Update\Update_Notification.py END