from tkinter import *
from tkinter import messagebox
import pymysql

# ---------- THEME COLORS ----------
COLOR_BG = "#f0f2f5"
COLOR_PRIMARY = "#2c3e50"
COLOR_ACCENT = "#3498db"
COLOR_SUCCESS = "#27ae60"
COLOR_SECONDARY = "#95a5a6"
COLOR_ERROR = "#e74c3c" # Red for errors

# ---------- DATABASE CONFIGURATION ----------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Sometimes@123",
    "database": "db_lms"
}

#--------------------database connection-------------
def connect_db(): 
    # Using pymysql to avoid caching_sha2_password issues
    return pymysql.connect(**DB_CONFIG)

def open_admin_window(mem_id):
    import ManageBooks
    ManageBooks.init_gui()   

def open_student_window(mem_id):
    import BorrowBooks
    BorrowBooks.start(mem_id)

# ------------------ Main Window ------------------
root = Tk()
root.title("Library Management System - Login")
root.geometry("450x500") 
root.resizable(False, False)
root.configure(bg=COLOR_BG)

# ------------------ Header ------------------
header = Frame(root, bg=COLOR_PRIMARY, height=100)
header.pack(fill=X)

Label(
    header,
    text="Welcome Back",
    font=("Helvetica", 22, "bold"),
    bg=COLOR_PRIMARY,
    fg="white"
).pack(pady=(25, 5))

Label(
    header,
    text="Please sign in to your account",
    font=("Helvetica", 10),
    bg=COLOR_PRIMARY,
    fg="#bdc3c7"
).pack(pady=(0, 20))

# ------------------ Main Login Frame ------------------
main_frame = Frame(root, bg=COLOR_BG, padx=40, pady=20)
main_frame.pack(expand=True, fill=BOTH)

# Email Section
Label(main_frame, text="Email Address", font=("Arial", 10, "bold"), bg=COLOR_BG, fg=COLOR_PRIMARY).pack(fill=X, anchor=W)
entry_username = Entry(main_frame, font=("Arial", 11), bd=1, relief=SOLID)
entry_username.pack(pady=(5, 0), ipady=5, fill=X)
entry_username.insert(0, "khemrajjoshijk@gmail.com")

# Error Label for Email
lbl_err_user = Label(main_frame, text="", fg=COLOR_ERROR, bg=COLOR_BG, font=("Arial", 8), anchor=W)
lbl_err_user.pack(fill=X, pady=(0, 10))

# Password Section
Label(main_frame, text="Password", font=("Arial", 10, "bold"), bg=COLOR_BG, fg=COLOR_PRIMARY).pack(fill=X, anchor=W)
entry_password = Entry(main_frame, font=("Arial", 11), bd=1, relief=SOLID, show="*")
entry_password.pack(pady=(5, 0), ipady=5, fill=X)
entry_password.insert(0, "Sometimes@123")

# Error Label for Password
lbl_err_pass = Label(main_frame, text="", fg=COLOR_ERROR, bg=COLOR_BG, font=("Arial", 8), anchor=W)
lbl_err_pass.pack(fill=X, pady=(0, 15))

# ------------------ Login Logic ------------------
def login():
    username = entry_username.get().strip()
    password = entry_password.get().strip()
    
    is_valid = True

    # Validate Username
    if not username:
        lbl_err_user.config(text="* Email is required")
        is_valid = False
    else:
        lbl_err_user.config(text="")

    # Validate Password
    if not password:
        lbl_err_pass.config(text="* Password is required")
        is_valid = False
    else:
        lbl_err_pass.config(text="")

    if not is_valid:
        return

    conn = None
    try:
        conn = connect_db()
        cursor = conn.cursor()
        query = "SELECT mem_id, role FROM memberinfo WHERE email=%s AND password=%s"
        cursor.execute(query, (username, password))
        result = cursor.fetchone()

        if result:
            mem_id, role = result
            messagebox.showinfo("Success", f"Login Successful! Role: {role}")
            root.destroy()
            if role == "ADM":
                open_admin_window(mem_id)
            elif role == "USR":
                open_student_window(mem_id)
        else:
            messagebox.showerror("Error", "Invalid email or password")
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
    finally:
        if conn:
            cursor.close()
            conn.close()

# ------------------ Signup Window ------------------
def open_signup():
    root.withdraw()
    signup_window = Toplevel(root)
    signup_window.title("Create Account")
    signup_window.geometry("450x650") 
    signup_window.resizable(False, False)
    signup_window.configure(bg=COLOR_BG)

    S_Header = Frame(signup_window, bg=COLOR_ACCENT, height=80)
    S_Header.pack(fill=X)
    Label(S_Header, text="Join the Library", font=("Arial", 16, "bold"), bg=COLOR_ACCENT, fg="white").pack(pady=25)

    s_frame = Frame(signup_window, bg=COLOR_BG, padx=40, pady=20)
    s_frame.pack(fill=BOTH, expand=True)

    def create_field(label_text, is_password=False):
        Label(s_frame, text=label_text, font=("Arial", 9, "bold"), bg=COLOR_BG).pack(fill=X, anchor=W, pady=(5, 0))
        ent = Entry(s_frame, font=("Arial", 10), bd=1, relief=SOLID)
        if is_password:
            ent.config(show="*")
        ent.pack(ipady=5, fill=X, pady=(2, 0))
        
        err_lbl = Label(s_frame, text="", fg=COLOR_ERROR, bg=COLOR_BG, font=("Arial", 8), anchor=W)
        err_lbl.pack(fill=X, pady=(0, 5))
        
        return ent, err_lbl

    e_name, err_name = create_field("Full Name")
    e_email, err_email = create_field("Email")
    e_pass, err_pass = create_field("Password", is_password=True)
    e_conf, err_conf = create_field("Confirm Password", is_password=True)

    def signup_action():
        name = e_name.get().strip()
        email = e_email.get().strip()
        password = e_pass.get().strip()
        confirm = e_conf.get().strip()

        # Simple validation
        err_name.config(text="")
        err_email.config(text="")
        err_pass.config(text="")
        err_conf.config(text="")

        if not name: err_name.config(text="* Required"); return
        if not email: err_email.config(text="* Required"); return
        if not password: err_pass.config(text="* Required"); return
        if password != confirm:
            err_conf.config(text="* Passwords do not match")
            return

        conn = None
        try:
            conn = connect_db()
            cursor = conn.cursor()
            query = "INSERT INTO memberinfo (full_name, email, role, password) VALUES (%s, %s, %s, %s)"
            # Inserting as 'USR' role
            cursor.execute(query, (name, email, "USR", password))
            conn.commit()
            messagebox.showinfo("Success", "Account created successfully! You can now login.")
            signup_window.destroy()
            root.deiconify()
        except Exception as err:
            messagebox.showerror("Database Error", str(err))
        finally:
            if conn:
                conn.close()

    Button(s_frame, text="REGISTER NOW", bg=COLOR_SUCCESS, fg="white", font=("Arial", 10, "bold"), 
            pady=10, command=signup_action, cursor="hand2", bd=0).pack(pady=20, fill=X)
    
    Button(s_frame, text="Cancel", bg=COLOR_SECONDARY, fg="white", font=("Arial", 9), 
            command=lambda: [signup_window.destroy(), root.deiconify()], bd=0, pady=5).pack(fill=X)

# ------------------ Login Buttons ------------------
btn_login = Button(
    main_frame,
    text="SIGN IN",
    font=("Arial", 11, "bold"),
    bg=COLOR_ACCENT,
    fg="white",
    pady=10,
    cursor="hand2",
    bd=0, 
    command=login
)
btn_login.pack(pady=(0, 5), fill=X)

signup_link = Button(
    main_frame, 
    text="Don't have an account? Create one here", 
    fg=COLOR_ACCENT, 
    bg=COLOR_BG, 
    font=("Arial", 9, "underline"), 
    cursor="hand2",
    bd=0,
    command=open_signup
)
signup_link.pack(pady=10)

root.mainloop()