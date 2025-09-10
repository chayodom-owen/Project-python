import customtkinter as ctk
import sqlite3
import subprocess
import tkinter.messagebox as messagebox

from tkinter import ttk, filedialog, messagebox
from datetime import datetime
from PIL import Image, ImageTk

"---------------📊 Store Summary-------------------------"

database_path = r"C:\Project_Python\database.db"

def show_dashboard():
    # ลบเนื้อหาที่มีอยู่ใน Content Area
    for widget in content_area.winfo_children():
        widget.destroy()

    # โหลดภาพพื้นหลัง
    bg_image = ctk.CTkImage(
        light_image=Image.open("C:/Project_Python/photo/admin/Store_Summary.png"), 
        size=(1400, 800)  # ปรับขนาดให้พอดีกับ content_area
    )

    # แสดงภาพพื้นหลัง
    bg_label = ctk.CTkLabel(content_area, image=bg_image, text="")
    bg_label.place(relwidth=1, relheight=1)  # ขยายเต็ม content_area

    # ดึงข้อมูลสรุปจากฐานข้อมูล
    total_products = len(fetch_data())
    out_of_stock = sum(1 for product in fetch_data() if product[3] == 0)
    low_stock = sum(1 for product in fetch_data() if product[3] <= 5)

    # แสดงข้อมูลโดยซ้อนบนพื้นหลัง
    #Total Products
    ctk.CTkLabel(
        content_area, text=f"{total_products}",
        font=ctk.CTkFont(size=35, weight="bold"), text_color="white", bg_color="#deac99"
    ).place(relx=0.205, rely=0.47, anchor="center")
    #Out of Stock
    ctk.CTkLabel(
        content_area, text=f"{out_of_stock}",
        font=ctk.CTkFont(size=35, weight="bold"), text_color="white", bg_color="#deac99"
    ).place(relx=0.48, rely=0.47, anchor="center")
    #Low Stock<5จะทำการแจ้งเตือน
    ctk.CTkLabel(
        content_area, text=f"{low_stock}",
        font=ctk.CTkFont(size=35, weight="bold"), text_color="white", bg_color="#deac99"
    ).place(relx=0.77, rely=0.47, anchor="center")
    
def fetch_data():
    try:
        # เชื่อมต่อฐานข้อมูล
        conn = sqlite3.connect(database_path)
        cursor = conn.cursor()

        # ดึงข้อมูลจากตาราง products
        cursor.execute("SELECT id, name, price, stock, image_path, category FROM products")
        rows = cursor.fetchall()  # ดึงข้อมูลทั้งหมดในรูปแบบ List of tuples
        return rows
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"An error occurred: {e}")
        return []  # คืนค่า List ว่างในกรณีที่เกิดข้อผิดพลาด
    finally:
        conn.close()  # ปิดการเชื่อมต่อฐานข้อมูล

        
"---------------🎸 Manage Products ------------------------"

def show_table():
    # ลบเนื้อหาที่มีอยู่เดิม
    for widget in content_area.winfo_children():
        widget.destroy()
        
    # โหลดภาพพื้นหลัง
    Manage_Products_image = ctk.CTkImage(
        light_image=Image.open("C:/Project_Python/photo/admin/Content_Area.png"), 
        size=(1400, 800)  # ปรับขนาดให้พอดีกับ content_area
    )
    # แสดงภาพพื้นหลัง
    Manage_Products_image_label = ctk.CTkLabel(content_area, image=Manage_Products_image, text="")
    Manage_Products_image_label.place(relwidth=1, relheight=1)  # ขยายเต็ม content_area

   # 🔍 สร้างกรอบค้นหา
    search_frame = ctk.CTkFrame(
    content_area, 
    fg_color="#4f4138",  # ✅ สีพื้นหลัง
    corner_radius=0,     # ✅ กำหนดให้ขอบไม่โค้ง
    height=40            # ✅ กำหนดความสูงเป็น 50 px
    )
    search_frame.pack(fill="x", pady=(20, 0), padx=30)
    #บังคับให้ `height` ทำงาน
    search_frame.pack_propagate(False)  
    # ตัว 🔍 Search
    search_label = ctk.CTkLabel(search_frame,text="🔍 Search",font=ctk.CTkFont(size=20),fg_color="transparent", 
    text_color="white")
    search_label.pack(side="left", padx=10)
    # ช่องค้นหา
    search_entry = ctk.CTkEntry(search_frame, fg_color="white", text_color="black", corner_radius=100)
    search_entry.pack(side="left", fill="x", expand=True, padx=(0,10), pady=5)

    # สร้างกรอบสำหรับตารางสินค้า
    Manage_Products_table_frame = ctk.CTkFrame(content_area, fg_color="white", border_color="#6f5d4f", border_width=5, corner_radius=10)
    Manage_Products_table_frame.pack(fill="both", expand=True, padx=30, pady=10)

    # สร้าง style สำหรับ Treeview กำหนดตัวหนังสือ
    style = ttk.Style()
    style.configure("Treeview.Heading", font=("Helvetica", 16, "bold"), foreground="black", background="#CCC")
    style.configure("Treeview", font=("Helvetica", 13), rowheight=35)
    # ข้อมูลในตารางสินค้า
    table = ttk.Treeview(Manage_Products_table_frame, columns=("ID", "Name", "Price", "Stock", "Image Path", "Category"), show="headings")
    table.heading("ID", text="ID")
    table.heading("Name", text="Name")
    table.heading("Price", text="Price")
    table.heading("Stock", text="Stock")
    table.heading("Image Path", text="Image Path")
    table.heading("Category", text="Category")
    # แสดงตารางและ Scrollbar
    table.pack(side="left", fill="both", expand=True, padx=10, pady=10)
    
    """จบ ตกแต่ง Manage Products """
    

    def load_data(query=""):
        # ล้างข้อมูลเก่า
        for row in table.get_children():
            table.delete(row)

        # โหลดข้อมูลใหม่
        for product in fetch_data():
            product_id = product[0].lower()  # product[1] เป็น id สินค้า
            product_name = product[1].lower()  # product[1] เป็นชื่อสินค้า
            product_stock = str(product[3]).lower()  #product[3] เป็นตัวเลข.stock
            product_category = product[5].lower()  # product[5] เป็นหมวดหมู่สินค้า

            # ถ้าค้นหา "0" ต้องตรงกับ "0" เท่านั้น
            if query == "0":
                if product_stock == "0":
                    table.insert("", "end", values=product)
            else:
                if (query.lower() in product_id or
                    query.lower() in product_name or
                    query.lower() in product_stock or
                    query.lower() in product_category):
                    table.insert("", "end", values=product)


    def on_search(event):
        # กรองข้อมูลตามคำค้นหา
        load_data(search_entry.get())

    search_entry.bind("<KeyRelease>", on_search)
    load_data()
    table.pack(fill="both", expand=True)

    def add_product():
        def browse_image():
            # เปิดหน้าต่างให้เลือกไฟล์รูปภาพ
            file_path = filedialog.askopenfilename(
                title="Select an Image",
                filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.gif;*.bmp")]
            )
            image_entry.delete(0, ctk.END)  # ล้างข้อมูลเก่าก่อน
            image_entry.insert(0, file_path)

        def submit():
            id = id_entry.get()
            name = name_entry.get()
            price = price_entry.get()
            stock = stock_entry.get()
            image = image_entry.get()
            category = category_entry.get()  # ดึงข้อมูลหมวดหมู่

            if name and is_float(price) and stock.isdigit():
                add_product_to_db(id, name, float(price), int(stock), image, category)
                messagebox.showinfo("Success", "Product added successfully!")
                load_data()
                add_window.destroy()
            else:
                messagebox.showwarning("Warning", "Please fill all fields correctly!")

        # สร้างหน้าต่าง Add Product
        add_window = ctk.CTkToplevel()
        add_window.title("Add Product")
        
        # ตั้งค่าให้ popup อยู่ด้านบนสุดและโฟกัส
        add_window.lift()  # นำ popup ไปอยู่ด้านบน
        add_window.focus_force()  # บังคับโฟกัสไปที่ popup
        add_window.grab_set()

        # กำหนดขนาดหน้าต่าง
        width = 400
        height = 650
        # กำหนดตำแหน่งให้อยู่ตรงกลางหน้าจอ
        screen_width = add_window.winfo_screenwidth() #ใช้เพื่อดึงความกว้างของหน้าจอที่แสดงผล (ความกว้างของพื้นที่ทั้งหมดที่สามารถแสดงได้บนจอ)
        screen_height = add_window.winfo_screenheight() #ดึงความสูงของหน้าจอ
        x = screen_width - width  # คำนวณตำแหน่ง x ให้หน้าต่างอยู่ติดขอบขวาของหน้าจอ (โดยการตั้งค่า x ให้เท่ากับความกว้างของหน้าจอลบด้วยความกว้างของหน้าต่าง)
        y = (screen_height - height) // 2 #คำนวณตำแหน่ง y ให้หน้าต่างอยู่ตรงกลางแนวตั้ง โดยการลบความสูงของหน้าต่างออกจากความสูงของหน้าจอ แล้วหาร 2
        # กำหนดสีพื้นหลัง
        add_window.configure(fg_color="#412d35")  # ใช้โค้ดสี HEX สำหรับสีพื้นหลัง
        # ตั้งค่าขนาดและตำแหน่งของหน้าต่าง
        add_window.geometry(f"{width}x{height}+{x}+{y}")

        ctk.CTkLabel(add_window, text="ID", font=("Helvetica", 16)).pack(pady=(30, 0))
        id_entry = ctk.CTkEntry(add_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
        id_entry.pack(pady=(0, 10))

        ctk.CTkLabel(add_window, text="Name", font=("Helvetica", 16)).pack(pady=0)
        name_entry = ctk.CTkEntry(add_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
        name_entry.pack(pady=(0, 10))

        ctk.CTkLabel(add_window, text="Price", font=("Helvetica", 16)).pack(pady=0)
        price_entry = ctk.CTkEntry(add_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
        price_entry.pack(pady=(0, 10))

        ctk.CTkLabel(add_window, text="Stock", font=("Helvetica", 16)).pack(pady=0)
        stock_entry = ctk.CTkEntry(add_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
        stock_entry.pack(pady=(0, 10))

        ctk.CTkLabel(add_window, text="Category", font=("Helvetica", 16)).pack(pady=0)
        category_entry = ctk.CTkEntry(add_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
        category_entry.pack(pady=(0, 10))

        ctk.CTkLabel(add_window, text="Image Path", font=("Helvetica", 16)).pack(pady=0)
        image_entry = ctk.CTkEntry(add_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
        image_entry.pack(pady=(0, 10))

        # ปุ่ม Browse สำหรับเลือกไฟล์รูปภาพ
        ctk.CTkButton(add_window, text="Browse Image", command=browse_image, font=("Helvetica", 16), text_color="#472729", fg_color="#b18598",
                      hover_color="#785d68", corner_radius=50, width=125, height=37).pack(pady=(10,10 ))

        # ปุ่ม Submit สำหรับบันทึกข้อมูล
        ctk.CTkButton(add_window, text="Submit", font=("Helvetica", 20),command=submit, text_color="#472729", fg_color="#deac99", hover_color="#e07373", 
                    corner_radius=50,width=150,height=37).pack(pady=(15, 20))

    def edit_product():
        selected_item = table.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a product to edit!")
            return

        product = table.item(selected_item, "values")
        id, name, price, stock, image, category = product

        def submit_update():
            updated_id = id_entry.get()
            updated_name = name_entry.get()
            updated_price = price_entry.get()
            updated_stock = stock_entry.get()
            updated_image = image_entry.get()
            updated_category = category_entry.get()

            # ตรวจสอบว่า price เป็นตัวเลขที่ถูกต้อง
            if not is_float(updated_price) or float(updated_price) < 0:
                messagebox.showerror("ข้อผิดพลาด", "กรุณากรอกราคาเป็นตัวเลขที่มากกว่าหรือเท่ากับ 0!")
                return

            # ตรวจสอบว่า stock เป็นตัวเลขที่เหมาะสม
            if not updated_stock.isdigit() or int(updated_stock) < 0:
                messagebox.showerror("ข้อผิดพลาด", "กรุณากรอกจำนวนสต็อกเป็นตัวเลขที่มากกว่าหรือเท่ากับ 0!")
                return

            # ตรวจสอบว่า ID และ Name ถูกกรอกหรือไม่
            if not updated_id.strip() or not updated_name.strip():
                messagebox.showerror("ข้อผิดพลาด", "กรุณากรอกข้อมูลให้ครบทุกช่อง!")
                return
            
            if not is_float(updated_price) or not updated_stock.isdigit():
                messagebox.showwarning("Warning", "Please fill all fields correctly!")
                return

            # เรียกฟังก์ชันอัปเดตสินค้าในฐานข้อมูล
            try:
                update_product_in_db(updated_id, updated_name, float(updated_price), int(updated_stock), updated_image, updated_category)
                messagebox.showinfo("Success", "Product updated successfully!")
                load_data()
                edit_window.destroy()
            except Exception as e:
                messagebox.showerror("ข้อผิดพลาด", f"เกิดข้อผิดพลาด: {str(e)}")

        edit_window = ctk.CTkToplevel()
        edit_window.title("Edit Product")
        # กำหนดขนาดหน้าต่าง
        width = 400
        height = 650
        # คำนวณตำแหน่งให้อยู่ตรงกลางหน้าจอ
        screen_width = edit_window.winfo_screenwidth()
        screen_height = edit_window.winfo_screenheight()
        x = screen_width - width  # ตำแหน่ง x ติดขอบขวา
        y = (screen_height - height) // 2
        # ตั้งค่าขนาดและตำแหน่งของหน้าต่าง
        edit_window.geometry(f"{width}x{height}+{x}+{y}")
        # กำหนดสีพื้นหลัง
        edit_window.configure(fg_color="#412d35")  # ใช้โค้ดสี HEX สำหรับสีพื้นหลัง
        
        edit_window.lift()  # นำ popup ไปอยู่ด้านบน
        edit_window.focus_force()  # บังคับโฟกัสไปที่ popup
        edit_window.grab_set()  
        
        

        ctk.CTkLabel(edit_window, text="id", font=("Helvetica", 16)).pack(pady=(30,0))
        id_entry = ctk.CTkEntry(edit_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
        id_entry.insert(0, id)
        id_entry.pack(pady=(0, 20))

        ctk.CTkLabel(edit_window, text="Name", font=("Helvetica", 16)).pack(pady=0)
        name_entry = ctk.CTkEntry(edit_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
        name_entry.insert(0, name)
        name_entry.pack(pady=(0, 20))

        ctk.CTkLabel(edit_window, text="Price", font=("Helvetica", 16)).pack(pady=0)
        price_entry = ctk.CTkEntry(edit_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
        price_entry.insert(0, price)
        price_entry.pack(pady=(0, 20))

        ctk.CTkLabel(edit_window, text="Stock", font=("Helvetica", 16)).pack(pady=0)
        stock_entry = ctk.CTkEntry(edit_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
        stock_entry.insert(0, stock)
        stock_entry.pack(pady=(0, 20))

        ctk.CTkLabel(edit_window, text="Category", font=("Helvetica", 16)).pack(pady=0)
        category_entry = ctk.CTkEntry(edit_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
        category_entry.insert(0, category)
        category_entry.pack(pady=(0, 20))

        ctk.CTkLabel(edit_window, text="Image Path", font=("Helvetica", 16)).pack(pady=0)
        image_entry = ctk.CTkEntry(edit_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
        image_entry.insert(0, image)
        image_entry.pack(pady=(0, 20))

        ctk.CTkButton(edit_window, text="Submit", font=("Helvetica", 20), command=submit_update, 
                    text_color="#472729", fg_color="#deac99", hover_color="#ea9a89", 
                    corner_radius=50, width=150, height=37).pack(pady=10)


    def delete_product():
        selected_item = table.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a product to delete!")
            return

        product = table.item(selected_item, "values")
        product_id = product[0]

        confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete product ID {product_id}?")
        if confirm:
            delete_product_from_db(product_id)
            messagebox.showinfo("Success", "Product deleted successfully!")
            load_data()
            
    def low_stock():
            # สร้างหน้าต่างใหม่เพื่อแสดงสินค้าที่มีสต็อกน้อยกว่า 5
            low_stock_window = ctk.CTkToplevel()
            low_stock_window.title("Low Stock Products")
            # กำหนดขนาดหน้าต่าง
            width = 800
            height = 400
            screen_width = low_stock_window.winfo_screenwidth()
            screen_height = low_stock_window.winfo_screenheight()
            x = (screen_width - width) // 2
            y = (screen_height - height) // 2
            low_stock_window.geometry(f"{width}x{height}+{x}+{y}")
            
            low_stock_window.lift()
            low_stock_window.focus_force()
            low_stock_window.grab_set()
            
            # สร้างกรอบสำหรับแสดงตารางสินค้า
            low_stock_table_frame = ctk.CTkFrame(low_stock_window, fg_color="white", border_color="#6f5d4f", border_width=5, corner_radius=10)
            low_stock_table_frame.pack(fill="both", expand=True, padx=30, pady=10)

            # สร้าง style สำหรับ Treeview
            style = ttk.Style()
            style.configure("Treeview.Heading", font=("Helvetica", 16, "bold"), foreground="black", background="#CCC")
            style.configure("Treeview", font=("Helvetica", 13), rowheight=35)

            # ข้อมูลในตารางสินค้า
            low_stock_table = ttk.Treeview(low_stock_table_frame, columns=("ID", "Name", "Price", "Stock"), show="headings")
            low_stock_table.heading("ID", text="ID")
            low_stock_table.heading("Name", text="Name")
            low_stock_table.heading("Price", text="Price")
            low_stock_table.heading("Stock", text="Stock")
            #low_stock_table.heading("Image Path", text="Image Path")
            #low_stock_table.heading("Category", text="Category")
            
            # แสดงตาราง
            low_stock_table.pack(side="left", fill="both", expand=True, padx=10, pady=10)

            # ฟังก์ชันโหลดข้อมูลที่มีสต็อกน้อยกว่า 5
            def load_low_stock_data():
                # ล้างข้อมูลเก่า
                for row in low_stock_table.get_children():
                    low_stock_table.delete(row)

                # โหลดข้อมูลสินค้าที่มีสต็อกน้อยกว่า 5
                for product in fetch_data():
                    product_id = product[0]
                    product_name = product[1]
                    product_stock = product[3]
                    product_category = product[5]
                    
                    # เช็คจำนวนสต็อก
                    if product_stock <= 5:
                        low_stock_table.insert("", "end", values=product)

            load_low_stock_data()  # เรียกใช้ฟังก์ชันเพื่อโหลดข้อมูล

    # ส่วนปุ่มควบคุม
    button_frame = ctk.CTkFrame(
    content_area, 
    fg_color="#4f4138",   # ✅ สีพื้นหลังของเฟรม
    corner_radius=0,     # ✅ ขอบมนของเฟรม
    )
    button_frame.pack(fill="x", pady=(0, 20), padx=(50, 50))
    # 🔥 บังคับให้ `height` ทำงาน
    button_frame.pack_propagate(False)  
    button_frame.configure(height=40)  # ✅ กำหนดความสูงที่ต้องการ

    # 🔘 ปุ่มต่าง ๆ 
    ctk.CTkButton(
    button_frame, text="Add Product",command=add_product,fg_color="#b58668", hover_color="#5a4b3e",corner_radius=20,width=150, height=30  
    ).pack(side="left", padx=10, pady=5)

    ctk.CTkButton(
    button_frame, text="Edit Product",command=edit_product,fg_color="#b58668", hover_color="#5a4b3e", corner_radius=20      
    ).pack(side="left", padx=10, pady=5)

    ctk.CTkButton(
    button_frame, text="Delete Product",command=delete_product,fg_color="#d9534f", hover_color="#c9302c", corner_radius=20,width=150,height=30    
    ).pack(side="left", padx=10, pady=5)

    ctk.CTkButton(
    button_frame, text="Refresh",command=load_data,fg_color="#b58668", hover_color="#5a4b3e", corner_radius=20 ,width=150,height=30     
    ).pack(side="right", padx=10, pady=5)
    
    # ปุ่ม Low Stock
    ctk.CTkButton(
        button_frame, text="Low Stock", command=low_stock, fg_color="#f0ad4e", hover_color="#ec971f", corner_radius=20, width=150, height=30
    ).pack(side="left", padx=10, pady=5)
    

def is_float(value):
    try:
        float(value)
        return True
    except ValueError:
        return False

def add_product_to_db(id, name, price, stock, image, category):
    try:
        conn = sqlite3.connect(database_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO products (id, name, price, stock, image_path, category)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (id, name, price, stock, image, category))

        conn.commit()
        messagebox.showinfo("Database", "Product added successfully!")
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"An error occurred: {e}")
    finally:
        conn.close()

def update_product_in_db(product_id, name, price, stock, image_path, category):
    try:
        # เชื่อมต่อฐานข้อมูล
        conn = sqlite3.connect(database_path)
        cursor = conn.cursor()

        # ตรวจสอบว่า product_id มีอยู่ในฐานข้อมูล
        cursor.execute("SELECT id FROM products WHERE id = ?", (product_id,))
        if not cursor.fetchone():
            raise ValueError(f"Product ID {product_id} does not exist.")

        # อัปเดตข้อมูลสินค้า
        cursor.execute("""
            UPDATE products
            SET name = ?, price = ?, stock = ?, image_path = ?, category = ?
            WHERE id = ?
        """, (name, price, stock, image_path, category, product_id))

        conn.commit()  # บันทึกการเปลี่ยนแปลง
        messagebox.showinfo("Database", f"Product ID {product_id} updated successfully!")
    except ValueError as ve:
        messagebox.showerror("Validation Error", str(ve))
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"An error occurred: {e}")
    finally:
        conn.close()  # ปิดการเชื่อมต่อฐานข้อมูล

def delete_product_from_db(product_id):
    try:
        # เชื่อมต่อฐานข้อมูล
        conn = sqlite3.connect(database_path)
        cursor = conn.cursor()

        # ลบสินค้าตาม ID
        cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))

        conn.commit()  # บันทึกการเปลี่ยนแปลง
        messagebox.showinfo("Database", f"Product ID {product_id} deleted successfully!")
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"An error occurred: {e}")
    finally:
        conn.close()  # ปิดการเชื่อมต่อฐานข้อมูล
        
"-------------📦 Sales Records -------------------------"

# ฟังก์ชันดึงข้อมูลการขายจากฐานข้อมูล
def fetch_sales():
    try:
        conn = sqlite3.connect(database_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, product_name, quantity_sold, total_price, sale_time FROM sales")
        rows = cursor.fetchall()
        conn.close()
        return rows
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"An error occurred while fetching sales data: {e}")
        return []

# ฟังก์ชันแสดงข้อมูลการขาย
# ฟังก์ชันสำหรับแสดงข้อมูลการขาย
def show_sales():
    # ลบเนื้อหาเก่าใน Content Area
    for widget in content_area.winfo_children():
        widget.destroy()

   # 🔍 สร้างกรอบค้นหา
    Sales_Records_search_frame = ctk.CTkFrame(
    content_area, 
    fg_color="#4f4138",  # ✅ สีพื้นหลัง
    corner_radius=0,     # ✅ กำหนดให้ขอบไม่โค้ง
    height=40            # ✅ กำหนดความสูงเป็น 50 px
    )
    Sales_Records_search_frame.pack(fill="x", pady=(20, 10), padx=30)
    
    #บังคับให้ `height` ทำงาน
    Sales_Records_search_frame.pack_propagate(False)  
    #🔍 Search
    Sales_Records_search_label = ctk.CTkLabel(Sales_Records_search_frame,text="🔍 Search",font=ctk.CTkFont(size=20),fg_color="transparent", 
    text_color="white")
    Sales_Records_search_label.pack(side="left", padx=10)
    #ช่องค้นหา
    Sales_Records_search_entry = ctk.CTkEntry(Sales_Records_search_frame, fg_color="white", text_color="black", corner_radius=100)
    Sales_Records_search_entry.pack(side="left", fill="x", expand=True, padx=(0,10), pady=5)

    # สร้างกรอบสำหรับตารางสินค้า
    Sales_Records_table_frame = ctk.CTkFrame(content_area, fg_color="white", border_color="#6f5d4f", border_width=5, corner_radius=10)
    Sales_Records_table_frame.pack(fill="both", expand=True, padx=30, pady=0)
    # สร้าง style สำหรับ Treeview
    style = ttk.Style()
    # กำหนดสไตล์ของหัวตาราง (Column Headings)
    style.configure("Treeview.Heading", font=("Helvetica", 16, "bold"), foreground="black")  # กำหนดขนาดฟอนต์และสีหัวข้อ
    #กำหนดสไตล์ของแถวข้อมูล (Rows)
    style.configure("Treeview", font=("Helvetica", 13), rowheight=35)
    
    # สร้างตาราง
    sales_table = ttk.Treeview(Sales_Records_table_frame,
        columns=("Sale ID", "Product Name", "Quantity Sold", "Total Price", "Sale Time", "User ID", "Username"),show="headings")
    
    sales_table.heading("Sale ID", text="Sale ID")
    sales_table.heading("Product Name", text="Product Name")
    sales_table.heading("Quantity Sold", text="Quantity Sold")
    sales_table.heading("Total Price", text="Total Price")
    sales_table.heading("Sale Time", text="Sale Time")
    sales_table.heading("User ID", text="User ID")
    sales_table.heading("Username", text="Username")
    sales_table.pack(fill="both", expand=True)
    # แสดงตาราง
    sales_table.pack(side="left", fill="both", expand=True, padx=10, pady=10)
    
    
    def load_sales_data(query=""):
        # ล้างข้อมูลเก่าในตาราง
        for row in sales_table.get_children():
            sales_table.delete(row)

        sales_data = []  # เก็บข้อมูลที่ผ่านการค้นหา

        # ดึงข้อมูลการขาย
        for sale in fetch_sales():
            if (
                query.lower() in str(sale[1]).lower() or  # Product Name
                query.lower() in sale[4].lower() or  # Sale Time
                query.lower() in sale[6].lower()     # User ID
            ):
                sales_data.append(sale)
                sales_table.insert("", "end", values=sale)

        return sales_data 

    # ฟังก์ชันการค้นหา
    def on_search(event):
        query = Sales_Records_search_entry.get()
        load_sales_data(query)

    Sales_Records_search_entry.bind("<KeyRelease>", on_search)

    # โหลดข้อมูลครั้งแรก
    load_sales_data()
    
        # ฟังก์ชันแสดงสินค้าขายดีในหน้าต่างใหม่
    def show_best_sellers():
        sales_data = load_sales_data()  # โหลดข้อมูลล่าสุด
        sales_count = {}

        # นับจำนวนสินค้าที่ถูกขาย (รวมจำนวนที่ขาย)
        for sale in sales_data:
            product_name = sale[1]  # sale[1] คือชื่อสินค้า
            quantity_sold = sale[2]  # sale[2] คือจำนวนที่ขาย
            
            # บวกจำนวนที่ขายเข้ากับยอดขายของสินค้า
            sales_count[product_name] = sales_count.get(product_name, 0) + quantity_sold

        # เรียงลำดับสินค้าขายดีที่สุด
        sorted_sales = sorted(sales_count.items(), key=lambda x: x[1], reverse=True)

        # สร้างหน้าต่างใหม่
        best_sellers_window = ctk.CTkToplevel()
        best_sellers_window.title("Best Sellers")
        best_sellers_window.geometry("400x800")
        # กำหนดสีพื้นหลัง
        best_sellers_window.configure(fg_color="#332821")
        

        # ถ้ามีข้อมูล ให้แสดงผล
        if sorted_sales:
            result_text = "\n\n".join([f"{i+1}. {name} - {count} items sold" for i, (name, count) in enumerate(sorted_sales)])
        else:
            result_text = "ไม่พบข้อมูลสินค้าขายดี"

        # แสดงผลใน Label
        label = ctk.CTkLabel(best_sellers_window, text=result_text, justify="left")
        label.pack(pady=20, padx=20)
        
        
        best_sellers_window.lift()
        best_sellers_window.focus_force()
        best_sellers_window.grab_set()

    # ส่วนปุ่มควบคุม # กรอบปุ่มควบคุม
    button_frame = ctk.CTkFrame(
    content_area, 
    fg_color="#4f4138",   # ✅ สีพื้นหลังของเฟรม
    corner_radius=0,     # ✅ ขอบมนของเฟรม
    )
    button_frame.pack(fill="x", pady=(10, 20), padx=(50, 50))
    # 🔥 บังคับให้ `height` ทำงาน
    button_frame.pack_propagate(False)  
    button_frame.configure(height=40)  # ✅ กำหนดความสูงที่ต้องการ
        
    # 🔘 ปุ่มต่าง ๆ 
    ctk.CTkButton(button_frame, text="Edit Sale",fg_color="#b58668", hover_color="#5a4b3e",corner_radius=20
                  ,width=150, height=30 , command=lambda: edit_sale(sales_table)).pack(side="left", padx=10)
    ctk.CTkButton(button_frame, text="Delete Sale",fg_color="#d9534f", hover_color="#c9302c", corner_radius=20
                  ,width=150,height=30 , command=lambda: delete_sale(sales_table)).pack(side="left", padx=10)
    ctk.CTkButton(button_frame, text="Refresh",fg_color="#b58668", hover_color="#5a4b3e",corner_radius=20
                  ,width=150, height=30 , command=lambda: load_sales_data()).pack(side="right", padx=10)
    ctk.CTkButton(button_frame, text="Best Sellers", fg_color="#4caf50", hover_color="#388e3c",
              corner_radius=20, width=150, height=30, command=show_best_sellers).pack(side="left", padx=10)


def edit_sale(sales_table):
    selected_item = sales_table.selection()
    if not selected_item:
        messagebox.showwarning("Warning", "Please select a sale record to edit!")
        return

    sale = sales_table.item(selected_item, "values")
    sale_id, product_name, quantity_sold, total_price, sale_time, userid, username = sale


    def submit_update():
        updated_product_name = product_name_entry.get()
        updated_quantity_sold = quantity_entry.get()
        updated_total_price = total_price_entry.get()
        updated_sale_time = sale_time_entry.get()
        updated_userid = userid_entry.get()
        updated_username = username_entry.get()


        # ตรวจสอบค่าที่กรอก
        if not updated_quantity_sold.isdigit() or int(updated_quantity_sold) <= 0:
            messagebox.showerror("Error", "Quantity must be a positive integer!")
            return

        if not is_float(updated_total_price) or float(updated_total_price) <= 0:
            messagebox.showerror("Error", "Total Price must be a positive number!")
            return

        # ตรวจสอบรูปแบบของเวลา (เช่น YYYY-MM-DD HH:MM:SS)
        try:
            datetime.strptime(updated_sale_time, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            messagebox.showerror("Error", "Invalid date-time format! Use YYYY-MM-DD HH:MM:SS.")
            return

        # อัปเดตข้อมูลในฐานข้อมูล
        try:
            conn = sqlite3.connect(database_path)
            cursor = conn.cursor()
            cursor.execute("""
            UPDATE sales
            SET product_name = ?, quantity_sold = ?, total_price = ?, sale_time = ?, userid = ?, username = ?
            WHERE id = ? """,(updated_product_name, int(updated_quantity_sold), float(updated_total_price), updated_sale_time, updated_userid, updated_username, sale_id))

            conn.commit()
            messagebox.showinfo("Success", "Sale record updated successfully!")
            load_sales_data(sales_table)
            edit_window.destroy()
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"An error occurred: {e}")
        finally:
            conn.close()

    # สร้างหน้าต่าง Edit Sale
    edit_window = ctk.CTkToplevel()
    edit_window.title("Edit Sale Record")
     # กำหนดขนาดหน้าต่าง
    width = 400
    height = 650
    # คำนวณตำแหน่งให้อยู่ตรงกลางหน้าจอ
    screen_width = edit_window.winfo_screenwidth()
    screen_height = edit_window.winfo_screenheight()
    x = screen_width - width  # ตำแหน่ง x ติดขอบขวา
    y = (screen_height - height) // 2
    # ตั้งค่าขนาดและตำแหน่งของหน้าต่าง
    edit_window.geometry(f"{width}x{height}+{x}+{y}") #กำหนดขนาดของหน้าต่างและตำแหน่งหน้าต่างบนหน้าจอ โดยใช้ค่า width, height, x, และ y ที่คำนวณมา
    # กำหนดสีพื้นหลัง
    edit_window.configure(fg_color="#332821")  # ใช้โค้ดสี HEX สำหรับสีพื้นหลัง
    
    edit_window.lift()  # นำ popup ไปอยู่ด้านบน
    edit_window.focus_force()  # บังคับโฟกัสไปที่ popup
    edit_window.grab_set()  

    ctk.CTkLabel(edit_window, text="Product Name", font=("Helvetica", 16)).pack(pady=(20, 1))
    product_name_entry = ctk.CTkEntry(edit_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
    product_name_entry.insert(0, product_name)
    product_name_entry.pack(pady=(0, 10))

    ctk.CTkLabel(edit_window, text="Quantity Sold", font=("Helvetica", 16)).pack(pady=(0, 0))
    quantity_entry = ctk.CTkEntry(edit_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
    quantity_entry.insert(0, quantity_sold)
    quantity_entry.pack(pady=(0, 20))

    ctk.CTkLabel(edit_window, text="Total Price", font=("Helvetica", 16)).pack(pady=(0, 0))
    total_price_entry = ctk.CTkEntry(edit_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
    total_price_entry.insert(0, total_price)
    total_price_entry.pack(pady=(0, 20))

    ctk.CTkLabel(edit_window, text="Sale Time (YYYY-MM-DD HH:MM:SS)", font=("Helvetica", 16)).pack(pady=(0, 0))
    sale_time_entry = ctk.CTkEntry(edit_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
    sale_time_entry.insert(0, sale_time)
    sale_time_entry.pack(pady=(0, 20))

    ctk.CTkLabel(edit_window, text="User ID", font=("Helvetica", 16)).pack(pady=(0, 0))
    userid_entry = ctk.CTkEntry(edit_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
    userid_entry.insert(0, userid)
    userid_entry.pack(pady=(0, 20))

    ctk.CTkLabel(edit_window, text="Username", font=("Helvetica", 16)).pack(pady=(0, 0))
    username_entry = ctk.CTkEntry(edit_window, fg_color="#fed9b8", text_color="#472729", border_width=0, corner_radius=50, width=200, height=30)
    username_entry.insert(0, username)
    username_entry.pack(pady=(0, 20))


    ctk.CTkButton(edit_window, text="Submit", font=("Helvetica", 20), command=submit_update,text_color="#472729",
                  fg_color="#deac99",hover_color="#ea9a89", corner_radius=50,width=150, height=37).pack(pady=10)

def delete_sale(sales_table):
    selected_item = sales_table.selection()
    if not selected_item:
        messagebox.showwarning("Warning", "Please select a sale record to delete!")
        return

    sale = sales_table.item(selected_item, "values")
    sale_id = sale[0]  # ดึง Sale ID จากเรคอร์ดที่เลือก

    # ยืนยันการลบ
    confirm = messagebox.askyesno("Confirm", f"Are you sure you want to delete Sale ID {sale_id}?")
    if not confirm:
        return

    # ลบข้อมูลในฐานข้อมูล
    try:
        conn = sqlite3.connect(database_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM sales WHERE id = ?", (sale_id,))
        conn.commit()

        messagebox.showinfo("Success", f"Sale ID {sale_id} deleted successfully!")
        load_sales_data(sales_table)  # รีเฟรชข้อมูลในตาราง
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"An error occurred: {e}")
    finally:
        conn.close()



# ฟังก์ชันสำหรับโหลดข้อมูลการขาย
def load_sales_data(table):
    for row in table.get_children():
        table.delete(row)  # ลบข้อมูลเก่าก่อน
    for sale in fetch_sales():
        table.insert("", "end", values=sale)


# ฟังก์ชันสำหรับดึงข้อมูลการขายจากฐานข้อมูล
def fetch_sales():
    try:
        conn = sqlite3.connect(database_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, product_name, quantity_sold, total_price, sale_time, userid, username FROM sales")
        rows = cursor.fetchall()
        conn.close()
        return rows
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"An error occurred while fetching sales data: {e}")
        return []


"-----------------------------------"

# ฟังก์ชันสร้างหน้าต่าง Admin Dashboard
def create_admin_window():
    global admin_window, content_area
    admin_window = ctk.CTk()
    admin_window.title(" Admin ")
    width = 1500
    height = 700
    screen_width = admin_window.winfo_screenwidth() #ดึงความกว้างของหน้าจอที่แสดงผล
    screen_height = admin_window.winfo_screenheight() #ดึงความสูงของหน้าจอ
    x = (screen_width - width) // 2 #คำนวณตำแหน่ง x เพื่อให้หน้าต่างอยู่ตรงกลางในแนวนอน โดยการตั้งค่า x เป็นความกว้างของหน้าจอลบด้วยความกว้างของหน้าต่าง แล้วหาร 2
    y = (screen_height - height) // 4 #คำนวณตำแหน่ง y ให้หน้าต่างอยู่ที่ประมาณกลางในแนวตั้ง แต่ปรับให้สูงขึ้นมาหน่อย (เนื่องจากหารด้วย 4) เพื่อไม่ให้หน้าต่างอยู่เกินกลางมาก
    admin_window.geometry(f"{width}x{height}+{x}+{y}") #กำหนดขนาดหน้าต่างและตำแหน่งของหน้าต่างบนหน้าจอ โดยใช้ค่าจากตัวแปร width, height, x, และ y ที่คำนวณมาก่อนหน้านี้
    admin_window.configure(fg_color="#3b2f28")

    """---------------------- หน้าต่างฝั่งซ้าย ----------------------"""
    # Sidebar แสดงเมนูปุ่มเมนูต่าง ๆ
    sidebar = ctk.CTkFrame(
        admin_window, 
        width=200, 
        fg_color="#261e19",       # สีพื้นหลัง
        corner_radius=0          # กำหนดความมนของมุม (ตัวเลขที่สูงขึ้นจะทำให้มุมมนมากขึ้น)
    )
    sidebar.pack(side="left", fill="both")

    menu_items = [
        {"text": "📊 Store Summary", "command": show_dashboard, "pady": (40, 25)},
        {"text": "🎸 Manage Products", "command": show_table, "pady": (0, 25)},
        {"text": "📦 Sales Records", "command": show_sales, "pady": (0, 25)},
    ]
    button_width = 190  # 🔥 กำหนดความกว้างเท่ากันทุกปุ่ม
    button_height = 35  # 🔥 กำหนดความสูงเท่ากันทุกปุ่ม

    # 🔘 สร้างปุ่มเมนู
    for item in menu_items:
        ctk.CTkButton(
            sidebar, text=item["text"], fg_color="#b58668", font=("Helvetica", 18),  hover_color="#5a4b3e", corner_radius=20, 
            width=button_width,  height=button_height,  command=item["command"]).pack(side="top", padx=10, pady=item["pady"])  # ใช้ค่า pady ตามที่กำหนด
        
    def logout():
        confirm = messagebox.askyesno("Log Out", "คุณต้องการออกจากระบบหรือไม่?")
        if confirm:
            admin_window.destroy()  # ปิดหน้าต่างปัจจุบัน
            subprocess.Popen(["python", r"C:\Project_Python\Project\login.py"])  # เปิดไฟล์ login.py

    # สร้างปุ่ม Log Out
    ctk.CTkButton(sidebar, text="🚪 Log Out", fg_color="#b58668",font=("Helvetica", 18), hover_color="#5a4b3e", corner_radius=20
        , width=190,height=35,command=logout).pack(side="bottom", padx=10, pady=40)  # ติดด้านล่างของ Sidebar
    
    # โหลดรูปภาพ โลโก้ตกแต่งแกรมๆ
    image_path = r"C:\Project_Python\photo\admin\admin.png"
    image = ctk.CTkImage(light_image=Image.open(image_path), size=(200, 200))  # ปรับขนาดภาพ
    # แสดงรูปภาพใน Sidebar
    logo_label = ctk.CTkLabel(sidebar, image=image, text="")  # แสดงแค่รูป ไม่แสดงข้อความ
    logo_label.pack(side="top", pady=(70, 0))  # ตำแหน่งด้านบน และเพิ่มระยะห่าง
    
    """---------------------- จบหน้าต่างฝั่งซ้าย ----------------------"""
    
    """---------------------- หน้าต่างฝั่งขวา ----------------------"""
    # Content Area พื้นที่แสดงเนื้อหา ส่วนหลักของหน้าต่าง
    content_area = ctk.CTkFrame(admin_window,fg_color="transparent",corner_radius=0)
    content_area.pack(side="right", expand=True, fill="both") #กำหนด content_area อยู่ทางด้านขวาของพื้นที่ภายในหน้าต่างหรือกรอบ กำหนดให้ content_area ขยายทั้งในแนวนอนและแนวตั้งเพื่อเติมเต็มพื้นที่ที่เหลือทั้งหมดของพื้นที่ที่จัดวาง (หน้าต่างหรือกรอบ) ไม่ว่าจะเป็นขนาดกว้างหรือสูง
    
    # โหลดภาพพื้นหลัง
    content_area_image = ctk.CTkImage(
    light_image=Image.open(r"C:\Project_Python\photo\admin\Content_Area.png"),
    size=(1400, 800)
    )
    # แสดงภาพพื้นหลัง
    content_area_label = ctk.CTkLabel(content_area, image=content_area_image, text="")
    content_area_label.place(relwidth=1, relheight=1)  # ขยายเต็ม content_area

    # เรียกใช้งาน Mainloop
    admin_window.mainloop() 
    
# เริ่มต้นโปรแกรม
if __name__ == "__main__":
    # สร้างตารางในฐานข้อมูล
    create_admin_window()  # สร้างหน้าต่างหลัก
    