from tkinter import *
from tkinter import messagebox
import mysql.connector
import sys
import traceback
import pymysql


# ---------- GLOBAL ERROR HANDLER ----------
def log_error(context, e):
    print(f"\n❌ ERROR in {context} ❌", flush=True)
    traceback.print_exc()
    print("❌ END ERROR ❌\n", flush=True)

# ---------- THEME COLORS ----------
COLOR_BG = "#f0f2f5"
COLOR_PRIMARY = "#2c3e50"
COLOR_ACCENT = "#3498db"
COLOR_SUCCESS = "#27ae60"
COLOR_SECONDARY = "#95a5a6"
COLOR_ERROR = "#e74c3c"
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Sometimes@123",  # Your password
    "database": "db_lms"          # Your database name
}

# -------------------- database connection --------------------
def connect_db():
    try:
         conn = pymysql.connect(**DB_CONFIG)
         return conn
    except Exception as e:
        print("connect_db error", e)
        raise


def open_admin_window(mem_id):
    try:
        print("before importing managebooks")
        import ManageBooks
        print("after")
        ManageBooks.init_gui()
    except Exception as e:
        log_error("open_admin_window", e)
        messagebox.showerror("Error", "Failed to open admin window")


def open_student_window(mem_id):
    try:
        import BorrowBooks
        BorrowBooks.start(mem_id)
    except Exception as e:
        log_error("open_student_window", e)
        messagebox.showerror("Error", "Failed to open student window")


# ------------------ Main Window ------------------
root = Tk()
print("root created")
root.title("Library Management System - Login")
root.geometry("450x500")
root.resizable(False, False)
root.configure(bg=COLOR_BG)

# ---8--------------- Header ------------------
header = Frame(root, bg=COLOR_PRIMARY, height=100)
header.pack(fill=X)

Label(header, text="Welcome Back", font=("Helvetica", 22, "bold"),
      bg=COLOR_PRIMARY, fg="white").pack(pady=(25, 5))

Label(header, text="Please sign in to your account",
      font=("Helvetica", 10), bg=COLOR_PRIMARY,
      fg="#bdc3c7").pack(pady=(0, 20))

# ------------------ Main Login Frame ------------------
main_frame = Frame(root, bg=COLOR_BG, padx=40, pady=20)
main_frame.pack(expand=True, fill=BOTH)

Label(main_frame, text="Email Address", font=("Arial", 10, "bold"),
      bg=COLOR_BG, fg=COLOR_PRIMARY).pack(fill=X, anchor=W)

entry_username = Entry(main_frame, font=("Arial", 11))
entry_username.pack(ipady=5, fill=X)
entry_username.insert(0, "khemrajjoshijk@gmail.com")

lbl_err_user = Label(main_frame, text="", fg=COLOR_ERROR, bg=COLOR_BG)
lbl_err_user.pack(fill=X)

Label(main_frame, text="Password", font=("Arial", 10, "bold"),
      bg=COLOR_BG, fg=COLOR_PRIMARY).pack(fill=X, anchor=W)

entry_password = Entry(main_frame, font=("Arial", 11), show="*")
entry_password.pack(ipady=5, fill=X)
entry_password.insert(0, "Sometimes@123")

lbl_err_pass = Label(main_frame, text="", fg=COLOR_ERROR, bg=COLOR_BG)
lbl_err_pass.pack(fill=X)


# ------------------ Login Logic ------------------
def login():
    try:
        username = entry_username.get().strip()
        password = entry_password.get().strip()

        if not username or not password:
            messagebox.showerror("Error", "All fields required")
            return
        print("before connection")
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT mem_id, role FROM memberinfo WHERE email=%s AND password=%s",
            (username, password)
        )
        result = cursor.fetchone()

        if not result:
            messagebox.showerror("Error", "Invalid credentials")
            return

        mem_id, role = result
        messagebox.showinfo("Success", f"Logged in as {role}")

        if role == "ADM":
            open_admin_window(mem_id)
        else:
            open_student_window(mem_id)

        root.destroy()

    except Exception as e:
        log_error("login", e)
        messagebox.showerror("Error", "Login failed")
    finally:
        try:
            cursor.close()
            conn.close()
        except:
            pass


# ------------------ Signup Window ------------------
def open_signup():
    try:
        root.withdraw()
        signup = Toplevel(root)
        signup.title("Signup")
        signup.geometry("400x400")

        Label(signup, text="Signup Page").pack(pady=20)

    except Exception as e:
        log_error("open_signup", e)
        messagebox.showerror("Error", "Signup window failed")


Button(main_frame, text="SIGN IN",
       bg=COLOR_ACCENT, fg="white",
       command=login).pack(fill=X, pady=10)

Label(main_frame, text="Create account",
      fg=COLOR_ACCENT, cursor="hand2").pack()
Label(main_frame, text="Create account").bind("<Button-1>", lambda e: open_signup())

root.mainloop()
