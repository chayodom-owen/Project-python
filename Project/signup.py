import customtkinter as ctk
from PIL import Image  # นำเข้า PIL สำหรับการจัดการรูปภาพ
import tkinter.messagebox as messagebox  # สำหรับการแสดงข้อความ
import subprocess  # ใช้สำหรับเปิดไฟล์ Python อื่น ๆ
import sqlite3  # นำเข้า SQLite3 สำหรับการจัดการฐานข้อมูล
import re #ใช้จัดการข้อความมีรูปแบบหรือโครงสร้างเฉพาะที่ต้องตรวจสอบหรือดัดแปลง

# เชื่อมต่อกับฐานข้อมูล SQLite
database_path = r"C:\Project_Python\database.db"
conn = sqlite3.connect(database_path)
c = conn.cursor()

# สร้างหน้าต่างสำหรับการลงทะเบียน
signup = ctk.CTk()
signup.title("Sign Up")

# ขนาดของหน้าต่าง
width = 1525
height = 780

# คำนวณตำแหน่งกลางหน้าจอ
screen_width = signup.winfo_screenwidth()
screen_height = signup.winfo_screenheight()
x = (screen_width - width) // 5
y = (screen_height - height) // 30
# กำหนดขนาดและตำแหน่งหน้าต่าง
signup.geometry(f"{width}x{height}+{x}+{y}")
signup.configure(bg="#ffebda") 
signup.configure(fg_color="#ffebda")  # กำหนดสีพื้นหลัง

# โหลดภาพพื้นหลังและสร้าง CTkImage โดยกำหนดขนาดให้ตรงกับหน้าจอ
image_path = r"C:\Project_Python\photo\Sign_up.png"
bg_image = Image.open(image_path)
bg_photo = ctk.CTkImage(light_image=bg_image, dark_image=bg_image, size=(screen_width, screen_height))
# สร้าง Label สำหรับแสดงภาพพื้นหลัง
background_label = ctk.CTkLabel(signup, image=bg_photo, text="")
background_label.place(relx=0.5, rely=0.5, anchor="center")  # ตั้งค่าให้ครอบคลุมทั้งหน้าต่าง

# ฟังก์ชันตรวจสอบ username
def validate_username(username):
    pattern = r'^[A-Za-z0-9]{4,}$'  # อนุญาตเฉพาะตัวอักษรภาษาอังกฤษและตัวเลข และมีความยาวอย่างน้อย 4 ตัว
    return re.match(pattern, username) is not None

# ฟังก์ชันตรวจสอบ email
def validate_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

# ฟังก์ชันตรวจสอบ password
def validate_password(password):
    # ตรวจสอบให้มีตัวอักษรภาษาอังกฤษ ตัวเลข และความยาวอย่างน้อย 8 ตัว
    pattern = r'^[A-Za-z0-9]+$'  # อนุญาตเฉพาะตัวอักษรภาษาอังกฤษและตัวเลขเท่านั้น
    return len(password) >= 8 and any(char.isdigit() for char in password) and re.match(pattern, password) is not None


"""-----------------------"""
# ฟังก์ชันสำหรับ showpassword
def toggle_password(entry, button):
    if entry.cget("show") == "*":
        entry.configure(show="")
        button.configure(text="Hide")
    else:
        entry.configure(show="*")
        button.configure(text="Show")

"""-----------------------"""

# ฟังก์ชันสำหรับการลงทะเบียน
def signup_action():
    signup.update()  # รีเฟรช UI ก่อนการตรวจสอบทุกครั้ง
    username_text = username_entry.get()
    email_text = email_entry.get()  # รับค่า Email
    password_text = password_entry.get()
    confirm_password_text = confirm_password_entry.get()

    # ตรวจสอบความถูกต้องของข้อมูล
    if username_text == "" or email_text == "" or password_text == "" or confirm_password_text == "":
        signup.update()  # รีเฟรช UI ก่อนแสดงข้อความ
        signup.after(1, lambda: messagebox.showerror("Error", "Please fill all fields"))  # 50 ms
        return

    # ตรวจสอบ username และ email
    if not validate_username(username_text):
        signup.update()  # รีเฟรช UI ก่อนแสดงข้อความ
        messagebox.showerror("Error", """Username can only contain English letters and numbers!
and Username must be at least 4 characters long""")
        return
    
    if not validate_email(email_text):
        signup.update()  # รีเฟรช UI ก่อนแสดงข้อความ
        messagebox.showerror("Error", "Invalid email format!")
        return
    
    # ตรวจสอบ password
    if not validate_password(password_text):
        signup.update()  # รีเฟรช UI ก่อนแสดงข้อความ
        messagebox.showerror("Error", """- Password must be at least 8 characters long
- contain at least one number
- only English letters and numbers!""")
        return

    if password_text != confirm_password_text:
        signup.update()  # รีเฟรช UI ก่อนแสดงข้อความ
        messagebox.showerror("Error", "Passwords do not match")
        return

    # พยายามบันทึกข้อมูลผู้ใช้ในฐานข้อมูล
    try:
        c.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                  (username_text, email_text, password_text))
        conn.commit()  # บันทึกการเปลี่ยนแปลง
        signup.update()  # รีเฟรช UI ก่อนแสดงข้อความ
        messagebox.showinfo("Success", "Sign Up Successful !!")
        
        # ปิดการเชื่อมต่อกับฐานข้อมูล
        conn.close()

    except sqlite3.IntegrityError:
        signup.update()  # รีเฟรช UI ก่อนแสดงข้อความ
        messagebox.showerror("Error", "Username already exists")
        return 
    
    # ล้างข้อมูลในช่องกรอก
    username_entry.delete(0, 'end')
    email_entry.delete(0, 'end')  # ล้างช่องกรอก Email
    password_entry.delete(0, 'end')
    confirm_password_entry.delete(0, 'end')

    # ปิดหน้าต่าง signup
    signup.destroy()

    # เปิดไฟล์ login.py
    subprocess.Popen(['python', r"C:\Project_Python\Project\login.py"])

# สร้างฟอร์มการลงทะเบียน
main_frame = ctk.CTkFrame(signup, width=709, height=440, fg_color="#ffebda",border_color="#ffebda")
main_frame.place(relx=0.625, rely=0.622, anchor="center")  # ปรับตำแหน่งขึ้น

# สร้างข้อความและช่องกรอก user
username_label = ctk.CTkLabel(main_frame, text="Username", font=ctk.CTkFont(family='Anuphan', size=20),
                              text_color="#4e342e", width=17, height=5)
username_label.place(relx=0.16, rely=0.21, anchor="center")
username_entry = ctk.CTkEntry(main_frame, width=260, height=50, placeholder_text="",
                              font=ctk.CTkFont(family='Google Fonts', size=18), border_width=4, corner_radius=15,
                              fg_color="#fff7f0", border_color="#fff7f0", text_color="#4e342e")
username_entry.place(relx=0.27, rely=0.30, anchor="center")

# สร้างข้อความและช่องกรอก email
email_label = ctk.CTkLabel(main_frame, text="Email", font=ctk.CTkFont(family='Anuphan', size=20),
                           text_color="#4e342e", width=17, height=5)
email_label.place(relx=0.58, rely=0.21, anchor="center")
email_entry = ctk.CTkEntry(main_frame, width=260, height=50, placeholder_text="",
                           font=ctk.CTkFont(family='Google Fonts', size=18), border_width=4, corner_radius=15,
                           fg_color="#fff7f0", border_color="#fff7f0", text_color="#4e342e")
email_entry.place(relx=0.72, rely=0.3, anchor="center")

# สร้างข้อความและช่องกรอก password
password_label = ctk.CTkLabel(main_frame, text="Password", font=ctk.CTkFont(family='Garuda', size=20),
                              text_color="#4e342e", width=17, height=5)
password_label.place(relx=0.16, rely=0.46, anchor="center")
password_entry = ctk.CTkEntry(main_frame, width=260, height=50, placeholder_text="", show="*",
                              font=ctk.CTkFont(family='Trebuchet MS', size=21), border_width=4, corner_radius=15,
                              fg_color="#fff7f0", border_color="#fff7f0", text_color="#4e342e")
password_entry.place(relx=0.27, rely=0.55, anchor="center")

# สร้างข้อความและช่องกรอก confirm_password
confirm_password_label = ctk.CTkLabel(main_frame, text="Confirm Password", font=ctk.CTkFont(family='Garuda', size=20),
                                      text_color="#4e342e", width=17, height=5)
confirm_password_label.place(relx=0.66, rely=0.46, anchor="center")
confirm_password_entry = ctk.CTkEntry(main_frame, width=260, height=50, placeholder_text="", show="*",
                                      font=ctk.CTkFont(family='Anuphan', size=21), border_width=4, corner_radius=15,
                                      fg_color="#fff7f0", border_color="#fff7f0", text_color="#4e342e")
confirm_password_entry.place(relx=0.72, rely=0.55, anchor="center")

# สร้างปุ่ม Sign up
register_button = ctk.CTkButton(master=signup, text="Sign Up", command=signup_action, width=177, height=60,
                                corner_radius=50, fg_color="#955c45", text_color="white", hover_color="#d9a784",
                                font=ctk.CTkFont(family='Trebuchet MS', size=28))
register_button.place(relx=0.625, rely=0.79, anchor="center")

"""-----------------------"""


# ปุ่มสำหรับแสดง/ซ่อน Password
password_toggle_button = ctk.CTkButton(
    password_entry, 
    text="Show", 
    width=80, 
    height=40, 
    corner_radius=20, 
    command=lambda: toggle_password(password_entry, password_toggle_button), 
    fg_color="#955c45", 
    text_color="white", 
    hover_color="#d9a784", 
    font=ctk.CTkFont(family='Trebuchet MS', size=16)
)
password_toggle_button.place(relx=0.8, rely=0.5, anchor="center")

# ปุ่มสำหรับแสดง/ซ่อน Confirm Password
confirm_password_toggle_button = ctk.CTkButton(
    confirm_password_entry, 
    text="Show", 
    width=80, 
    height=40, 
    corner_radius=20, 
    command=lambda: toggle_password(confirm_password_entry, confirm_password_toggle_button), 
    fg_color="#955c45", 
    text_color="white", 
    hover_color="#d9a784", 
    font=ctk.CTkFont(family='Trebuchet MS', size=16)
)
confirm_password_toggle_button.place(relx=0.8, rely=0.5, anchor="center")
"""-----------------------"""

# เพิ่มการ bind event เมื่อกด Enter จะเรียกฟังก์ชัน signup_action()
signup.bind("<Return>", lambda event: signup_action())

# ฟังก์ชันสำหรับปิดหน้า signup และกลับไป login
def back_to_login(event=None):
    signup.destroy()  # ปิดหน้าต่าง signup
    subprocess.Popen(['python', r"C:\Project_Python\Project\login.py"])  # เปิดไฟล์ login.py
# เพิ่มการ bind event เมื่อกด Esc จะเรียกฟังก์ชัน back_to_login
signup.bind("<Escape>", back_to_login)

signup.mainloop()