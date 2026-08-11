# FuncS.py

from tkinter import ttk , filedialog
from tkinter import *
from customtkinter import *
from PIL  import Image , ImageTk
from CTkScrollableDropdown import *


def pic(path , size=(64,64)):
    picture = CTkImage(Image.open(path), size=size)
    print(f"[ log ]   showing picture: {path}" ,"\t", f" with size : {size}")
    return picture

def picTk (path , size=(64,64)):
    image = Image.open(path)  
    resized_image = image.resize((size[0], size[1]))  
    photo = ImageTk.PhotoImage(resized_image)
    print(f"[ log ]   showing photoTk: {path}" ,"\t", f" with size : {size}")
    return photo

def Get_input_fileDialog():
    # باز کردن دیالوگ انتخاب فایل
    file_path = filedialog.askopenfilename(
        title="select input file",
        filetypes=[("All Files", "*.*")]
    )
    
    # اگر کاربر فایلی انتخاب کرد
    if file_path:
        print(f"[ log ]   Selected file: {file_path}")
        return file_path
    else:
        print(f"[ log ]   Selected file: No file selected")
        return None
    

def Get_output_folderDialog():
    # باز کردن دیالوگ انتخاب فایل
    file_path = filedialog.askdirectory(
        title="select output folder",
    )

    # اگر کاربر فایلی انتخاب کرد
    if file_path:
        print(f"[ log ]   Selected file: {file_path}")
        return file_path
    else:
        print(f"[ log ]   Selected file: No file selected")
        return "C:/Users/ILIA/Videos/ILIA VideoConvertor Output/"
    



# FuncS.py END