import customtkinter as ctk
from PIL import Image  # นำเข้า PIL สำหรับการจัดการรูปภาพ
import tkinter.messagebox as messagebox  # สำหรับการแสดงข้อความ
import subprocess  # ใช้สำหรับเปิดไฟล์ Python อื่น ๆ
import sqlite3  # สำหรับเชื่อมต่อฐานข้อมูล SQLite3
import re  # สำหรับเช็คข้อมูลที่ถูกต้อง เช่น user password and email.

# สร้างและเชื่อมต่อกับฐานข้อมูล SQLite3
database_path = r"C:\Project_Python\database.db"
conn = sqlite3.connect(database_path)
c = conn.cursor()

# ตารางข้อมูลผู้ใช้
c.execute('''
CREATE TABLE IF NOT EXISTS users (
    userid INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    email TEXT UNIQUE,
    password TEXT
    )''')

# ตาราง products 
c.execute('''
CREATE TABLE IF NOT EXISTS products (
    id VARCHAR NOT NULL,
    name TEXT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    stock INTEGER NOT NULL,
    image_path BLOB NOT NULL,
    category TEXT DEFAULT 'Uncategorized'
)
''')

# ตาราง cart 
c.execute('''
    CREATE TABLE IF NOT EXISTS cart (
        id TEXT PRIMARY KEY,  
        name TEXT NOT NULL,
        price REAL NOT NULL,
        quantity INTEGER NOT NULL,
        total_price REAL NOT NULL
    )
''')
c.execute('''
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        product_name TEXT NOT NULL,
        quantity_sold INTEGER NOT NULL,
        total_price DECIMAL(10, 2) NOT NULL,
        sale_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        userid INTEGER NOT NULL,
        username TEXT NOT NULL,
        FOREIGN KEY (userid) REFERENCES users (userid)
    )
''')
conn.commit()


# ฟังก์ชันตรวจสอบ email
def validate_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

# สร้างหน้าต่างหลัก
login = ctk.CTk()
login.title("Login") 
# ขนาดของหน้าต่าง
width = 1525
height = 780
# คำนวณตำแหน่งกลางหน้าจอ
screen_width = login.winfo_screenwidth()  #ดึงความกว้างของหน้าจอที่แสดงผล
screen_height = login.winfo_screenheight() #ดึงความสูงของหน้าจอ
x = (screen_width - width) // 5 #คำนวณตำแหน่ง x เพื่อให้หน้าต่างอยู่ห่างจากด้านซ้ายของหน้าจอ โดยการตั้งค่า x ให้เป็นความกว้างของหน้าจอลบด้วยความกว้างของหน้าต่าง และหารด้วย 5 (จะทำให้หน้าต่างอยู่ห่างจากด้านซ้ายมากขึ้น)
y = (screen_height - height) // 30 #คำนวณตำแหน่ง y ให้หน้าต่างอยู่ห่างจากด้านบนของหน้าจอ โดยการตั้งค่า y ให้เป็นความสูงของหน้าจอลบด้วยความสูงของหน้าต่าง แล้วหารด้วย 30 (ทำให้หน้าต่างไม่อยู่ตรงกลางมากเกินไป แต่จะขยับลงไปเล็กน้อย)
# กำหนดขนาดและตำแหน่งหน้าต่าง
login.geometry(f"{width}x{height}+{x}+{y}") #กำหนดขนาดของหน้าต่างและตำแหน่งหน้าต่างบนหน้าจอ โดยใช้ค่าจากตัวแปร width, height, x, และ y ที่คำนวณไว้ก่อนหน้านี้
login.configure(bg="#ffebda")  # ไม่กำหนดค่า fg_color
login.configure(fg_color="#ffebda")  # กำหนดสีพื้นหลัง

# โหลดภาพพื้นหลังและสร้าง CTkImage โดยกำหนดขนาดให้ตรงกับหน้าจอ
image_path = r"C:\Project_Python\photo\login.png"
bg_image = Image.open(image_path)
bg_photo = ctk.CTkImage(light_image=bg_image, dark_image=bg_image, size=(screen_width, screen_height))
# สร้าง Label สำหรับแสดงภาพพื้นหลัง
background_label = ctk.CTkLabel(login, image=bg_photo, text="")
background_label.place(relx=0.5, rely=0.5, anchor="center")  # ตั้งค่าให้ครอบคลุมทั้งหน้าต่าง

# ฟังก์ชันสำหรับการเปลี่ยนโฟกัส
def focus_next(event):
    event.widget.tk_focusNext().focus()  # ย้ายโฟกัสไปยัง widget ถัดไป
    return "break"  # หยุดการทำงานของเหตุการณ์

"""---------------------"""

# ฟังก์ชันสำหรับ showpassword
def toggle_password(entry, button):
    if entry.cget("show") == "*":
        entry.configure(show="")
        button.configure(text="Hide")
    else:
        entry.configure(show="*")
        button.configure(text="Show")
        

"""---------------------"""


def login_action():
    login_input = user.get()
    password_text = password.get()

    login.update()
    
    if login_input == "adminshop" and password_text == "admin123":
        open_admin_page()
        return
    
    if validate_email(login_input):  # ถ้าเป็นอีเมล
        c.execute("SELECT * FROM users WHERE email = ? AND password = ?", (login_input, password_text))
    else:  # ถ้าเป็นชื่อผู้ใช้
        c.execute("SELECT * FROM users WHERE username = ? AND password = ?", (login_input, password_text))

    result = c.fetchone()
    
    if result:
        logged_in_username = result[1]

        messagebox.showinfo("Success", "Login Successful!")
        
        # ส่ง username ไปหน้า Home_page
        open_Home_page(logged_in_username)  
    else:
        messagebox.showerror("Error", "Invalid username/email or password")



        

# สร้าง user_frame CTkFrame
user_frame = ctk.CTkFrame(login,width=270,height=50,border_color="#ffebda",fg_color="black")
user_frame.place(relx=0.504, rely=0.535, anchor="center")  # วาง CTkFrame กลางหน้าต่าง

# กล่องข้อความสำหรับชื่อผู้ใช้หรืออีเมล ให้อยู่ตรงกลาง login_frame
user = ctk.CTkEntry(user_frame,width=300,height=70,placeholder_text="Username or email",
                    font=ctk.CTkFont(family='Trebuchet MS', size=21), corner_radius=20,
                    fg_color="#ffebda", border_color="#ffebda", text_color="#4e342e")
user.place(relx=0.5, rely=0.5, anchor="center")
user.bind("<Return>", focus_next) # ผูกเหตุการณ์กด Enter กับฟังก์ชัน 

# สร้าง password_frame CTkFrame
password_frame = ctk.CTkFrame(login, width=275, height=45, border_color="#ffebda", fg_color="#ffebda")
password_frame.place(relx=0.508, rely=0.632, anchor="center")

# กล่องข้อความสำหรับรหัสผ่าน ให้อยู่ตรงกลาง login_frame
password = ctk.CTkEntry(password_frame,width=310,height=65,placeholder_text="Password",  # ข้อความที่แสดงเมื่อช่องว่าง
                        show="*",font=ctk.CTkFont(family='Trebuchet MS', size=21),corner_radius=20,# สีขอบ
                        fg_color="#ffebda",border_color="#ffebda",text_color="#4e342e")
password.place(relx=0.504, rely=0.5, anchor="center")  # ตั้งค่าตำแหน่งให้ตรงกลางของ Frame
password.bind("<Return>",lambda event: login_action())  # กด Enter เพื่อทำการล็อกอิน (เปลี่ยนไปตามที่ต้องการ)

"""---------------------"""
# สร้างปุ่ม Show/Hide
toggle_button = ctk.CTkButton(
    password_frame,
    text="Show",font=ctk.CTkFont(family='Trebuchet MS', size=19),
    command=lambda: toggle_password(password, toggle_button),width=60, height=40, corner_radius=20, 
    fg_color="#ff9f9b",border_color="#ffebda", hover_color="#e07373",  text_color="white"  
)
toggle_button.place(relx=0.84, rely=0.45, anchor="center")

"""---------------------"""


# สร้างปุ่ม Login
login_button = ctk.CTkButton(login,text="Log in",command=login_action,width=177,height=50,
                            corner_radius=20,fg_color="#ff9f9b",text_color="white",hover_color="#e07373",
                            font=ctk.CTkFont(family='Trebuchet MS', size=28))
login_button.place(relx=0.5, rely=0.795, anchor="center")  # วางปุ่มกลางหน้าต่าง

 # ฟังก์ชันสำหรับการเปลี่ยนข้อความ
def on_enter(event):
    sign_up_text.configure(fg_color="transparent")  # เปลี่ยนสีพื้นหลังให้โปร่งใส
    sign_up_text.configure(text="Sign Up", font=ctk.CTkFont(family='Gotham', size=13,weight="bold", underline=True))  # ขีดเส้นใต้ข้อความ
def on_leave(event):
    sign_up_text.configure(fg_color="transparent")  # เปลี่ยนสีพื้นหลังให้โปร่งใส
    sign_up_text.configure(text="Sign Up", font=ctk.CTkFont(family='Gotham', size=13, underline=False))  # ยกเลิกขีดเส้นใต้ข้อความ

# สร้างข้อความ Sign Up ที่คลิกได้
sign_up_text = ctk.CTkLabel(login, text="Sign Up", font=ctk.CTkFont(family='Gotham', size=13),
                            width=17,height=5,text_color="#e07373")
sign_up_text.place(relx=0.538, rely=0.845, anchor="center")  # วางข้อความ Sign Up ที่ตำแหน่งที่ต้องการ

# ฟังก์ชันสำหรับการเปิดหน้าลงทะเบียน
def open_signup():
    login.destroy()  # ปิดหน้าต่าง login
    subprocess.Popen(['python',r"C:\Project_Python\Project\signup.py"])  # เปิดไฟล์ signup.py

sign_up_text.bind("<Button-1>", lambda event: open_signup())  # เชื่อมต่อไปยังฟังก์ชัน open_signup
sign_up_text.bind("<Enter>", on_enter)  # ขีดเส้นใต้เมื่อเมาส์เข้า
sign_up_text.bind("<Leave>", on_leave)  # ยกเลิกขีดเส้นใต้เมื่อเมาส์ออก

# สร้างป้ายข้อความ
label = ctk.CTkLabel(
    login, text="Don't have an account? ",font=ctk.CTkFont(family='Gotham', size=12,)
    ,text_color="#4e342e",width=17,height=5)
label.place(relx=0.48, rely=0.845, anchor="center")

# ปิดการเชื่อมต่อฐานข้อมูลเมื่อปิดโปรแกรม
login.protocol("WM_DELETE_WINDOW", lambda: [conn.close(), login.destroy()])

def open_Home_page(logged_in_username):
    login.destroy()
    subprocess.Popen(['python', r"C:\Project_Python\Project\Home_page_update.py", logged_in_username])
    
# ฟังก์ชันสำหรับปิดหน้า signup และกลับไป login
def back_to_login(event=None):
    login.destroy()  # ปิดหน้าต่าง signup
    subprocess.Popen(['python', r"C:\Project_Python\Project\Home_page.py"])  # เปิดไฟล์ login.py

login.bind("<Escape>", back_to_login)

"""___________________________________"""

def open_admin_page():
    login.destroy()  # ปิดหน้าต่าง login
    subprocess.Popen(['python', r"C:\Project_Python\Project\page admin.py"])  
login.bind("<Escape>", back_to_login)    

"""___________________________________"""

def update_categories():
    try:
        conn = sqlite3.connect(database_path)
        cursor = conn.cursor()

        # อัปเดตหมวดหมู่ของสินค้า 
        cursor.execute("UPDATE products SET category = 'String' WHERE id LIKE 'ST%'")
        cursor.execute("UPDATE products SET category = 'Woodwind' WHERE id LIKE 'WO%'")
        cursor.execute("UPDATE products SET category = 'Brass' WHERE id LIKE 'BR%'")
        cursor.execute("UPDATE products SET category = 'Percussion' WHERE id LIKE 'PE%'")
        cursor.execute("UPDATE products SET category = 'Keyboard Instruments' WHERE id LIKE 'KE%'")

        conn.commit()
        print("Categories updated successfully.")
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    finally:
        conn.close()

# เรียกฟังก์ชันนี้เพื่ออัปเดตหมวดหมู่
update_categories()


login.mainloop()
conn.close()




























































# def reset_sales_table():
#     try:
#         # เชื่อมต่อฐานข้อมูล
#         conn = sqlite3.connect("database.db")
#         c = conn.cursor()
#         # ลบตาราง sales ถ้ามีอยู่
#         c.execute("DROP TABLE IF EXISTS sales")
        
#         # สร้างตาราง sales ใหม่
#         c.execute('''
#             CREATE TABLE IF NOT EXISTS sales (
#                 id INTEGER PRIMARY KEY AUTOINCREMENT,
#                 order_id INTEGER NOT NULL,
#                 product_name TEXT NOT NULL,
#                 quantity_sold INTEGER NOT NULL,
#                 total_price DECIMAL(10, 2) NOT NULL,
#                 sale_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#                 userid INTEGER NOT NULL,
#                 username TEXT NOT NULL,
#                 FOREIGN KEY (userid) REFERENCES users (userid)
#             )
#         ''')
        
#         conn.commit()  # บันทึกการเปลี่ยนแปลง
#         print("Successfully reset the sales table.")

#     except sqlite3.Error as e:
#         print(f"Database error: {e}")
#     finally:
#         # ปิดการเชื่อมต่อฐานข้อมูล
#         conn.close()
# reset_sales_table()

