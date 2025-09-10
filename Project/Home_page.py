import customtkinter as ctk
from PIL import Image, ImageTk
import tkinter as tk
import tkinter.messagebox as messagebox
import subprocess

# สร้างหน้าต่างหลัก
Home_page = ctk.CTk()
Home_page.title("Musik Story")  # ตั้งชื่อหน้าต่าง
# กำหนดขนาดหน้าต่าง
width = 1525
height = 780
screen_width = Home_page.winfo_screenwidth() #ดึงความกว้างของหน้าจอที่แสดงผล
screen_height = Home_page.winfo_screenheight() #ดึงความสูงของหน้าจอ
# คำนวณตำแหน่งให้อยู่ตรงกลางหน้าจอ (ปรับค่า x และ y ตามต้องการ)
x = (screen_width - width) // 10 #คำนวณตำแหน่ง x โดยการหาความห่างจากขอบซ้ายของหน้าจอ (ตำแหน่ง x จะถูกตั้งให้หน้าต่างห่างจากขอบซ้ายประมาณ 1/10 ของความกว้างของหน้าจอ)
y = (screen_height - height) // 30 #คำนวณตำแหน่ง y โดยการหาความห่างจากขอบบนของหน้าจอ (ตำแหน่ง y จะถูกตั้งให้หน้าต่างห่างจากขอบบนประมาณ 1/30 ของความสูงของหน้าจอ)
# กำหนดขนาดและตำแหน่งหน้าต่าง
Home_page.geometry(f"{width}x{height}+{x}+{y}") # โดยใช้ค่าจากตัวแปร width, height, x, และ y
Home_page.configure(fg_color="#fdf0d5") 

"""------------------------------ ส่วนที่แตกต่าง Home_page_update ------------------------------"""


def create_ctk_image(image_path, size):
    # เปิดไฟล์ภาพและปรับขนาด
    img = Image.open(image_path).resize(size)
    # สร้าง CTkImage สำหรับ customtkinter
    return ctk.CTkImage(light_image=img, dark_image=img, size=size)
def create_signup_form():
    # สร้างเฟรมสำหรับ Signup Form
    signup_frame = ctk.CTkFrame(Home_page, width=1980, height=120, fg_color="#543844", corner_radius=0)
    signup_frame.pack(side="top", fill="x")
    #โลโก้ร่าน
    ctk.CTkLabel(signup_frame, image=create_ctk_image(r"C:\\Project_Python\\photo\\Musik_Story.png", (170, 100)), text="").place(relx=0.085, rely=0.5, anchor="center")

    def open_log_in():
        Home_page.destroy()
        subprocess.Popen(['python', r"C:\\Project_Python\\Project\\login.py"])#เรียกเปิดไฟล์

    def open_sign_up():
        Home_page.destroy()
        subprocess.Popen(['python', r"C:\\Project_Python\\Project\\signup.py"])

    #ปุ่ม login
    ctk.CTkButton(signup_frame, text="Log in", width=100, height=40,corner_radius=5, fg_color="transparent", text_color="white", font=ctk.CTkFont(family='Anuphan',
                    size=20),command=open_log_in).place(relx=0.885, rely=0.5, anchor="center")
    #ปุ่ม Sing up
    ctk.CTkButton(signup_frame, text="Sign up",width=100, height=40,corner_radius=5, fg_color="#e09f3e", text_color="white", hover_color="#ffb343", font=ctk.CTkFont(family='Anuphan', size=20),
                  command=open_sign_up).place(relx=0.95, rely=0.5, anchor="center")
    
    
    """------------------------------ จบส่วนที่แตกต่างจาก Home_page_update ------------------------------"""
# โหลดภาพและปรับขนาดโฆษณา
def create_image_slider():
    images = [Image.open(path).resize((1550, 500)) for path in [
        r"C:\\Project_Python\\photo\\Home_page\\Keyboard_Instruments.png",
        r"C:\\Project_Python\\photo\\Home_page\\Guitar.png",
        r"C:\\Project_Python\\photo\\Home_page\\Brass.png",
        r"C:\\Project_Python\\photo\\Home_page\\woodwind.png"]]
    image_tk_list = [ImageTk.PhotoImage(img) for img in images]
    current_image_index = 0


    def move_image(new_index):
        nonlocal current_image_index
        current_image_index = new_index
        large_image_label.config(image=image_tk_list[current_image_index])
        update_dots()
        
    """เปลี่ยนภาพอัตโนมัติทุก 2.5 วินาที"""
    def auto_change_image():
        move_image((current_image_index + 1) % len(image_tk_list))
        Home_page.after(2500, auto_change_image)

    def update_dots():
        for i, dot in enumerate(dots):
            dot.config(fg="black" if i == current_image_index else "gray")
    # สร้าง Banner Frame สำหรับแสดงภาพ
    banner_frame = tk.Frame(scroll_frame, bg="white")
    banner_frame.pack(fill="x", pady=(50, 20))
    large_image_label = tk.Label(banner_frame, image=image_tk_list[current_image_index], bg="white")
    large_image_label.pack(fill="x")
    # แสดงภาพขนาดใหญ่
    dot_frame = tk.Frame(scroll_frame, bg="white")
    dot_frame.pack(pady=1)
    # สร้าง Dot Frame สำหรับแสดงจุดสถานะ
    dots = [tk.Label(dot_frame, text="●", font=("Arial", 16), fg="gray", bg="#ffffff") for _ in image_tk_list]
    for i, dot in enumerate(dots):
        dot.bind("<Button-1>", lambda e, i=i: move_image(i))
        dot.pack(side="left", padx=10)

    update_dots()
    auto_change_image()

def create_hot_section():
    ctk.CTkLabel(scroll_frame, text="WHAT'S\nHOT", font=ctk.CTkFont(family='MyFont', size=100, weight='bold', slant='italic'), text_color="Black").pack(pady=(50, 50), anchor="center")
     # สร้างเฟรมสำหรับจัดเรียงภาพ
    image_frame = ctk.CTkFrame(scroll_frame, fg_color="#FFFFFF")
    image_frame.pack(pady=(0, 50))
    # โหลดภาพและปรับขนาด WHAT'S HOT
    image_paths = [
        r"C:\\Project_Python\\photo\\product\\String\\acoustic_guitar.png",
        r"C:\\Project_Python\\photo\\product\\Keyboard_Instruments\\Piano.png",
        r"C:\\Project_Python\\photo\\product\\percussion\\drum_set.png",
        r"C:\\Project_Python\\photo\\product\\String\\violin.png"]

    for i, img_path in enumerate(image_paths):
        ctk.CTkLabel(image_frame, image=create_ctk_image(img_path, (250, 250)), text="").grid(row=0, column=i, padx=30, pady=10)

# เรียกใช้งานฟังก์ชัน 
create_signup_form()
scroll_frame = ctk.CTkScrollableFrame(Home_page, fg_color="#FFFFFF",scrollbar_button_color="#FFCC70", scrollbar_button_hover_color="#FF8800",)
scroll_frame.pack(fill="both", expand=True)
create_image_slider()
create_hot_section()

Home_page.mainloop()

