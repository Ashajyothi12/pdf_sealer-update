import tkinter as tk
from tkinter import ttk, messagebox
import json, os, uuid, sys
from datetime import datetime
from tkinter import font as tkfont
from google.cloud import storage
from google.cloud import firestore
from PIL import Image, ImageTk
import warnings
from PIL import Image, ImageTk, ImageOps
import traceback
warnings.filterwarnings("ignore", category=UserWarning, module='pkg_resources')
import firebase_admin
from google.cloud import firestore
import firebase_admin
from firebase_admin import credentials, firestore



from firebase_admin import credentials, firestore
import pyrebase

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS  # PyInstaller temporary folder
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Load Firebase config this way
with open(resource_path("firebase_config.json"), "r") as f:
    firebase_config = json.load(f)

# Initialize Pyrebase
firebase = pyrebase.initialize_app(firebase_config)
auth = firebase.auth()
db = firebase.database()



class AuthWindow:
    def __init__(self, root, on_success=None):
        self.root = root
        self.root.title("PDF Sealer")
        self.verification_sent = False  # ✅ Track if email already sent
        window_width = 1400
        window_height = 800

        # Get the screen dimension
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # Find the center point
        x = int((screen_width / 2) - (window_width / 2))
        y = int((screen_height / 2) - (window_height / 2))

        # Set the position of the window to the center of the screen
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
                
        # Professional color scheme
        self.primary_color = "#118480"# Dark blue-gray
        self.accent_color = "#3498db"  # Bright blue
        self.text_color = "#2c3e50"
        self.white = "#e7f3f2"
    
        self.root.configure(bg=self.primary_color)
        
        # Custom fonts
        self.title_font = tkfont.Font(family="Segoe UI", size=24, weight="bold")
        self.label_font = tkfont.Font(family="Segoe UI", size=10)
        self.button_font = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        
        # Left side with professional gradient/image
        # Left side with professional gradient/image
            # Left frame
        self.left_frame = tk.Frame(root, bg=self.primary_color, width=900)
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH)

        # Welcome section - move it slightly upward and to the right
        welcome_section = tk.Frame(self.left_frame, bg=self.primary_color)
        welcome_section.place(relx=0.48, rely=0.4, anchor="center")  # ← moved right and u

        # Welcome label
        welcome_label = tk.Label(welcome_section, text="Arch Engineering Services", 
                                font=("Segoe UI", 40, "bold"), 
                                bg=self.primary_color, fg="white")
        welcome_label.pack(pady=(10, 0))
        welcome_label.pack(pady=(160, 0), anchor="w", padx=10)


        desc_label = tk.Label(
            welcome_section,
            text=(
                "   Arch Engineering Services provides a fast and secure solution for\n"
                "   digitally applying Professional Engineer (PE) seals to PDF documents."
            ),
            bg=self.primary_color,
            fg="white",
            justify="left",
            font=("Segoe UI", 14),
            wraplength=600  # Adjust width as needed
        )
        desc_label.pack(pady=(0, 0))  # Space below the welcome label





# Right side form container
        self.right_frame = tk.Frame(root, bg=self.white, width=500, height=650)
        self.right_frame.place(relx=0.95, rely=0.5, anchor='e')

        
        self.on_success = on_success if on_success else lambda: None
        self.show_welcome()
    def check_existing_session(self):
        try:
            session_path = "user_session.json"
            if os.path.exists(session_path):
                with open(session_path, "r") as f:
                    user = json.load(f)
                    account_info = auth.get_account_info(user['idToken'])
                    if account_info['users'][0]['emailVerified']:
                        self.root.destroy()
                        self.on_success()  # Direct to main app
                        return
        except Exception as e:
            print("Session check failed:", e)
        
        self.show_login()  # Show login if not already logged in

    
    def toggle_password(self, entry, field):
        if field == "pass":
            self.show_pass = not self.show_pass
            entry.config(show="" if self.show_pass else "•")
        elif field == "confirm":
            self.show_confirm = not self.show_confirm
            entry.config(show="" if self.show_confirm else "•")
        elif field == "login":
            self.show_login_pass = not self.show_login_pass
            entry.config(show="" if self.show_login_pass else "•")


    def clear(self):
        for widget in self.right_frame.winfo_children():
            widget.destroy()
            

    def show_welcome(self):
        self.clear()
        
        # Form container with subtle shadow effect
        form_container = tk.Frame(self.right_frame, bg=self.white, 
                                 padx=40, pady=90, highlightbackground="#118480",
                                 highlightthickness=2)
        form_container.place(relx=0.5, rely=0.5, anchor="center", width=450)
        
        # Title with professional styling
        title = tk.Label(form_container, text="Create Account", 
                         font=("Segoe UI", 22, "bold"),  # Smaller size (was 24)
                         bg=self.white, fg="#34495e")   # Changed color to a soft professional dark gray-blue
        title.pack(pady=(0, 25))

        
        # Name fields
        name_frame = tk.Frame(form_container, bg=self.white)
        name_frame.pack(fill=tk.X, pady=(26, 0))
        title.place(relx=0.25, rely=-0.17, anchor="n")  # Adjust rely (e.g., 0.04, 0.03) to lift higher

                
        # Company Name
        self.company_name_var = tk.StringVar()
        company_name_frame = tk.Frame(name_frame, bg=self.white)
        company_name_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(company_name_frame, text="Company Name", bg=self.white, 
                font=("Segoe UI", 11, "bold")).pack(anchor="w")
        tk.Entry(company_name_frame, textvariable=self.company_name_var, 
                font=self.label_font, bd=1, relief="solid",
                highlightbackground="#e0e0e0", highlightthickness=1).pack(fill=tk.X, ipady=5, pady=(5,0))

        # User Name
        self.full_name_var = tk.StringVar()
        full_name_frame = tk.Frame(name_frame, bg=self.white)
        full_name_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(15,0))
        tk.Label(full_name_frame, text="Full Name", bg=self.white, 
            font=("Segoe UI", 11, "bold")).pack(anchor="w")
        tk.Entry(full_name_frame, textvariable=self.full_name_var, 
            font=self.label_font, bd=1, relief="solid",
            highlightbackground="#e0e0e0", highlightthickness=1).pack(fill=tk.X, ipady=5, pady=(5,0))

        # Email with verification
        self.email_var = tk.StringVar()
        self.email_verified = False
        email_frame = tk.Frame(form_container, bg=self.white)
        email_frame.pack(fill=tk.X, pady=(20, 0))
        tk.Label(email_frame, text="Email", bg=self.white, 
               font=("Segoe UI", 11, "bold")).pack(anchor="w")
        
        email_entry_frame = tk.Frame(email_frame, bg=self.white)
        email_entry_frame.pack(fill=tk.X)
        tk.Entry(email_entry_frame, textvariable=self.email_var, 
               font=self.label_font, bd=1, relief="solid",
               highlightbackground="#e0e0e0", highlightthickness=1).pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)
        
        self.verify_btn = tk.Button(email_entry_frame, text="Verify", 
                                  font=self.button_font, bg=self.accent_color, fg=self.white,
                                  relief="flat", bd=0, padx=15,
                                  command=self.verify_email)
        self.verify_btn.pack(side=tk.RIGHT, padx=(10,0))
        
        self.verified_label = tk.Label(email_entry_frame, text="✓", fg="#27ae60", 
                                     bg=self.white, font=("Arial", 14))
        
        # Password fields
        password_frame = tk.Frame(form_container, bg=self.white)
        password_frame.pack(fill=tk.X, pady=(20,0))
        
        self.password_var = tk.StringVar()
        pass_frame = tk.Frame(password_frame, bg=self.white)
        pass_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(pass_frame, text="Password", bg=self.white, 
               font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.show_pass = False
        pass_entry = tk.Entry(pass_frame, textvariable=self.password_var, show="•", 
                    font=self.label_font, bd=1, relief="solid",
                    highlightbackground="#e0e0e0", highlightthickness=1)
        pass_entry.pack(fill=tk.X, ipady=5, pady=(5,0))

        show_btn = tk.Button(pass_frame, text="👁", bg=self.white, bd=0,
                            command=lambda: self.toggle_password(pass_entry, "pass"))
        show_btn.place(relx=0.93, rely=0.5, anchor="e")

        self.confirm_password_var = tk.StringVar()
        confirm_frame = tk.Frame(password_frame, bg=self.white)
        confirm_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(15,0))
        tk.Label(confirm_frame, text="Confirm Password", bg=self.white, 
               font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.show_confirm = False
        confirm_entry = tk.Entry(confirm_frame, textvariable=self.confirm_password_var, show="•", 
                    font=self.label_font, bd=1, relief="solid",
                    highlightbackground="#e0e0e0", highlightthickness=1)
        confirm_entry.pack(fill=tk.X, ipady=5, pady=(5,0))

        show_btn2 = tk.Button(confirm_frame, text="👁", bg=self.white, bd=0,
                            command=lambda: self.toggle_password(confirm_entry, "confirm"))
        show_btn2.place(relx=0.93, rely=0.5, anchor="e")

        # Create Account button
        self.create_btn = tk.Button(form_container, text="Register",
                            font=self.button_font, bg=self.accent_color, fg=self.white,
                            relief="flat", bd=0, pady=10, width=20,
                            command=self.register)
        self.create_btn.pack(pady=(40, 25))  # ✅ Now it’s safe

        links_frame = tk.Frame(form_container, bg=self.white)
        links_frame.pack(fill=tk.X)
        
        tk.Button(links_frame, text="Already registered? Login", 
                 font=self.label_font, bg=self.white, fg=self.accent_color,
                 relief="flat", bd=0, command=self.show_login).pack(side=tk.RIGHT)
   
    def verify_email(self):
        email = self.email_var.get().strip().lower()
        password = self.password_var.get().strip()

        if not email:
            return messagebox.showerror("Error", "Email is required.")
        if not password:
            return messagebox.showerror("Error", "Create Password to verify email.")
        if password != self.confirm_password_var.get().strip():
            return messagebox.showerror("Error", "Passwords do not match.")
        if len(password) < 6:
            return messagebox.showerror("Error", "Password must be at least 6 characters long.")
        if self.verification_sent:
            return messagebox.showinfo("Already Sent", "Verification email already sent. Please check your inbox or spam folder.")

        
        try:
            # Try creating account
            user = auth.create_user_with_email_and_password(email, password)
            auth.send_email_verification(user['idToken'])
            self.verification_sent = True  # ✅ Mark it sent

            messagebox.showinfo("Verification Email Sent", "A verification email has been sent. Please check your inbox.")
            self.root.after(3000, lambda: self.check_verification_status(user['idToken']))

        except Exception as e:
            error_str = str(e)

            if "EMAIL_EXISTS" in error_str:
                messagebox.showinfo("Email Already Registered", "This email is already registered. Please log in.")
            elif "INVALID_EMAIL" in error_str:
                messagebox.showerror("Error", "Invalid email format. Please enter a valid email.")
            elif "WEAK_PASSWORD" in error_str or "Password should be at least 6 characters" in error_str:
                messagebox.showerror("Error", "Password must be at least 6 characters long.")
            else:
                messagebox.showerror("Error", "Something went wrong. Please try again.")

    def check_verification_status(self, id_token):
        try:
            info = auth.get_account_info(id_token)
            if info['users'][0]['emailVerified']:
                self.email_verified = True
                self.verify_btn.pack_forget()
                self.verified_label.pack(side=tk.RIGHT, padx=5)
                messagebox.showinfo("Success", "Email verified successfully! You can now register.")
                return

            # ❗Continue polling otherwise
            self.root.after(3000, lambda: self.check_verification_status(id_token))
        except Exception as e:
            print("Verification polling failed:", str(e))

    def register(self):
        # Valid example
        user_data = {
            "trial_count": 0,
            "subscription": False
}

        company_name = self.company_name_var.get().strip()
        full_name = self.full_name_var.get().strip()

        email = self.email_var.get().strip().lower()
        password = self.password_var.get().strip()
        confirm_password = self.confirm_password_var.get().strip()

        if not company_name:
            return messagebox.showerror("Error", "Company name is required.")
        if not full_name:
            return messagebox.showerror("Error", "User name is required.")
        if not email:
            return messagebox.showerror("Error", "Email is required.")
        if not self.email_verified:
            return messagebox.showerror("Error", "Please verify your email.")
        if not password:
            return messagebox.showerror("Error", "Password is required.")
        if password != confirm_password:
            return messagebox.showerror("Error", "Passwords do not match.")

        try:
            user = auth.sign_in_with_email_and_password(email, password)
            user_data = {
                "company_name": company_name,
                "full_name": full_name,
                "email": email,
                "verified": True,
                "trial_count": 0,  # ✅ initialize trial usage
                "subscription": False,  # ✅ initialize as not subscribed
                "registered_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            }
            db.child("users").child(user['localId']).set(user_data)

            self.log_activity(email, "register", "success", "User registered successfully.")
            messagebox.showinfo("Success", "Registered successfully! You can now log in.")
            self.show_login()

        except Exception as e:
            error_msg = str(e)
            self.log_activity(email, "register", "failed", error_msg)
            messagebox.showerror("Error", "Something went wrong. Please try again.")


    def show_login(self):
        self.clear()
        
        # Form container with subtle shadow effect
        form_container = tk.Frame(self.right_frame, bg=self.white, 
                                 padx=40, pady=40, highlightbackground="#118480",
                                 highlightthickness=2)
        form_container.place(relx=0.5, rely=0.5, anchor="center", width=450)
        
        # Title with professional styling
        title = tk.Label(form_container, text="Login", 
                        font=("Segoe UI", 22, "bold"),  # Smaller size (was 24)
                         bg=self.white, fg="#34495e")   # Changed color to a soft professional dark gray-blue
        title.pack(pady=(0, 25))

        
        # Email field
        self.login_email_var = tk.StringVar()
        email_frame = tk.Frame(form_container, bg=self.white)
        email_frame.pack(fill=tk.X, pady=(0, 15))
        tk.Label(email_frame, text="Email Address", bg=self.white, 
                font=("Segoe UI", 11, "bold")).pack(anchor="w")
        tk.Entry(email_frame, textvariable=self.login_email_var, 
                font=self.label_font, bd=1, relief="solid",
                highlightbackground="#e0e0e0", highlightthickness=1).pack(fill=tk.X, ipady=5, pady=(5,0))
        
        # Password field
        self.login_pass_var = tk.StringVar()
        pass_frame = tk.Frame(form_container, bg=self.white)
        pass_frame.pack(fill=tk.X, pady=(0, 15))
        tk.Label(pass_frame, text="Password", bg=self.white, 
                font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.show_login_pass = False
        login_entry = tk.Entry(pass_frame, textvariable=self.login_pass_var, show="•", 
                    font=self.label_font, bd=1, relief="solid",
                    highlightbackground="#e0e0e0", highlightthickness=1)
        login_entry.pack(fill=tk.X, ipady=5, pady=(5,0))

        show_btn3 = tk.Button(pass_frame, text="👁", bg=self.white, bd=0,
                            command=lambda: self.toggle_password(login_entry, "login"))
        show_btn3.place(relx=0.93, rely=0.5, anchor="e")

        
        # Login button
        tk.Button(form_container, text="Login", 
                 font=self.button_font, bg=self.accent_color, fg=self.white,
                 relief="flat", bd=0, pady=10, width=18,
                 command=self.login).pack(pady=(20, 20))
        
        # Bottom links
        links_frame = tk.Frame(form_container, bg=self.white)
        links_frame.pack(fill=tk.X)
        
        tk.Button(links_frame, text="Forgot Password?", 
                 font=self.label_font, bg=self.white, fg=self.accent_color,
                 relief="flat", bd=0, command=self.show_forgot_password).pack(side=tk.LEFT)
        
        tk.Button(links_frame, text="Create New Account", 
                 font=self.label_font, bg=self.white, fg=self.accent_color,
                 relief="flat", bd=0, command=self.show_welcome).pack(side=tk.RIGHT)

    def login(self):

        email = self.login_email_var.get().strip()
        password = self.login_pass_var.get().strip()

        if not email:
            return messagebox.showerror("Login Failed", "Email is required.")
        if not password:
            return messagebox.showerror("Login Failed", "Password is required.")

        try:
            if os.path.exists("user_session.json"):
                os.remove("user_session.json")

            user = auth.sign_in_with_email_and_password(email, password)
            account_info = auth.get_account_info(user['idToken'])
            user_info = account_info['users'][0]

            if not user_info.get('emailVerified', False):
                return messagebox.showerror("Login Failed", "Please verify your email before logging in.")

            # Save both auth token and user info
            user_id = user['localId']
            user_info_db = db.child("users").child(user_id).get().val()

            session_data = {
                "idToken": user['idToken'],
                "localId": user['localId'],
                "email": email,
                "trial_count": user_info_db.get("trial_count", 0),
                "subscription": user_info_db.get("subscription", False)
            }

            with open("user_session.json", "w") as f:
                json.dump(session_data, f)

            self.root.destroy()
            self.on_success()
            self.root.after(100, lambda: check_for_updates(current_version="1.0"))

        except Exception as e:
            error_msg = str(e)
            if "EMAIL_NOT_FOUND" in error_msg:
                return messagebox.showerror("Login Failed", "This email is not registered. Please sign up first.")
            elif "INVALID_PASSWORD" in error_msg:
                return messagebox.showerror("Login Failed", "Incorrect password. Please try again.")
            elif "INVALID_LOGIN_CREDENTIALS" in error_msg:
                return messagebox.showerror("Login Failed", "Incorrect email or password.")
            else:
                return messagebox.showerror("Login Failed", "Invalid credentials")

    def get_trial_count_from_server(user_id):
        import requests
        url = f"https://seal-827f7-default-rtdb.firebaseio.com/users/{user_id}/trial_count.json"
        try:
            response = requests.get(
                f"https://www.googleapis.com/identitytoolkit/v3/relyingparty/getAccountInfo?key=YOUR_API_KEY",
                params={"idToken": id_token}
            )
            data = response.json()
            if "error" in data:
                if data["error"]["message"] == "USER_NOT_FOUND":
                    print("User not found. Clearing invalid session.")
                    os.remove("user_session.json")  # Or reset session
        except Exception as e:
            print("Verification failed:", e)



    def show_forgot_password(self):
        self.clear()
        
        # Form container with subtle shadow effect
        form_container = tk.Frame(self.right_frame, bg=self.white, 
                                 padx=40, pady=40, highlightbackground="#118480",
                                 highlightthickness=2)
        form_container.place(relx=0.5, rely=0.5, anchor="center", width=400)
        
        # Title with professional styling
        title = tk.Label(form_container, text="Reset Password", 
                        font=("Segoe UI", 22, "bold"),  # Smaller size (was 24)
                         bg=self.white, fg="#34495e") 
        title.pack(pady=(0, 25))
        
        # Email field
        self.reset_email = tk.StringVar()
        email_frame = tk.Frame(form_container, bg=self.white)
        email_frame.pack(fill=tk.X, pady=(0, 15))
        tk.Label(email_frame, text="Email Address", bg=self.white, 
                font=self.label_font, fg=self.text_color).pack(anchor="w")
        tk.Entry(email_frame, textvariable=self.reset_email, 
                font=self.label_font, bd=1, relief="solid",
                highlightbackground="#e0e0e0", highlightthickness=1).pack(fill=tk.X, ipady=5, pady=(5,0))
        
        # Reset button
        tk.Button(form_container, text="Send Reset Link", 
                 font=self.button_font, bg=self.accent_color, fg=self.white,
                 relief="flat", bd=0, pady=10, width=20,
                 command=self.forgot_password).pack(pady=(20, 20))
        
        # Back link
        tk.Button(form_container, text="Back to Login", 
                 font=self.label_font, bg=self.white, fg=self.accent_color,
                 relief="flat", bd=0, command=self.show_login).pack()
    
    def update_password(self, email, new_password):
        try:
            user = auth.sign_in_with_email_and_password(email, self.old_pass_var.get())
            auth.update_password(user['idToken'], new_password)

            # Log the change in Firestore
            fs_db.collection("logs").add({
                "email": email,
                "action": "password_change",
                "status": "success",
                "message": "User changed password",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

            messagebox.showinfo("Success", "Password updated successfully.")
        except Exception as e:
            fs_db.collection("logs").add({
                "email": email,
                "action": "password_change",
                "status": "failed",
                "message": str(e),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            messagebox.showerror("Error", "Password update failed.")

    
    def forgot_password(self):
        email = self.reset_email.get().strip().lower()

        if not email:
            return messagebox.showerror("Error", "Email is required.")

        try:
            # Check if email exists in database
            users = db.child("users").order_by_child("email").equal_to(email).get()
            if not users.each():
                self.log_activity(email, "forgot_password", "failed", "Email not registered.")
                return messagebox.showerror("Error", "This email is not registered.")

            # If found, send reset email
            auth.send_password_reset_email(email)
            self.log_activity(email, "forgot_password", "success", "Reset email sent.")
            messagebox.showinfo("Success", "Password reset link sent. Please check your email.")
            self.show_login()

        except Exception as firebase_err:
            err_str = str(firebase_err)
            if "EMAIL_NOT_FOUND" in err_str:
                messagebox.showerror("Error", "This email is not registered.")
            elif "INVALID_EMAIL" in err_str:
                messagebox.showerror("Error", "Invalid email format.")
            else:
                messagebox.showerror("Error", "Failed to send reset link. Please try again.")


    def log_activity(self, email, action, status, message=""):
        log_id = str(uuid.uuid4())
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_data = {
            "email": email,
            "action": action,
            "status": status,
            "message": message,
            "timestamp": timestamp
        }
        try:
            db.child("logs").child(log_id).set(log_data)
        except Exception as e:
            print("Log failed:", str(e))
            
    # ✅ Add this inside AuthWindow class
    def check_trial_or_subscription(self, user_id):
        """
        Returns (allowed: bool, remaining_trials: int)
        """
        try:
            user_data = db.child("users").child(user_id).get().val()
            if user_data:
                if user_data.get("subscription", False):
                    return True, 0  # Unlimited if subscribed
                trial_count = user_data.get("trial_count", 0)
                remaining = 3 - trial_count
                if remaining > 0:
                    return True, remaining
                else:
                    return False, 0
        except Exception as e:
            print("Trial check failed:", e)
        return False, 0
