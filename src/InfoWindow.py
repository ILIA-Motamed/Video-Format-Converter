# InfoWindow.py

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
    winInfo.destroy()




def show_Info_Window(master):
    global show , winInfo
    with open("AppScalingFix", "r", encoding="utf-8") as file:
        content = file.read()
        print(content)



    if show ==False:
        # new_scaling_float = int(content) / 100
        # set_widget_scaling(new_scaling_float)
        show = True
        winInfo = CTkToplevel(master)
        # winInfo = CTk()
        
        winInfo.title("About")
        # winInfo.geometry(f"{int(520*new_scaling_float)}x{int(400*new_scaling_float)}")
        winInfo.geometry(VarS._INFO_WINDOW_SIZE_)
        winInfo.resizable(False, False)
        winInfo.iconbitmap("icons/ICO/info.ico")
        winInfo.after(210 , lambda:winInfo.iconbitmap("icons/ICO/info.ico"))
        # winInfo.iconname("ILIA Motamed - Video Converter")
        
        winInfo.protocol("WM_DELETE_WINDOW", on_closing)
        set_appearance_mode('light')
        winInfo.attributes('-topmost', True)
        winInfo.update()
        winInfo.after(500, lambda: winInfo.attributes('-topmost', False))


        Tile_Frame = CTkFrame(winInfo, fg_color="#3B8ED0", height=40, corner_radius=0)
        Tile_Frame.pack(fill=X, padx=0, pady=0)

        App_Lable = CTkLabel(Tile_Frame, text=" Information", bg_color="transparent", text_color="#FFFFFF", font=("", 25), height=40, anchor='w')
        App_Lable.pack(side=LEFT, padx=(5, 0), pady=(0, 0))


        NameFrame = CTkFrame(winInfo , corner_radius=0 , height=100 , fg_color="transparent")
        NameFrame.pack(fill=X , padx=0 , pady=0)

        IconLable = CTkLabel(NameFrame, text="", image=pic("icons/iconX.png" , size=(80,80)), bg_color="transparent", height=100)
        IconLable.pack(side=LEFT , padx=(10,10) , pady=5)

        NameLable = CTkLabel(NameFrame, text="Video Format Converter", font=("", 34 , 'bold'), text_color="#060A8D", bg_color="transparent", height=100)
        NameLable.pack(side=LEFT , padx=(0,10) , pady=5 , fill=X , expand=1)


        InfoFrame = CTkFrame(winInfo , corner_radius=10 )
        InfoFrame.pack(fill=BOTH ,expand=1 ,  padx=10 , pady=(0,0))

        InfoFrame.grid_columnconfigure(1, weight=0)
        InfoFrame.grid_columnconfigure(2, weight=1)
        # InfoFrame.grid_rowconfigure(0, weight=1)

        CTkLabel(InfoFrame , text="  Version:" , font=("",16,'bold') , anchor='w' , width=0 , image=pic("icons/version.png",(16,16)) , compound=LEFT).grid(row=1 , column=1 , padx=(10,2) , pady=4 , sticky="nsew")
        CTkLabel(InfoFrame , text="  Date:" , font=("",16,'bold') , anchor='w' , width=0 , image=pic("icons/date.png",(16,16)) , compound=LEFT).grid(row=2 , column=1 , padx=(10,2) , pady=4 , sticky="nsew")
        CTkLabel(InfoFrame , text="  Developer:" , font=("",16,'bold') , anchor='w' , width=0 , image=pic("icons/user.png",(16,16)) , compound=LEFT).grid(row=3 , column=1 , padx=(10,2) , pady=4 , sticky="nsew")
        CTkLabel(InfoFrame , text="  Email:" , font=("",16,'bold') , anchor='w' , width=0 , image=pic("icons/email.png",(16,16)) , compound=LEFT).grid(row=4 , column=1 , padx=(10,2) , pady=4 , sticky="nsew")
        CTkLabel(InfoFrame , text="  Video Encoder:" , font=("",16,'bold') , anchor='w' , width=0 , image=pic("icons/engine.png",(16,16)) , compound=LEFT).grid(row=5 , column=1 , padx=(10,2) , pady=4 , sticky="nsew")

        TB_Version = CTkTextbox(InfoFrame  , font=("Consolas",16 , 'bold') , height=1 , fg_color="transparent" , activate_scrollbars=0); TB_Version.grid(row=1 , column=2 , padx=10 , pady=4  , sticky="nsew" )
        TB_Date    = CTkTextbox(InfoFrame  , font=("Consolas",16 , 'bold') , height=1 , fg_color="transparent" , activate_scrollbars=0); TB_Date.grid   (row=2 , column=2 , padx=10 , pady=4  , sticky="nsew" )
        TB_Dev     = CTkTextbox(InfoFrame  , font=("Consolas",16 , 'bold') , height=1 , fg_color="transparent" , activate_scrollbars=0); TB_Dev.grid    (row=3 , column=2 , padx=10 , pady=4  , sticky="nsew" )
        TB_Email   = CTkTextbox(InfoFrame  , font=("Consolas",16 , 'bold') , height=1 , fg_color="transparent" , activate_scrollbars=0); TB_Email.grid  (row=4 , column=2 , padx=10 , pady=4  , sticky="nsew" )
        TB_Encoder = CTkTextbox(InfoFrame  , font=("Consolas",16 , 'bold') , height=1 , fg_color="transparent" , activate_scrollbars=0); TB_Encoder.grid(row=5 , column=2 , padx=10 , pady=4  , sticky="nsew" )
        
        TB_Version.insert(0.0 , VarS._APP_VERSION_) ; TB_Version.configure(state=DISABLED)
        TB_Date.insert(0.0 , VarS._APP_DATE_) ; TB_Date.configure(state=DISABLED)
        TB_Dev.insert(0.0 , VarS._DEVELOPER_) ; TB_Dev.configure(state=DISABLED)
        TB_Email.insert(0.0 , VarS._EMAIL_) ; TB_Email.configure(state=DISABLED)
        TB_Encoder.insert(0.0 , VarS._ENCODER_) ; TB_Encoder.configure(state=DISABLED)



        BottomFrame = CTkFrame(winInfo , fg_color="transparent" , height=30 , corner_radius=0)
        BottomFrame.pack(fill=X ,side=BOTTOM , padx=0 , pady=0)

        CNT_Lable = CTkLabel(BottomFrame, text="© 2026 ILIA Motamed. All rights reserved.", font=("Tahoma", 11), text_color="#939393", bg_color="transparent", height=30)
        CNT_Lable.pack ( padx=(0,0) , pady=0)





        winInfo.mainloop()



# show_Info_Window(123)





# InfoWindow.py END