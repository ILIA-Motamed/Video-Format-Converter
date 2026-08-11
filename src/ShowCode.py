# ShowCode.py
from tkinter import ttk
from tkinter import *
from customtkinter import *
from FuncS import pic
import VarS

from CTkScrollableDropdown import *



show = False


def on_closing():
    global show
    show = False
    winCode.destroy()




def show_Code_Window(CodeText):
    global show , winCode
    with open("AppScalingFix", "r", encoding="utf-8") as file:
        content = file.read()
        print(content)



    if show ==False:

        show = True
        winCode = CTkToplevel()
        # winCode = CTk()


        winCode.title("Code")
        # winCode.geometry(f"{int(520*new_scaling_float)}x{int(400*new_scaling_float)}")
        winCode.geometry(VarS._INFO_WINDOW_SIZE_)
        # winCode.resizable(False, False)
        winCode.iconbitmap("icons/ICO/info.ico")
        winCode.after(210 , lambda:winCode.iconbitmap("icons/ICO/info.ico"))
        # winCode.iconname("ILIA Motamed - Video Converter")
        
        winCode.protocol("WM_DELETE_WINDOW", on_closing)
        set_appearance_mode('light')
        winCode.attributes('-topmost', True)
        winCode.update()
        winCode.after(500, lambda: winCode.attributes('-topmost', False))


        Tile_Frame = CTkFrame(winCode, fg_color="#3E3E3E", height=40, corner_radius=0)
        Tile_Frame.pack(fill=X, padx=0, pady=0)

        App_Lable = CTkLabel(Tile_Frame, text=" FFMPEG Command", bg_color="transparent", text_color="#FFFFFF", font=("", 25), height=40, anchor='w')
        App_Lable.pack(side=LEFT, padx=(5, 0), pady=(0, 0))

        CodeBox = CTkTextbox(winCode , font=("Consolas",20) , text_color="#00FF00" , fg_color="#000010")
        CodeBox.pack(fill=BOTH , expand=1 , padx=7 , pady=7)
        CodeBox.insert(END , CodeText)


        

        winCode.mainloop()



# show_Code_Window(123)





# ShowCode.py END