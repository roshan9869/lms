import tkinter as tk
from tkinter import ttk, messagebox
import pymysql

# ----------------- Database Configuration -----------------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Sometimes@123",  # Your password
    "database": "db_lms"          # Your database name
}

# ----------------- Backend Logic -----------------
def fetch_books_from_db():
    """Connects to DB, runs query, and returns list of rows."""
    conn = None
    try:
        # Connect using PyMySQL (bypasses the caching_sha2_password issue)
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # SQL Query
        query = "SELECT isbn, title, author FROM tbl_books"
        cursor.execute(query)
        rows = cursor.fetchall()
        
        return rows

    except Exception as e:
        messagebox.showerror("Database Error", f"Failed to connect:\n{e}")
        return None
        
    finally:
        # Always close the connection if it exists
        if conn:
            conn.close()

# ----------------- GUI Logic -----------------
def on_connect_click():
    """Handles the button click event."""
    # 1. Clear existing data in the table
    for item in tree.get_children():
        tree.delete(item)
    
    # 2. Fetch new data
    data = fetch_books_from_db()
    
    # 3. Insert data into the table
    if data:
        for row in data:
            # row is a tuple like ('978-3-16', 'Python 101', 'Guido')
            tree.insert("", "end", values=row)
            
        messagebox.showinfo("Success", f"Loaded {len(data)} books successfully!")

# ----------------- Main Window Setup -----------------
root = tk.Tk()
root.title("Library Book Viewer")
root.geometry("600x450")
root.configure(bg="#f0f2f5")

# -- Header --
lbl_title = tk.Label(root, text="Database Connection Test", 
                     font=("Helvetica", 16, "bold"), bg="#f0f2f5", fg="#2c3e50")
lbl_title.pack(pady=(20, 10))

# -- Connect Button --
btn_connect = tk.Button(root, text="Connect to Database", 
                        command=on_connect_click,
                        bg="#27ae60", fg="white", 
                        font=("Arial", 12, "bold"), padx=20, pady=5)
btn_connect.pack(pady=10)

# -- Table Frame (for Scrollbar) --
frame_table = tk.Frame(root)
frame_table.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

# -- The Table (Treeview) --
columns = ("isbn", "title", "author")
tree = ttk.Treeview(frame_table, columns=columns, show="headings")

# Define Headings
tree.heading("isbn", text="ISBN")
tree.heading("title", text="Book Title")
tree.heading("author", text="Author Name")

# Define Column Widths
tree.column("isbn", width=100, anchor=tk.CENTER)
tree.column("title", width=250, anchor=tk.W)
tree.column("author", width=150, anchor=tk.W)

# -- Scrollbar --
scrollbar = ttk.Scrollbar(frame_table, orient=tk.VERTICAL, command=tree.yview)
tree.configure(yscroll=scrollbar.set)

# Pack everything
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# Start App
root.mainloop()