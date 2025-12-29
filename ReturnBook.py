import tkinter as tk
from tkinter import *
from tkinter import ttk, messagebox
import pymysql  # Using pymysql to avoid sha2_password errors

# ---------- THEME COLORS ----------
COLOR_BG = "#f0f2f5"
COLOR_PRIMARY = "#2c3e50"
COLOR_ACCENT = "#3498db"
COLOR_SUCCESS = "#27ae60"
COLOR_DANGER = "#e74c3c"
COLOR_WARNING = "#f39c12"

# Global variable to hold root to avoid reference errors
root = None

# ---------- DATABASE CONFIGURATION ----------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Sometimes@123",  # Your password
    "database": "db_lms"          # Your database name
}

#---------- GO BACK --------------
def go_back_to_managebooks():
    global root
    if root:
        root.destroy()
    try:
        import ManageBooks 
        ManageBooks.init_gui()
    except ImportError:
        messagebox.showerror("Error", "ManageBooks module not found.")

# ---------- DATABASE CONNECTION ----------
def connect_db():
    try:
        # PyMySQL handles modern auth plugins much better than older mysql-connector
        conn = pymysql.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"❌ DATABASE CONNECTION FAILED: {e}", flush=True)
        messagebox.showerror("Connection Error", f"Could not connect to database:\n{e}")
        return None

# ---------- CLEAR SEARCH ----------
def clear_search():
    entry_student.delete(0, END)
    for row in borrowed_table.get_children():
        borrowed_table.delete(row)

# ---------- SEARCH STUDENT ----------
def search_student():
    name = entry_student.get().strip()
    if not name:
        messagebox.showwarning("Input Error", "Enter student name to search")
        return

    # Clear current table data
    for row in borrowed_table.get_children():
        borrowed_table.delete(row)

    conn = connect_db()
    if not conn:
        return

    try:
        cursor = conn.cursor()
        # Query stays the same, PyMySQL uses %s for placeholders
        query = """
            SELECT 
                bd.borrow_id,
                m.full_name,
                b.isbn,
                b.title,
                bd.borrow_date,
                DATEDIFF(CURDATE(), bd.borrow_date) AS days_borrowed
            FROM borrowdetail bd
            JOIN memberinfo m ON bd.mem_id = m.mem_id
            JOIN tbl_books b ON bd.isbn = b.isbn
            WHERE m.full_name LIKE %s
              AND bd.return_date IS NULL
        """
        cursor.execute(query, (f"%{name}%",))
        records = cursor.fetchall()

        if not records:
            messagebox.showinfo("No Records", "No borrowed books found for this student.")
            return

        for row in records:
            borrowed_table.insert("", END, values=row)

    except Exception as e:
        print(f"❌ SEARCH ERROR: {e}", flush=True)
        messagebox.showerror("Search Error", str(e))
    finally:
        if conn:
            conn.close()

# ---------- RETURN BOOK ----------
def return_book():
    selected = borrowed_table.selection()
    if not selected:
        messagebox.showwarning("No selection", "Select a book from the table to return")
        return

    confirm = messagebox.askyesno("Confirm Return", "Are you sure you want to mark this book as returned?")
    if not confirm:
        return

    item_values = borrowed_table.item(selected[0])["values"]
    borrow_id = item_values[0]

    conn = connect_db()
    if not conn:
        return

    try:
        cursor = conn.cursor()
        query = "UPDATE borrowdetail SET return_date = CURDATE() WHERE borrow_id = %s"
        cursor.execute(query, (borrow_id,))
        conn.commit()
        
        messagebox.showinfo("Success", "Book returned successfully")
        search_student() # Refresh the list

    except Exception as e:
        messagebox.showerror("Error", f"Failed to update record: {e}")
    finally:
        if conn:
            conn.close()

# ---------- GUI INITIALIZATION WRAPPER ----------
def init_gui():
    global root, entry_student, borrowed_table
    root = Tk()
    root.title("Library Management System - Return Book")
    root.geometry("1000x650")
    root.configure(bg=COLOR_BG)

    # Styling Treeview
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview", background="#ffffff", foreground="black", 
                    rowheight=30, fieldbackground="#ffffff", font=("Arial", 10))
    style.configure("Treeview.Heading", font=("Arial", 10, "bold"), background="#e1e1e1")
    style.map("Treeview", background=[('selected', COLOR_ACCENT)])

    # Header
    header = Frame(root, bg=COLOR_PRIMARY, height=70)
    header.pack(fill=X)
    Label(header, text="RETURN BOOK MANAGEMENT", font=("Helvetica", 18, "bold"), 
          fg="white", bg=COLOR_PRIMARY).pack(pady=15)

    # Main Container
    container = Frame(root, bg=COLOR_BG, padx=30, pady=20)
    container.pack(fill=BOTH, expand=True)

    # ---------- SEARCH SECTION ----------
    search_section = LabelFrame(container, text=" Search Borrowed Books ", 
                                font=("Arial", 11, "bold"), bg=COLOR_BG, padx=15, pady=15)
    search_section.pack(fill=X, pady=(0, 20))

    Label(search_section, text="Student Name:", font=("Arial", 10), bg=COLOR_BG).pack(side=LEFT, padx=5)
    entry_student = Entry(search_section, font=("Arial", 11), width=35, bd=1, relief=SOLID)
    entry_student.pack(side=LEFT, padx=10, ipady=4)

    # Action buttons within the search section
    Button(search_section, text="SEARCH", bg=COLOR_ACCENT, fg="white", font=("Arial", 9, "bold"), 
           command=search_student, width=12, cursor="hand2", bd=0).pack(side=LEFT, padx=5)

    Button(search_section, text="RESET", bg="#bdc3c7", fg="#2c3e50", font=("Arial", 9, "bold"), 
           command=clear_search, width=10, cursor="hand2", bd=0).pack(side=LEFT, padx=5)

    # ---------- TABLE SECTION ----------
    table_frame = Frame(container, bg=COLOR_BG)
    table_frame.pack(fill=BOTH, expand=True)

    columns = ("BORROW_ID", "Student Name", "ISBN", "Book Title", "Borrow Date", "Days Held")
    borrowed_table = ttk.Treeview(table_frame, columns=columns, show="headings")

    # Column Configurations
    borrowed_table.heading("BORROW_ID", text="ID")
    borrowed_table.column("BORROW_ID", width=50, anchor=CENTER)

    column_widths = {
        "Student Name": 180,
        "ISBN": 120,
        "Book Title": 280,
        "Borrow Date": 120,
        "Days Held": 100
    }

    for col, width in column_widths.items():
        borrowed_table.heading(col, text=col)
        borrowed_table.column(col, width=width, anchor=W if "Title" in col else CENTER)

    # Scrollbar
    scrollbar = ttk.Scrollbar(table_frame, orient=VERTICAL, command=borrowed_table.yview)
    borrowed_table.configure(yscrollcommand=scrollbar.set)

    borrowed_table.pack(side=LEFT, fill=BOTH, expand=True)
    scrollbar.pack(side=RIGHT, fill=Y)

    # ---------- ACTION BUTTONS ----------
    footer_frame = Frame(container, bg=COLOR_BG)
    footer_frame.pack(fill=X, pady=20)

    btn_config = {"font": ("Arial", 11, "bold"), "fg": "white", "width": 20, "pady": 8, "cursor": "hand2"}

    # Back button and Return button
    Button(footer_frame, text="⬅ BACK TO DASHBOARD", bg="#7f8c8d", 
           command=go_back_to_managebooks, **btn_config).pack(side=LEFT)
    Button(footer_frame, text="CONFIRM RETURN", bg=COLOR_DANGER, 
           command=return_book, **btn_config).pack(side=RIGHT)

    root.mainloop()

if __name__ == "__main__":
    init_gui()