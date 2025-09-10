#____________________________ ส่วน Import และ การตั้งค่าพื้นฐาน   _____________________________

import customtkinter as ctk
import tkinter.messagebox as messagebox   # สำหรับการแสดงข้อความ
import subprocess  # ใช้สำหรับเปิดไฟล์ Python อื่น ๆ
import sqlite3  # สำหรับเชื่อมต่อฐานข้อมูล SQLite3
import tkinter as tk
import sys #ใช้สำหรับการจัดการ ระบบและการทำงานของ Python
import warnings #ใช้สำหรับจัดการ แสดงคำเตือน
import os  #ใช้สำหรับ การจัดการระบบไฟล์และระบบปฏิบัติการ
import re
import webbrowser

from tkinter import messagebox
from PIL import Image, ImageTk

from reportlab.lib.pagesizes import A4 #ใช้กำหนดขนาดกระดาษ A4 สำหรับสร้าง PDF
from reportlab.pdfgen import canvas #ใช้สร้าง PDF 
from reportlab.pdfbase.ttfonts import TTFont #ใช้ลงทะเบียนฟอนต์ TrueType (TTF)
from reportlab.pdfbase import pdfmetrics #ใช้สำหรับการจัดการฟอนต์ใน ReportLab

from datetime import datetime #ใช้สำหรับนำเข้าค่าเวลา


# ซ่อนคำเตือนจาก customtkinter
warnings.filterwarnings("ignore", category=UserWarning, module="customtkinter")

#รับข้อมูล users จาก login 
if len(sys.argv) > 1:
    logged_in_username = sys.argv[1]  # รับ username ที่ส่งมาจาก login.py
else:
    logged_in_username = None  # ถ้าไม่มี username ให้กำหนดเป็น None

# ฟังก์ชันสร้าง CTkImage และสามารถใช้ในไลบรารี Pillow PIL ได้
def create_ctk_image(image_path, size):
    img = Image.open(image_path)  # โหลดภาพจากไฟล์
    img_resized = img.resize(size)  # ปรับขนาดภาพตามที่ต้องการ
    return ctk.CTkImage(light_image=img_resized, dark_image=img_resized, size=size)
        
        
#____________________________ ส่วน Database  _____________________________
    
    

"""__________________________ ส่วนการเชื่อมต่อ Database _____________________________"""

database_path = r"C:\Project_Python\database.db"

# ฟังก์ชันเชื่อมต่อฐานข้อมูลและส่งคืน connection และ cursor
def connect_db():
   
    conn = sqlite3.connect(database_path)
    c = conn.cursor()
    return conn, c  # ส่งคืนทั้ง connection และ cursor


# ฟังก์ชันปิดการเชื่อมต่อฐานข้อมูล
def disconnect_db(conn, c):
    c.close()  # ปิด cursor
    conn.commit()  # บันทึกการเปลี่ยนแปลง
    conn.close()  # ปิด connection



"""________________________ ส่วนจัดการข้อมูลใน Database ___________________________"""



# ฟังก์ชันสำหรับโหลดข้อมูลสินค้าตามหมวดหมู่
def load_products_by_category(category_name):
    """โหลดข้อมูลสินค้าจากฐานข้อมูลตามหมวดหมู่"""
    try:
        conn , c =connect_db()

        # ดึงข้อมูลสินค้าตามหมวดหมู่
        c.execute("SELECT id, name, price, image_path, stock FROM products WHERE category = ?", (category_name,))
        rows = c.fetchall() #ใช้สำหรับดึง ผลลัพธ์ทั้งหมด ของคำสั่ง SQL ในรูปแบบ tuples

        # จัดข้อมูลให้อยู่ในรูปแบบลิสต์
        products = [
            {
                "id": row[0],
                "name": row[1],
                "price": f"${row[2]:,.2f}",
                "image_path": row[3],
                "stock": row[4]
            }
            for row in rows
        ]

        return products
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return []
    finally:
        disconnect_db(conn, c)


def load_cart_from_db():
    try:
        conn, c = connect_db()  # เชื่อมต่อฐานข้อมูล
        c.execute('SELECT id, name, price, quantity, total_price FROM cart')
        rows = c.fetchall()

        # แปลงข้อมูลจากฐานข้อมูลกลับมาเป็นลิสต์
        cart.clear()  # ล้างตะกร้าปัจจุบันก่อนโหลดใหม่
        for row in rows:
            cart.append({
                'id': row[0],
                'name': row[1],
                'price': f"${row[2]:,.2f}",
                'quantity': row[3],
                'total_price': row[4]
            })
        print("โหลดข้อมูลจากฐานข้อมูลเรียบร้อยแล้ว!")
    except sqlite3.Error as e:
        print(f"เกิดข้อผิดพลาด: {e}")
    finally:
        disconnect_db(conn, c)


def save_cart_to_db(cart):
    try:
        conn, c = connect_db()  # เชื่อมต่อฐานข้อมูล
        
        for item in cart:
            # ตรวจสอบว่าสินค้ามีอยู่ในฐานข้อมูลหรือไม่
            c.execute("SELECT COUNT(*) FROM cart WHERE id = ?", (item['id'],))
            exists = c.fetchone()[0] > 0

            if exists:
                # อัปเดตข้อมูลสินค้าในฐานข้อมูล
                c.execute('''
                    UPDATE cart
                    SET name = ?, price = ?, quantity = ?, total_price = ?
                    WHERE id = ?
                ''', (
                    item['name'],
                    float(item['price'].strip('$').replace(',', '')),
                    item['quantity'],
                    item['total_price'],
                    item['id']
                ))
            else:
                # เพิ่มสินค้าใหม่ในฐานข้อมูล
                c.execute('''
                    INSERT INTO cart (id, name, price, quantity, total_price)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    item['id'],
                    item['name'],
                    float(item['price'].strip('$').replace(',', '')),
                    item['quantity'],
                    item['total_price']
                ))
        
        conn.commit()
        print("บันทึกข้อมูลลงฐานข้อมูลเรียบร้อยแล้ว!")
    except sqlite3.Error as e:
        print(f"เกิดข้อผิดพลาด: {e}")
    finally:
        disconnect_db(conn, c)


def check_stock(product_id, new_quantity):
    conn, c = connect_db()
    try:
        c.execute("SELECT stock FROM products WHERE id = ?", (product_id,))
        stock = c.fetchone()
        if stock and stock[0] >= new_quantity:
            return True
        return False
    except Exception as e:
        print(f"Error checking stock: {e}")
        return False
    finally:
        disconnect_db(conn, c)

                             
                             
#____________________________ ส่วนการจัดการสินค้า _____________________________



"""__________________________ การจัดการสินค้า _____________________________"""



cart = []
def add_to_cart(product_name, product_price, quantity, product_menu):
    try:
        conn, c = connect_db()
        
        # ตรวจสอบว่าจำนวนเป็นตัวเลขและมากกว่า 0
        quantity = int(quantity)
        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0")

        # ดึงข้อมูลสินค้า (id และ stock) จากฐานข้อมูล products
        c.execute("SELECT id, stock FROM products WHERE name = ?", (product_name,))
        result = c.fetchone()
        if result is None:
            raise ValueError("Product not found in database")

        product_id, available_stock = result
        if quantity > available_stock:
            raise ValueError(f"Insufficient stock! Only {available_stock} available.")

        # คำนวณราคารวมของสินค้านี้
        item_price = float(product_price.strip('$').replace(',', ''))  # ราคาต่อชิ้น
        item_total_price = item_price * quantity  # ราคาของจำนวนที่เพิ่ม

        # ตรวจสอบว่าสินค้านั้นอยู่ในตะกร้าแล้วหรือยังในฐานข้อมูล
        c.execute("SELECT quantity FROM cart WHERE id = ?", (product_id,))
        existing_cart_item = c.fetchone()

        if existing_cart_item:
            # หากมีสินค้าในตะกร้าอยู่แล้ว ให้เพิ่มจำนวน
            new_quantity = existing_cart_item[0] + quantity
            new_total_price = item_price * new_quantity
            c.execute(
                "UPDATE cart SET quantity = ?, total_price = ? WHERE id = ?",
                (new_quantity, new_total_price, product_id)
            )
        else:
            # หากยังไม่มีสินค้าในตะกร้า ให้เพิ่มใหม่
            c.execute(
                "INSERT INTO cart (id, name, price, quantity, total_price) VALUES (?, ?, ?, ?, ?)",
                (product_id, product_name, item_price, quantity, item_total_price)
            )

        conn.commit()  # บันทึกการเปลี่ยนแปลงในฐานข้อมูล

        # อัปเดตตัวแปร `cart` ในโปรแกรม
        cart.append({
            "id": product_id,
            "name": product_name,
            "price": f"${item_price:,.2f}",
            "quantity": quantity,
            "total_price": item_total_price
        })

        messagebox.showinfo(
            "เพิ่มลงตะกร้า",
            message=f"{product_name} ({quantity} ชิ้น) ได้ถูกเพิ่มลงในตะกร้า! (ราคารวม {item_total_price:,.2f} $)"
        )

        # ปิดหน้าต่าง popup หลังจากเพิ่มสินค้าลงตะกร้า
        product_menu.destroy()

    except ValueError as e:
        messagebox.showerror("ข้อผิดพลาด", str(e))
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        disconnect_db(conn, c)
        
        
# ปุ่มแก้ไขสินค้า
def edit_item(cart_window, item):

    if not item:
        messagebox.showerror("ข้อผิดพลาด", "ไม่สามารถแก้ไขได้ เนื่องจากไม่มีข้อมูลสินค้า")
        return

    cart_window.grab_release()

    # สร้างหน้าต่างใหม่สำหรับแก้ไขจำนวนสินค้า
    edit_window = ctk.CTkToplevel(cart_window)
    edit_window.title("แก้ไขจำนวนสินค้า")
    edit_window.geometry("400x200")
    edit_window.lift()
    edit_window.focus_force()
    edit_window.grab_set()

    product_label = ctk.CTkLabel(
        edit_window,
        text=f"สินค้า: {item['name']}",
        font=ctk.CTkFont(size=20, weight="bold")
    )
    product_label.pack(pady=(20, 10))

    quantity_label = ctk.CTkLabel(
        edit_window,
        text="จำนวนใหม่:",
        font=ctk.CTkFont(size=16)
    )
    quantity_label.pack(pady=(10, 5))

    quantity_entry = ctk.CTkEntry(edit_window, font=ctk.CTkFont(size=16))
    quantity_entry.pack(pady=(5, 10))

    def confirm_edit():
        try:
            new_quantity = int(quantity_entry.get())
            if new_quantity <= 0:
                raise ValueError("จำนวนต้องมากกว่า 0")
            edit_window.destroy()  # ปิดหน้าต่างแก้ไข
            
            # ตรวจสอบ stock
            if not check_stock(item['id'], new_quantity):
                raise ValueError("จำนวนสินค้าเกินจำนวนที่มีในสต็อก!")
            edit_window.destroy()  # ปิดหน้าต่างแก้ไข
            

            # อัปเดตข้อมูลสินค้า
            item['quantity'] = new_quantity
            unit_price = float(item['price'].strip('$').replace(',', ''))
            item['total_price'] = unit_price * new_quantity

            save_cart_to_db(cart)

            messagebox.showinfo("สำเร็จ", f"แก้ไขจำนวนสินค้า {item['name']} เป็น {new_quantity} เรียบร้อยแล้ว!")
            edit_window.destroy()  # ปิดหน้าต่างแก้ไข
            cart_window.destroy()
            view_cart()
        except ValueError as e:
            messagebox.showerror("ข้อผิดพลาด", str(e))

    confirm_button = ctk.CTkButton(
        edit_window,
        text="ยืนยัน",
        command=confirm_edit,
        fg_color="#32CD32",
        text_color="white"
    )
    confirm_button.pack(pady=(10, 10))

    cancel_button = ctk.CTkButton(
        edit_window,
        text="ยกเลิก",
        command=edit_window.destroy,
        fg_color="#e74c3c",
        text_color="white"
    )
    cancel_button.pack(pady=(5, 20))

def delete_to_cart_by_name(product_name, cart_window):
    
    try:
        # เชื่อมต่อฐานข้อมูล
        conn, c = connect_db()
        
        # ลบสินค้าออกจากตะกร้า
        item_to_delete = next((item for item in cart if item['name'] == product_name), None)
        if not item_to_delete:
            messagebox.showwarning("ไม่พบสินค้า", f"ไม่พบสินค้า {product_name} ในตะกร้า!")
            return
        cart.remove(item_to_delete)

        # ลบข้อมูลออกจากฐานข้อมูล
        conn.execute('DELETE FROM cart WHERE name = ?', (product_name,))
        conn.commit()
            
        messagebox.showinfo("ลบสินค้า", f"สินค้า {product_name} ถูกลบออกจากตะกร้าแล้ว!")
            
        cart_window.destroy()  # ปิดหน้าต่างปัจจุบัน
        view_cart()  # เปิดหน้าต่างใหม่เพื่อรีเฟรชข้อมูล
        
    except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"เกิดข้อผิดพลาด: {str(e)}")        
    finally:
        disconnect_db(conn, c)



"""__________________________ แสดงสินค้าในตะกร้า _____________________________"""



def view_cart():
    print("view_cart function called!")  # เพื่อตรวจสอบว่าเรียกฟังก์ชันได้
    conn, c = connect_db()
    load_cart_from_db()  # โหลดข้อมูลจากฐานข้อมูลเสมอก่อนแสดง

    if not cart:
        messagebox.showerror("ตะกร้าสินค้า", "ไม่มีสินค้าในตะกร้า")
        return

    # สร้างหน้าต่างใหม่สำหรับแสดงสินค้าที่อยู่ในตะกร้า
    cart_window = ctk.CTkToplevel(Home_page_update)  # สร้างหน้าต่างใหม่
    cart_window.title("ตะกร้าสินค้า")  # ตั้งชื่อหน้าต่าง
    cart_window.configure(fg_color="#213555")  # กำหนดสีพื้นหลัง
    cart_window.geometry("1000x700+10+50")  # ตั้งค่าขนาดและตำแหน่ง

    cart_window.lift()
    cart_window.focus_force()
    cart_window.grab_set()

    # หัวข้อ
    cart_label = ctk.CTkLabel(cart_window, text="Cart",
                              font=ctk.CTkFont(family='Prompt', size=30, weight="bold", slant='roman'),
                              text_color="#ffffff")
    cart_label.pack(padx=10, pady=(30, 20))

    # สร้าง Scrollable Frame
    frame_height = min(len(cart) * 50, 300)
    scrollable_frame = ctk.CTkScrollableFrame(
        cart_window,
        width=500,
        height=frame_height,
        fg_color="#D8C4B6"
    )
    scrollable_frame.pack(padx=(20, 20), pady=(10, 20), fill="x")

    # แสดงรายการสินค้าในตะกร้า
    total_price = 0
    for index, item in enumerate(cart):
        total_price += item["total_price"]

        item_frame = ctk.CTkFrame(scrollable_frame, fg_color="#F5EFE7", corner_radius=5)
        item_frame.pack(fill="x", padx=5, pady=5)

        item_label = ctk.CTkLabel(
            item_frame,
            text=f"{index + 1}. {item['name']} | ราคา: {item['price']} | จำนวน: {item['quantity']} | รวม: {item['total_price']:,.2f} $",
            font=ctk.CTkFont(family='MyFont', size=16, weight="normal", slant='roman'),
            text_color="black",
            anchor="w"
        )
        item_label.pack(side="left", padx=10)

        delete_button = ctk.CTkButton(
            item_frame,
            text="ลบสินค้า",
            command=lambda name=item.get('name', None): delete_to_cart_by_name(name, cart_window),
            fg_color="#e74c3c",
            text_color="white",
            hover_color="#c0392b",
            corner_radius=5,
            width=80,
        )
        delete_button.pack(side="right", padx=10)
        
        # ปุ่มแก้ไขสินค้า
        edit_button = ctk.CTkButton(
            item_frame,
            text="แก้ไข",
            command=lambda item=item: edit_item(cart_window, item),  # ส่งข้อมูล item
            fg_color="#FFA500",
            text_color="white",
            hover_color="#FF8C00",
            corner_radius=5,
            width=80,
        )
        edit_button.pack(side="right", padx=10)

    # แสดงราคารวมทั้งหมด
    total_label = ctk.CTkLabel(
        cart_window,
        text=f"ราคารวมทั้งหมด: {total_price:,.2f} $",
        font=ctk.CTkFont(family='MyFont', size=18, weight="normal", slant='roman'),
        text_color="#ff6347"
    )
    total_label.pack(pady=(10, 20))


    # ปุ่มชำระเงิน
    payment_button = ctk.CTkButton(
        cart_window,
        text="ชำระเงิน",
        fg_color="#32CD32",
        text_color="white",
        font=ctk.CTkFont(family='MyFont', size=18, weight="normal", slant='roman'),
        command=lambda: show_payment_window(cart_window, total_price),
        width=150,  # กำหนดความกว้างของปุ่ม
        corner_radius=20  # กำหนดมุมมนของปุ่ม
    )
    payment_button.pack(pady=(0, 10))

    # ปุ่มปิดหน้าต่าง
    close_button = ctk.CTkButton(
        cart_window,
        text="ปิด",
        command=cart_window.destroy,
        width=100,  # กำหนดความกว้างของปุ่ม
        corner_radius=20  # กำหนดมุมมนของปุ่ม
    )
    close_button.pack(pady=(0, 20))
    disconnect_db(conn, c)
    
def show_payment_window(cart_window,total_price):
    global payment_window  # ทำให้ payment_window เป็นตัวแปร global

    # คำนวณตำแหน่งของหน้าต่างหลัก
    cart_window_x = cart_window.winfo_rootx() # ดึงตำแหน่ง x ของมุมบนซ้ายของหน้าต่าง cart_window บนหน้าจอ
    cart_window_y = cart_window.winfo_rooty() #ดึงตำแหน่ง y ของมุมบนซ้ายของหน้าต่าง cart_window บนหน้าจอ 
    cart_window_width = cart_window.winfo_width() #ดึงความกว้างของหน้าต่าง cart_window
    # ตั้งค่าตำแหน่งของหน้าต่างใหม่ให้แสดงทางขวา
    payment_window = ctk.CTkToplevel(cart_window)
    payment_window.title("รายละเอียดการชำระเงิน")
    payment_window.geometry(f"350x500+{cart_window_x + cart_window_width + 10}+{cart_window_y}") #กำหนดตำแหน่งของหน้าต่างใหม่ให้แสดงอยู่ทางขวาของหน้าต่างหลัก (cart_window).cart_window_x และ cart_window_width จะถูกใช้เพื่อหาตำแหน่ง x ของหน้าต่างหลัก และเพิ่ม 10 พิกเซลเพื่อให้หน้าต่างใหม่แสดงอยู่ข้างๆ.cart_window_y ใช้เพื่อให้ตำแหน่ง y ของหน้าต่างใหม่ตรงกับตำแหน่ง y ของหน้าต่างหลัก.
    payment_window.lift()
    payment_window.focus_force()
    payment_window.grab_set()
    payment_window.configure(fg_color="#1d3557")  # กำหนดสีพื้นหลัง

    # แสดงภาพ QR Code
    try:
        img = Image.open(r"C:\Project_Python\photo\QR.jpg")  # เปิดไฟล์ภาพ
        img = img.resize((300, 400))  # ปรับขนาดภาพ
        img_tk = ImageTk.PhotoImage(img)  # แปลงภาพ
        image_label = ctk.CTkLabel(payment_window, image=img_tk, text="")
        image_label.image = img_tk  # เก็บอ้างอิง
        image_label.pack(pady=10)
    except Exception as e:
        # หากเกิดข้อผิดพลาดจะแสดงข้อความแทน
        error_label = ctk.CTkLabel(
            payment_window,
            text="ไม่สามารถแสดง QR Code ได้",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="red"
        )
        error_label.pack(pady=10)

    confirm_button = ctk.CTkButton(
        payment_window,
        text="ยืนยันการชำระเงิน",
        fg_color="#32CD32",
        text_color="white",
        font=ctk.CTkFont(size=16, weight="normal"),
        command=lambda: proceed_to_payment(cart_window, cart, logged_in_username, scroll_frame),  # ส่ง scroll_frame
        width=150,  # กำหนดความกว้างของปุ่ม
        corner_radius=20  # กำหนดมุมมนของปุ่ม
    )
    confirm_button.pack(pady=10)

    close_button = ctk.CTkButton(
        payment_window,
        text="ปิด",
        font=ctk.CTkFont(size=20, weight="normal"),
        command=payment_window.destroy,  # ปิดหน้าต่าง
        width=100,  # กำหนดความกว้างของปุ่ม
        corner_radius=20  # กำหนดมุมมนของปุ่ม
    )
    close_button.pack(pady=5)


def show_receipt_window(order_id, customer_name, items, total_price):
    # สร้างหน้าต่างใหม่สำหรับใบเสร็จ
    receipt_window = ctk.CTkToplevel()
    receipt_window.title("ใบเสร็จ")
    # ขนาดหน้าต่าง
    window_width = 500
    window_height = 800
    # คำนวณตำแหน่งที่จะเปิดที่มุมซ้ายสุด
    x_pos = 0  # ให้แสดงที่มุมซ้ายสุด ตำแหน่ง x_pos ตั้งเป็น 0 เพื่อให้หน้าต่างแสดงที่ขอบซ้ายสุดของหน้าจอ.
    y_pos = 0  # ให้แสดงที่มุมบนสุด ตำแหน่ง y_pos ตั้งเป็น 0 เพื่อให้หน้าต่างแสดงที่ขอบบนสุดของหน้าจอ.

    # ตั้งค่าตำแหน่งของหน้าต่าง
    receipt_window.geometry(f"{window_width}x{window_height}+{x_pos}+{y_pos}")
    
    # หมายเลขคำสั่งซื้อ  
    order_label = ctk.CTkLabel(receipt_window, text=f"หมายเลขคำสั่งซื้อ: {order_id}", font=("Arial", 16))
    order_label.pack(pady=(10, 0))
    
    # รายการสินค้า
    items_frame = ctk.CTkFrame(receipt_window)
    items_frame.pack(pady=(20, 10), padx=10, fill="both", expand=True)

    # หัวตาราง
    header_label_name = ctk.CTkLabel(items_frame, text="ชื่อสินค้า", font=("Arial", 14, "bold"))
    header_label_name.grid(row=0, column=0, padx=5, pady=2, sticky="n")

    header_label_quantity = ctk.CTkLabel(items_frame, text="จำนวน", font=("Arial", 14, "bold"))
    header_label_quantity.grid(row=0, column=1, padx=5, pady=2, sticky="n")

    header_label_price = ctk.CTkLabel(items_frame, text="รวมราคา (บาท)", font=("Arial", 14, "bold"))
    header_label_price.grid(row=0, column=2, padx=5, pady=2, sticky="n")

    # กำหนด column และ row ให้อยู่ในรูปแบบที่เท่ากัน
    items_frame.grid_columnconfigure(0, weight=1)
    items_frame.grid_columnconfigure(1, weight=1)
    items_frame.grid_columnconfigure(2, weight=1)

    # รายการสินค้า
    for i, item in enumerate(items, start=1):
        item_name_label = ctk.CTkLabel(items_frame, text=item['name'], font=("Arial", 14))
        item_name_label.grid(row=i, column=0, padx=10, pady=5, sticky="n")

        item_quantity_label = ctk.CTkLabel(items_frame, text=f"{item['quantity']}", font=("Arial", 14))
        item_quantity_label.grid(row=i, column=1, padx=10, pady=5, sticky="n")

        item_price_label = ctk.CTkLabel(items_frame, text=f"{item['total_price']:,.2f}", font=("Arial", 14))
        item_price_label.grid(row=i, column=2, padx=10, pady=5, sticky="n")

    # ราคารวมทั้งหมด
    total_label = ctk.CTkLabel(receipt_window, text=f"รวมทั้งหมด ฿{total_price:,.2f}", font=("Arial", 18, "bold"))
    total_label.pack(pady=(20, 10))

    # ปุ่มปิดหน้าต่าง
    close_button = ctk.CTkButton(receipt_window, text="ปิด", command=receipt_window.destroy)
    close_button.pack(pady=(10, 20))

    

def proceed_to_payment(cart_window, cart, logged_in_username, home_frame):
    try:
        conn, c = connect_db()

        # ดึง userid จาก username
        c.execute("SELECT userid FROM users WHERE username = ?", (logged_in_username,))
        userid_result = c.fetchone()
        if userid_result is None:
            raise ValueError(f"User '{logged_in_username}' not found in database.")
        userid = userid_result[0]

        # สร้าง order_id สำหรับคำสั่งซื้อ
        order_id = get_new_order_id(c)
        
        sale_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # ลด stock ใน products และบันทึกการขาย
        for item in cart:
            c.execute("SELECT stock FROM products WHERE id = ?", (item["id"],))
            result = c.fetchone()
            if result is None:
                raise ValueError(f"Product {item['name']} not found in database.")

            available_stock = result[0]
            if item["quantity"] > available_stock:
                raise ValueError(f"Insufficient stock for {item['name']}. Only {available_stock} available.")

            new_stock = available_stock - item["quantity"]
            c.execute("UPDATE products SET stock = ? WHERE id = ?", (new_stock, item["id"]))

            # เพิ่มข้อมูลคำสั่งซื้อพร้อมเวลา
            c.execute(
                """
                INSERT INTO sales (order_id, product_name, quantity_sold, total_price, username, userid, sale_time)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (order_id, item["name"], item["quantity"], item["total_price"], logged_in_username, userid, sale_time)
            )

        conn.commit()
        

        # ดึงข้อมูลใบเสร็จ
        order_data = fetch_order_data(order_id=order_id, username=logged_in_username)

        # สร้างใบเสร็จ PDF
        file_path = r"C:\Project_Python\pdf"
        create_receipt_pdf(
            order_id=order_id,
            customer_name=order_data["customer_name"],
            items=order_data["items"],
            total_price=order_data["total_price"],
            file_path=f"{file_path}\\receipt_{order_id}.pdf"
        )

        # ลบรายการในตะกร้าสินค้า
        c.execute("DELETE FROM cart")
        messagebox.showinfo("สำเร็จ", "การชำระเงินสำเร็จและข้อมูลการขายถูกบันทึกเรียบร้อยแล้ว!")

        # ปิดหน้าต่างการชำระเงินและตะกร้าสินค้า
        if 'payment_window' in locals() and payment_window.winfo_exists():
            payment_window.destroy()

        if cart_window is not None:
            cart_window.destroy()

        # แสดงหน้าต่างใบเสร็จ
        show_receipt_window(
            order_id=order_id,
            customer_name=order_data["customer_name"],
            items=order_data["items"],
            total_price=order_data["total_price"]
        )
        
        #เปิดหน้าต่างที่เป็น PDF เผื่อให้ลูกค้าโหลด
        open_PDF()

        # รีเฟรชหน้า Home Page Update
        refresh_home_page(home_frame)

    except ValueError as e:
        messagebox.showerror("ข้อผิดพลาด", str(e))
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        disconnect_db(conn, c)

def get_new_order_id(cursor):
    cursor.execute("SELECT MAX(order_id) FROM sales")
    max_order_id = cursor.fetchone()[0]
    return max_order_id + 1 if max_order_id else 1

def refresh_home_page(home_frame):
    # ลบเฉพาะ Widget ที่เกี่ยวข้องกับสินค้า
    for widget in home_frame.winfo_children():
        if hasattr(widget, 'category_name'):  # ตรวจสอบว่ามี attribute category_name
            widget.destroy()

    # โหลดข้อมูลสินค้าใหม่
    conn, c = connect_db()
    try:
        c.execute("SELECT DISTINCT category FROM products")
        categories = [row[0] for row in c.fetchall()]
        for category in categories:
            display_products_by_category(category, home_frame)
    finally:
        disconnect_db(conn, c)

def open_PDF():

    folder_path = r"C:\Project_Python\pdf" 

    # ดึงรายชื่อไฟล์ทั้งหมดในโฟลเดอร์
    files = [f for f in os.listdir(folder_path) if f.endswith(".pdf")]

    # ใช้ Regular Expression หาตัวเลขท้ายชื่อไฟล์
    def extract_number(filename):
        match = re.search(r"(\d+)", filename)
        return int(match.group(1)) if match else 0

    # หาไฟล์ที่มีเลขมากสุด
    max_file = max(files, key=extract_number)
    print("ไฟล์ที่มีเลขมากสุด:", max_file)
    
    pdf_file = os.path.abspath(os.path.join(folder_path, max_file))  # รวม path เต็ม

    print(f"เปิดไฟล์: {pdf_file}")
    webbrowser.open(f"file:///{pdf_file}")
    
    
#____________________________ ส่วนแสดงผล UI  ____________________________________

"""__________________________ แสดงสินค้าในหมวดหมู่ ________________________"""


def display_products_by_category(category_name, scroll_frame):
    """แสดงสินค้าใน GUI ตามหมวดหมู่"""
    products = load_products_by_category(category_name)

    # สร้างกรอบสำหรับหมวดหมู่สินค้า
    category_frame = ctk.CTkFrame(scroll_frame, fg_color="#FFFFFF")
    category_frame.category_name = f"category_{category_name}"  
    category_frame.pack(pady=(20, 10), fill="x")

    # ชื่อหมวดหมู่
    title_label = ctk.CTkLabel(
        category_frame,
        text=category_name + " ",  
        font=ctk.CTkFont(size=25, weight='bold', slant='italic'),
        text_color="Black",
        wraplength=400
    )
    title_label.pack(padx=10, pady=(20, 10), anchor="center")

    separator = tk.Frame(category_frame, height=2, bg="#ededed")
    separator.pack(fill="x", padx=10, pady=(0, 10))

    # กรอบสำหรับสินค้า
    products_frame = ctk.CTkFrame(category_frame, fg_color="#FFFFFF")
    products_frame.pack(pady=(0, 10))

    for i, product in enumerate(products):
        product_frame = ctk.CTkFrame(products_frame, width=200, height=250, fg_color="#f5ebe0", corner_radius=10)
        product_frame.product_id = product['id']  # เพิ่มแอตทริบิวต์ใหม่
        row, col = divmod(i, 4)
        product_frame.grid(row=row, column=col, padx=40, pady=20)

        # แสดงรูปภาพสินค้า
        product_image = create_ctk_image(product["image_path"], (150, 150))
        product_image_label = ctk.CTkLabel(product_frame, image=product_image, text="")
        product_image_label.image = product_image
        product_image_label.place(relx=0.5, rely=0.4, anchor="center")

        # ใช้ฟังก์ชันแยกสำหรับแต่ละสินค้า
        def bind_product_click(product_data, image):
            def on_image_click(event):
                show_product_menu(product_data["name"], product_data["price"], image, product_data)
            return on_image_click

        product_image_label.bind("<Button-1>", bind_product_click(product, product_image))

        # ชื่อสินค้า
        product_label = ctk.CTkLabel(product_frame, text=product["name"], text_color="Black", font=ctk.CTkFont(size=19))
        product_label.place(relx=0.5, rely=0.78, anchor="center")

        # ราคาสินค้า
        price_label = ctk.CTkLabel(product_frame, text=product["price"], font=ctk.CTkFont(size=16), text_color="#ff6347")
        price_label.place(relx=0.5, rely=0.9, anchor="center")
        
        # คงเหลือ
        stock_label = ctk.CTkLabel(product_frame, text=product["stock"], font=ctk.CTkFont(size=16), text_color="Gray")
        stock_label.place(relx=0.85, rely=0.05, anchor="ne")  # ปรับ relx และ rely เพื่อให้ตำแหน่งอยู่บนขวา


def show_product_menu(product_name, product_price, product_image,product):
    # สร้างหน้าต่างใหม่ (popup) สำหรับเมนูสินค้า
    product_menu = ctk.CTkToplevel(Home_page_update)
    product_menu.title(f"เพิ่ม {product_name} ลงในตะกร้า")

    # กำหนดขนาดและตำแหน่งหน้าต่าง
    width = 400
    height = 625
    x = 50  # อยู่ทางซ้าย
    y = (screen_height - height) // 3 #ตั้งค่าตำแหน่ง y ของหน้าต่างให้ตรงกลางในแนวตั้ง โดยการหาค่าตำแหน่ง y ที่จะทำให้หน้าต่างอยู่ในตำแหน่งที่ห่างจากด้านบนประมาณ 1/3 ของความสูงของหน้าจอ
    product_menu.geometry(f"{width}x{height}+{x}+{y}") #กำหนดขนาดและตำแหน่งของหน้าต่าง product_menu โดยใช้ค่าที่กำหนดใน width, height, x, และ y
    product_menu.configure(fg_color="#543844")
    
    # ทำให้หน้าต่าง popup อยู่ข้างหน้าสุด
    product_menu.lift()  # นำ popup ไปอยู่ด้านบน
    product_menu.focus_force()  # บังคับโฟกัสไปที่ popup
    product_menu.grab_set() # ทำให้ product_menu จับการโต้ตอบจากผู้ใช้เพียงอย่างเดียว (ไม่สามารถคลิกที่หน้าต่างอื่นๆ จนกว่าจะปิด product_menu)

    # สร้างกรอบสำหรับแสดงภาพสินค้า
    product_image_label_frame = ctk.CTkFrame(
        product_menu, 
        fg_color="#ffebda",  # สีพื้นหลังของกรอบ
        width=200,  # ความกว้าง
        height=250,  # ความสูง
        corner_radius=20  # มุมโค้งมน
    )
    product_image_label_frame.pack(pady=(50, 10))
    product_image_label_frame.pack_propagate(False)  # ปิดการปรับขนาดอัตโนมัติ

    # แสดงภาพสินค้าในกรอบ
    product_image_label = ctk.CTkLabel(product_image_label_frame, image=product_image, text="")
    product_image_label.place(relx=0.5, rely=0.5, anchor="center")  # จัดรูปภาพให้อยู่ตรงกลาง

    # ชื่อสินค้า
    product_name_label = ctk.CTkLabel(product_menu, text=product_name, font=ctk.CTkFont(family='MyFont', size=30,
    weight='bold', slant='roman'), text_color="#ffffff"  # สีข้อความเป็นสีดำ
     )
    product_name_label.pack(pady=(10, 10))

    # ราคาสินค้า
    product_price_label = ctk.CTkLabel(product_menu, text=f"ราคา {product_price}", font=ctk.CTkFont(family='MyFont',
    size=20, weight="normal", slant='roman'), text_color="#ffffff"  
    )   
    product_price_label.pack(pady=(10,0))
    
    # คงเหลือ
    stock_label = ctk.CTkLabel(product_image_label_frame, text=f"{product["stock"]}", font=ctk.CTkFont(size=16), text_color="Gray")
    stock_label.place(relx=0.85, rely=0.1, anchor="ne")  # ตำแหน่งมุมขวาบน
    # เลือกจำนวนสินค้า
    quantity_label = ctk.CTkLabel(
        product_menu, 
        text="จำนวน", 
        font=ctk.CTkFont(family='MyFont', size=20, weight="bold", slant='roman'), 
        text_color="#ffffff"  # สีข้อความ
    )
    quantity_label.pack(pady=(0,10))

    # ใช้ CTkEntry เพื่อให้ผู้ใช้กรอกจำนวน พร้อมตกแต่ง
    quantity_entry = ctk.CTkEntry(product_menu,
    width=160,  # ความกว้างของกล่องข้อความ
    height=35,  # ความสูงของกล่องข้อความ
    justify="center",  # จัดข้อความให้อยู่กลาง
    fg_color="#f5ebe0",  # สีพื้นหลังของกล่องข้อความ
    text_color="#000000",  # สีของข้อความ
    border_color="#f5ebe0",  # สีของขอบ
    border_width=2,  # ความหนาของขอบ
    corner_radius=15,  # ความโค้งของมุมกล่องข้อความ
    font=ctk.CTkFont(family='MyFont', size=18, weight="normal")  # ฟอนต์และขนาดตัวอักษร
)
    quantity_entry.insert(0, "0")  # ตั้งค่าเริ่มต้นเป็น 0
    quantity_entry.pack(pady=(0, 10))

# ฟังก์ชันลบ placeholder เมื่อคลิกหรือโฟกัส
    def on_focus_in(event):
        if quantity_entry.get() == "0":
            quantity_entry.delete(0, ctk.END)  # ลบข้อความ placeholder

# ฟังก์ชันใส่ placeholder กลับเมื่อออกจากช่องและไม่มีข้อมูล
    def on_focus_out(event):
        if quantity_entry.get() == "":
            quantity_entry.insert(0, "0")  # ใส่ placeholder กลับ

# เพิ่ม event bindings
    quantity_entry.bind("<FocusIn>", on_focus_in)  # ลบ placeholder เมื่อโฟกัส
    quantity_entry.bind("<FocusOut>", on_focus_out)  # ใส่ placeholder เมื่อออกจากช่อง

# สร้างปุ่ม "เพิ่มลงตะกร้า" พร้อมกำหนดขนาดและตกแต่ง
    def add_to_cart_action():
        add_to_cart(product_name, product_price, quantity_entry.get(), product_menu)

    add_to_cart_button = ctk.CTkButton(
        product_menu,
    text="เพิ่มลงตะกร้า",  # ข้อความบนปุ่ม
    font=ctk.CTkFont(family='MyFont', size=18, weight='normal', slant='roman'),  # ฟอนต์และน้ำหนักตัวอักษร
    fg_color="#ffebda",  # สีพื้นหลังของปุ่ม
    text_color="Black",  # สีของข้อความในปุ่ม
    hover_color="#ef9693",  # สีเมื่อเมาส์ชี้ไปที่ปุ่ม
    corner_radius=20,  # ความโค้งของมุมปุ่ม
    width=100,  # กำหนดความกว้างของปุ่ม
    height=40,  # กำหนดความสูงของปุ่ม
    command=add_to_cart_action  # คำสั่งเมื่อคลิกปุ่ม
)
    add_to_cart_button.pack(pady=(20, 0))

# เพิ่มการรองรับปุ่ม Enter
    product_menu.bind("<Return>", lambda event: add_to_cart_action())
    
"""__________________ แสดงภาพแบนเนอร์และระบบเลื่อนภาพ ___________________"""
    
def auto_change_image():#ฟังชันก์เปลี่ยนภาพ
    next_index = (current_image_index + 1) % len(image_tk_list)
    move_image(next_index)
    Home_page_update.after(2500, auto_change_image)  # เรียกฟังก์ชันนี้ซ้ำทุก 2.5 วินาที

def move_image(new_index):# ฟังก์ชันเลื่อนภาพ
    global current_image_index
    target_image = image_tk_list[new_index]
    large_image_label.config(image=target_image)
    large_image_label.image = target_image  # เก็บอ้างอิงเพื่อป้องกัน garbage collection
    current_image_index = new_index
    update_dots()

dots = []

def create_dots():
    for i in range(len(image_tk_list)):
        dot = tk.Label(dot_frame, text="●", font=("Arial", 16), fg="gray", bg="#ffffff")  # Set background color to white
        dot.bind("<Button-1>", lambda e, i=i: move_image(i))
        dot.pack(side="left", padx=10)
        dots.append(dot)

def update_dots():
    for i, dot in enumerate(dots):
        dot.config(fg="black" if i == current_image_index else "gray")

        
#____________________________ ส่วนโปรแกรมหลัก _____________________________


"""__________________________ UI หลัก _________________________________"""



def create_logout_form(Home_page_update):  
    signup_frame = ctk.CTkFrame(Home_page_update, width=1980, height=130, fg_color="#543844", corner_radius=0)
    signup_frame.pack(side="top", padx=0, pady=0)

    # สร้างและตั้งภาพพื้นหลัง
    bg_image = create_ctk_image(r"C:\Project_Python\photo\Musik_Story.png", (150, 80))
    background_label = ctk.CTkLabel(signup_frame, image=bg_image, text="")
    background_label.place(relx=0.083, rely=0.5, anchor="center")
   
    # สร้างปุ่ม Log out
    logout_button = ctk.CTkButton(signup_frame, text="Log out", width=120, height=50,
                                  fg_color="#e09f3e", text_color="white", corner_radius=5, hover_color="#ffb343",
                                  font=ctk.CTkFont(family='Anuphan', size=21))
    logout_button.place(relx=0.92, rely=0.5, anchor="center")
    logout_button.bind("<Button-1>", lambda event: logout())

    # โหลดและตั้งภาพสำหรับปุ่มตะกร้าสินค้า
    cart_icon = create_ctk_image(r"C:\Project_Python\photo\cart.png", (45, 45))

    # สร้างปุ่มตะกร้าสินค้า
    view_cart_button = ctk.CTkButton(
        signup_frame, image=cart_icon, text="", width=40, height=40, fg_color="#543844",hover_color="#674553", 
        command=view_cart  # เชื่อมโยงกับฟังก์ชัน view_cart
        )    
    view_cart_button.place(relx=0.855, rely=0.5, anchor="center")  # ใช้ place() แทน pack()

    # โหลดและตั้งภาพสำหรับปุ่ม Admin
    admin_icon = create_ctk_image(r"C:\Project_Python\photo\admin.png", (45, 45))

    # สร้างปุ่ม Admin
    admin_button = ctk.CTkButton(
    signup_frame, image=admin_icon, text="", width=40, height=40, fg_color="#543844", hover_color="#674553",
    command=show_admin_image  # เชื่อมโยงกับฟังก์ชัน show_admin_image
    )
    admin_button.place(relx=0.81, rely=0.5, anchor="center")

# ฟังก์ชันสำหรับเปิดหน้ารูปภาพ admin
def show_admin_image():
    import customtkinter as ctk
    from PIL import Image

    # สร้างหน้าต่างใหม่
    admin_window = ctk.CTkToplevel()
    admin_window.title("Admin View")
    width = 1525
    height = 780    
    screen_width = admin_window.winfo_screenwidth() #ดึงความกว้างของหน้าจอที่แสดงผล
    screen_height = admin_window.winfo_screenheight() # ดึงความสูงของหน้าจอที่แสดงผล
    x = (screen_width - width) // 2 # คำนวณตำแหน่ง x เพื่อให้หน้าต่างอยู่กลางแนวนอน โดยการหาค่าตำแหน่ง x ที่จะทำให้หน้าต่างไม่ชิดขอบ
    y = (screen_height - height) // 4 # คำนวณตำแหน่ง y โดยการตั้งค่าให้หน้าต่างอยู่ห่างจากขอบบนของหน้าจอ 1/4 ของความสูงหน้าจอ
    admin_window.geometry(f"{width}x{height}+{x}+{y}") #กำหนดขนาดและตำแหน่งของหน้าต่าง admin_window ตามค่าที่คำนวณ
    admin_window.configure(fg_color="#fdf0d5")  # กำหนดสีพื้นหลัง

    # ตั้งหน้าต่างให้อยู่หน้าสุด
    admin_window.attributes("-topmost", True) #ตั้งค่าหน้าต่าง admin_window ให้อยู่ด้านหน้าสุดเสมอ (ไม่ว่าจะมีหน้าต่างอื่นๆ เปิดอยู่บนโปรแกรมนี้หรือไม่)

# โหลดภาพพื้นหลังและสร้าง CTkImage โดยกำหนดขนาดให้ตรงกับหน้าจอ
    image_path = r"C:\Project_Python\photo\administer.png"
    bg_image = Image.open(image_path)
    bg_photo = ctk.CTkImage(light_image=bg_image, dark_image=bg_image, size=(screen_width, screen_height))
# สร้าง Label สำหรับแสดงภาพพื้นหลัง
    background_label = ctk.CTkLabel(admin_window, image=bg_photo, text="")
    background_label.place(relx=0.5, rely=0.5, anchor="center")  # ตั้งค่าให้ครอบคลุมทั้งหน้าต่าง


"""__________________________เริ่มต้น UI หลัก _________________________________"""

# สร้างหน้าต่างหลัก
Home_page_update = ctk.CTk()
Home_page_update.title("Musik Story")  # ตั้งชื่อหน้าต่าง
width = 1525
height = 780
screen_width = Home_page_update.winfo_screenwidth() # ดึงความกว้างของหน้าจอที่แสดงผล
screen_height = Home_page_update.winfo_screenheight() #ดึงความสูงของหน้าจอที่แสดงผล
x = (screen_width - width) // 10 #คำนวณตำแหน่ง x ของหน้าต่างให้ห่างจากขอบซ้ายประมาณ 1/10 ของความกว้างหน้าจอ
y = (screen_height - height) // 30 #คำนวณตำแหน่ง y ของหน้าต่างให้ห่างจากขอบบนประมาณ 1/30 ของความสูงหน้าจอ
Home_page_update.geometry(f"{width}x{height}+{x}+{y}")
Home_page_update.configure(fg_color="#fdf0d5")  # กำหนดสีพื้นหลัง

# เรียกใช้ฟังก์ชัน
create_logout_form(Home_page_update)

#สร้าง Scrollable Frame
scroll_frame = ctk.CTkScrollableFrame(
    Home_page_update,  # กำหนดว่า Scrollable Frame จะอยู่ในเฟรมหลักชื่อ Home_page_update
    width=1980,        
    height=110,        
    orientation="vertical",  # ระบุให้ Scrollbar เลื่อนในแนวตั้ง
    scrollbar_button_color="#FFCC70",  # สีของปุ่มเลื่อน Scrollbar
    scrollbar_button_hover_color="#FF8800",  # สีเมื่อชี้เมาส์เหนือปุ่ม Scrollbar
    fg_color="#FFFFFF"  
)
scroll_frame.pack(
    pady=(0,0),  # กำหนดระยะห่างด้านบนและล่างของ Scrollable Frame
    padx=0,      
    fill="both", # กำหนดให้ ขยายเต็มพื้นที่ทั้งแนวนอนและแนวตั้งของพื้นที่ที่จัดวาง
    expand=True  # อนุญาตให้ Scrollable Frame ขยายขนาดอัตโนมัติตามพื้นที่ของหน้าจอ
)
# กำหนดรูปภาพหลายรูป ที่เปลี่ยนทุกๆ2.5วิ
image_paths = [r"C:\Project_Python\photo\Home_page\Keyboard_Instruments.png",
               r"C:\Project_Python\photo\Home_page\Guitar.png",
               r"C:\Project_Python\photo\Home_page\Brass.png",
               r"C:\Project_Python\photo\Home_page\woodwind.png" ]
images = [Image.open(img_path).resize((1550, 500)) for img_path in image_paths]
image_tk_list = [ImageTk.PhotoImage(img) for img in images] # การแปลงรูปภาพเป็นรูปแบบที่ Tkinter เข้าใจ
current_image_index = 0 #กำหนดตัวแปรสำหรับติดตาม ดัชนีของรูปภาพปัจจุบัน ที่จะแสดงในแบนเนอร์

banner_frame = tk.Frame(scroll_frame, bg="white")
banner_frame.pack(fill="x", pady=(50, 20)) #ขยายเฟรมแบนเนอร์ในแนวนอนให้เต็มพื้นที่หน้าจอ,กำหนดระยะห่างด้านบนและล่างของแบนเนอร์

# ตรวจสอบการสร้าง large_image_label สร้าง large_image_label เพื่อแสดงรูปภาพ
large_image_label = tk.Label(banner_frame, image=image_tk_list[current_image_index], bg="white") #แสดงรูปภาพที่อยู่ในรายการ image_tk_list โดยใช้ดัชนี current_image_index เพื่อกำหนดว่าจะแสดงรูปภาพใด
large_image_label.pack(fill="x")

# สร้างจุดด้านล่างเพื่อเลือกภาพ
dot_frame = tk.Frame(scroll_frame, bg="white")
dot_frame.pack(pady=1)

# เรียกฟังก์ชันสร้างจุด
create_dots()
update_dots()

# เริ่มการเปลี่ยนภาพอัตโนมัติ
auto_change_image()

# เพิ่มข้อความ "WHAT'S HOT" ที่มีสไตล์
hot_label = ctk.CTkLabel(scroll_frame, text="WHAT'S\nHOT ", font=ctk.CTkFont(family='MyFont', size=100, weight='bold', slant='italic'),
                         text_color="Black")
hot_label.pack(pady=(50, 50), anchor="center")

# สร้างกรอบสำหรับรูปภาพ 4 รูป
image_frame = ctk.CTkFrame(scroll_frame, fg_color="#FFFFFF")
image_frame.pack(pady=(0, 50))

# กำหนดรูปภาพที่จะใช้
image_what_is_hot  = [r"C:\Project_Python\photo\product\String\acoustic_guitar.png",
                      r"C:\Project_Python\photo\product\Keyboard_Instruments\Piano.png",
                      r"C:\Project_Python\photo\product\percussion\drum_set.png",
                      r"C:\Project_Python\photo\product\String\violin.png" ]

product_images = [create_ctk_image(img_path, (250, 250)) for img_path in image_what_is_hot]
product_image_tk_list = product_images

# วางรูปภาพในกรอบ
for i in range(4):
    original_image = product_image_tk_list[i]

    # สร้าง label สำหรับรูปภาพแต่ละภาพ
    image_label = ctk.CTkLabel(image_frame, image=original_image, text="")
    image_label.grid(row=0, column=i, padx=30, pady=10)  # ระยะห่างเริ่มต้น
    
# เรียกใช้งานฟังก์ชันสำหรับแต่ละหมวดหมู่
display_products_by_category("String", scroll_frame)
display_products_by_category("Woodwind", scroll_frame)
display_products_by_category("Brass", scroll_frame)
display_products_by_category("Percussion", scroll_frame)
display_products_by_category("Keyboard Instruments", scroll_frame)

# ฟังก์ชันออกจากระบบ
def logout():
    try:
        # แสดงข้อความถามผู้ใช้ว่าต้องการล็อกเอาท์หรือไม่
        confirm_logout = messagebox.askyesno("Logout Confirmation", "Do you want to log out?")
        if confirm_logout:  # ถ้าเลือก Yes
            # แสดงข้อความยืนยันการออกจากระบบ
            messagebox.showinfo("Log Out Successful", "You have logged out successfully.")

            # ตรวจสอบว่าหน้าต่าง Home_page_update เปิดอยู่หรือไม่
            if 'Home_page_update' in globals() and Home_page_update:
                Home_page_update.destroy()  # ปิดหน้าต่าง Home_page_update

            # เปิดไฟล์ Home_page.py
            subprocess.Popen(['python', r"C:\Project_Python\Project\Home_page.py"])
    except Exception as e:
        # แสดงข้อความแจ้งข้อผิดพลาด
        messagebox.showerror("Error", f"An error occurred while logging out: {str(e)}")
        
"""__________________________ ใบเสร็จ _________________________________"""



# ระบุเส้นทางฟอนต์ Sarabun
font_path = r"C:\Project_Python\fonts\Sarabun-Regular.ttf"

# ลงทะเบียนฟอนต์
pdfmetrics.registerFont(TTFont('Sarabun', font_path))

def fetch_order_data(order_id, username):
    
    conn, c = connect_db()
    
    try:
        c.execute("""
            SELECT 
                sales.product_name, 
                sales.quantity_sold, 
                products.price, 
                sales.total_price, 
                sales.username
            FROM 
                sales
            JOIN 
                products 
                ON sales.product_name = products.name
            WHERE 
                sales.order_id = ? AND sales.username = ?
        """, (order_id, username))
        rows = c.fetchall()

        if not rows:
            raise ValueError(f"No order found for Order ID: {order_id} and User ID: {username}")

        # จัดการผลลัพธ์
        items = [
            {
                "name": row[0],
                "quantity": row[1],
                "unit_price": float(row[2]),
                "total_price": float(row[3])
            }
            for row in rows
        ]
        customer_name = rows[0][4]
        total_price = sum(item["total_price"] for item in items)

        return {
            "customer_name": customer_name,
            "items": items,
            "total_price": total_price
        }

    except sqlite3.Error as e:
        raise ValueError(f"Database Error: {e}")
    finally:
        disconnect_db(conn, c)

def create_receipt_pdf(order_id, customer_name, items, total_price, file_path):
    """สร้างใบเสร็จในรูปแบบ PDF"""
    c = canvas.Canvas(file_path, pagesize=A4)
    c.setFont('Sarabun', 14)
    width, height = A4

    # หัวข้อใบเสร็จ
    c.setFont('Sarabun', 18)
    c.drawCentredString(width / 2, height - 50, "ใบเสร็จรับเงิน (Receipt)")

    # รายละเอียด Order ID
    c.setFont('Sarabun', 14)
    c.drawCentredString(width / 2, height - 80, f"Order ID: {order_id}")

    # ข้อมูลลูกค้า
    c.drawString(50, height - 110, f"ชื่อลูกค้า {customer_name}")
    c.drawString(50, height - 130, f"วันที่ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # ส่วนตารางรายการสินค้า
    c.drawString(60, height - 180, "สินค้า")
    c.drawString(200, height - 180, "จำนวน")
    c.drawString(300, height - 180, "ราคาต่อหน่วย")
    c.drawString(450, height - 180, "ราคารวม")

    # แสดงรายการสินค้าในตาราง
    y_position = height - 220
    for item in items:
        c.drawString(60, y_position, item["name"])
        c.drawString(200, y_position, str(item["quantity"]))
        c.drawString(300, y_position, f"{item['unit_price']:,.2f}")  # แสดงราคาต่อหน่วย
        c.drawString(450, y_position, f"{item['total_price']:,.2f}")  # แสดงราคารวม
        y_position -= 20
    if y_position < 50:  # หากตำแหน่ง y ต่ำกว่า 50
        c.showPage()  # สร้างหน้าถัดไป
        y_position = height - 50  # เริ่มตำแหน่งใหม่ในหน้าถัดไป

    # แสดงราคารวมทั้งหมด
    c.drawString(50, y_position - 20, f"รวมทั้งหมด ฿{total_price:,.2f}")
    
    # เพิ่มข้อความหมายเหตุ
    c.drawString(50, y_position - 50, "หมายเหตุ: กรุณาเก็บใบเสร็จนี้ไว้เพื่อการคืนสินค้า")

    try:
        c.save()
    except Exception as e:
        raise ValueError(f"Failed to save PDF: {e}")

def generate_receipt(order_id, userid):
    """สร้างใบเสร็จตาม Order ID และ User ID"""
    try:
        # ดึงข้อมูลจากฐานข้อมูล
        order_data = fetch_order_data(order_id, userid)
        
        # ระบุเส้นทางการบันทึกไฟล์ PDF
        output_dir = r"C:\Project_Python\pdf"
        os.makedirs(output_dir, exist_ok=True)  # สร้างโฟลเดอร์หากยังไม่มีอยู่

        file_path = os.path.join(output_dir, f"ใบเสร็จ_{order_id}.pdf")
        
        # สร้างใบเสร็จ
        create_receipt_pdf(
            order_id=order_id,
            customer_name=order_data["customer_name"],
            items=order_data["items"],
            total_price=order_data["total_price"],
            file_path=file_path
        )
        print(f"ใบเสร็จถูกบันทึกไว้ที่: {file_path}")
    except Exception as e:
        print(f"เกิดข้อผิดพลาดในการสร้างใบเสร็จ: {e}")

Home_page_update.mainloop()