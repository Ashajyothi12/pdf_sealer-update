import tkinter as tk
from tkinter import filedialog, messagebox, ttk, colorchooser, Menu
from PIL import Image, ImageTk
import os
import sys
from PIL import ImageDraw, ImageFont
import io
import pyrebase
import json
import tempfile
import datetime
Image.MAX_IMAGE_PIXELS = None
import tkinter.font as tkFont
from auth_window import AuthWindow
from datetime import datetime, date, timedelta
from firebase_config import firebase_config
import os
import sys
import tempfile
import requests
import subprocess
import threading
import shutil
import time
import uuid
import zipfile
import io
from tkinter import messagebox
import uuid
import requests
import webbrowser
import firebase_admin
from firebase_admin import credentials, functions
import firebase_admin
from firebase_admin import credentials
from firebase_admin import functions
import webbrowser
import paypalrestsdk
paypalrestsdk.configure({
    "mode": "sandbox",  # Change to "live" for production
    "client_id": "AVy93p4fkA-SXlpFe79wu9LsbTtF0Bl26W39BdIbH_X1eb8EeW8lufZT5vFbgYD2BrWhoXdm2uJnUohh",
    "client_secret": "ECp4OhOtF7Wb4My3I1lNsTP7JBydURdIAAUVA9xMTOQH4MG7gGMyTwgaCLpEiGVbPYZrGakghJswB4Gx"
})

firebase = pyrebase.initialize_app(firebase_config)
db = firebase.database()

# Where you load session data
session_path = "user_session.json"
if os.path.exists(session_path):
    try:
        with open(session_path, "r") as f:
            session_data = json.load(f)
    except json.JSONDecodeError:
        print("⚠️ Corrupted session file detected. Resetting session data.")
        session_data = {"trial_count": 0, "user_id": str(uuid.uuid4())}
        with open(session_path, "w") as f:
            json.dump(session_data, f)
else:
    session_data = {"trial_count": 0, "user_id": str(uuid.uuid4())}
    with open(session_path, "w") as f:
        json.dump(session_data, f)

trial_count = session_data.get("trial_count", 0)
subscription = session_data.get("subscription", False)

def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    
    path = os.path.join(base_path, relative_path)
    
    # Handle case where file is in a subdirectory
    if not os.path.exists(path):
        # Try direct path (for development)
        path = os.path.abspath(relative_path)
    
    return path
def fetch_trial_count_from_server(user_id):
        import requests
        url = f"https://seal-827f7-default-rtdb.firebaseio.com/users/{user_id}/trial_count.json"
        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                return int(data) if data is not None else 0
            else:
                print("Failed to fetch trial count:", response.text)
                return 0
        except Exception as e:
            print("Error fetching trial count:", e)
            return 0
        
CURRENT_VERSION = "1.0" 
class ProfessionalSealApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Professional PDF Seal Tool")
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        if not self.check_updates_before_start():
            return
        
        # === Center the window ===
        window_width = 1000
        window_height = 700
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = int((screen_width - window_width) / 2)
        y = int((screen_height - window_height) / 2)
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.trial_incremented = False
        self.latest_version = CURRENT_VERSION
        self.update_available = False
        
        # Check for updates after login
        self.root.after(1000, self.check_for_updates_on_startup)
        self.subscription = False
        self.trial_count = 0
        self.trial_incremented = False
        self.trial_display_label = None
        self.trial_count_label = None
        self.trial_enabled = False 
        self.subscription = self.check_subscription_status()
        if not self.subscription and self.trial_count >= 3:
            self.show_subscription_plans()
            messagebox.showwarning("Access Denied", 
                                "You have used all your free trials.\n"
                                "Please subscribe to continue using the app.")

        # ✅ Load session and fetch latest trial count
        try:
            with open("user_session.json", "r") as f:
                session_data = json.load(f)
                user_id = session_data.get("localId") or session_data.get("user_id")
                self.subscription = session_data.get("subscription", False)
                # 🔁 Check if expired
                if not self.check_subscription_expiry(user_id):
                    self.subscription = False
                
                if user_id:
                    self.trial_count = fetch_trial_count_from_server(user_id)
        except Exception as e:
            print("Session load or fetch failed:", e)
            self.trial_count = 0
        
        self.check_existing_session()
        self.load_trial_info()
        self.free_trial_enabled = False
        
        self.signature_text_color = "black"
        self.check_for_updates_on_startup()
        self.schedule_update_check()
        self.signature_path = tk.StringVar()  # ✅ Required for signature input
        self.selected_seal = tk.StringVar()
        self.seal_image_path = tk.StringVar()
        self.add_date_flag = tk.BooleanVar()
        
        self.pdf_path = None
        self.seal_path = None
        self.folder_path = None
        self.SEALS = ["AZ.png", "CA.png", "IL.png", "MA.png", "MO.png", "FL.jpg"]
        self.seal_positions = {}
        self.seal_sizes = {}
        self.default_position = [100, 100]
        self.default_size = [100, 100]
        self.current_page = 0
        self.doc = None
        self.zoom_level = 1.0
        self.app_alive = True
        self.seal_img = None
        self.dragging = False
        self.drag_offset = (0, 0)
        self.seal_canvas_id = None
        self.selected_pdf_paths = []
        #self.subscription = False  # assume no subscription by default
        #self.trial_count = self.load_trial_count()
        # ✅ Display trial count in UI
        self.trial_count_label = tk.Label(self.root, text=f"Trial Used: {self.trial_count}/3",
                                          font=("Segoe UI", 10, "bold"), fg="red", bg="white")
        self.trial_count_label.place(x=20, y=20)  # adjust position as needed
        self.subscription_prompt_shown = False
        self.create_menu()
        self.create_interface()
        self.after_login_setup()
        # After determining trial/subscription status
        if not self.subscription:
            self.disable_folder_button()
        else:
            self.enable_folder_button()
        self.schedule_subscription_check()
        self.subscription_status_label = tk.Label(
        self.root,
        text="Subscription Active ✅",
        font=("Segoe UI", 10, "bold"),
        fg="green",
        bg="white"
        )
        if self.subscription:
            self.subscription_status_label.place(relx=1.0, x=-10, y=10, anchor="ne")  # top-right corner
    def on_close(self):
        self.app_alive = False
        if hasattr(self, 'subscription_job'):
            self.root.after_cancel(self.subscription_job)
        self.root.destroy()
    
    def schedule_update_check(self):
        """Check for updates every 24 hours"""
        self.check_for_updates()
        self.root.after(86400000, self.schedule_update_check)  # 24 hours in milliseconds
    def check_for_updates(self):
        """Check for updates without blocking the UI"""
        try:
            threading.Thread(target=self._check_updates_background, daemon=True).start()
        except Exception as e:
            print(f"Update check failed: {e}")
    def _check_updates_background(self):
        """Background thread to check for updates"""
        try:
            update_data = db.child("app_versions").child("latest").get().val()
            if update_data:
                self.latest_version = update_data.get("version", CURRENT_VERSION)
                if self.latest_version > CURRENT_VERSION:
                    self.update_available = True
                    self.root.after(0, self.show_update_notification)
        except Exception as e:
            print(f"Background update check failed: {e}")
    def download_with_fallback(self):
        """Try multiple download sources if one fails"""
        # Primary download URL from Firebase
        update_data = db.child("app_versions").child("latest").get().val()
        primary_url = update_data.get("url", "") if update_data else ""
        
        # Fallback URLs (you could store these in Firebase as well)
        fallback_urls = [
            "https://github.com/yourusername/yourrepo/releases/latest/download/yourapp.exe",
            "https://your-alternate-host.com/updates/yourapp.exe"
        ]
        
        # Try primary URL first, then fallbacks
        all_urls = [primary_url] + fallback_urls
        
        for url in all_urls:
            if not url:
                continue
                
            try:
                # Try to download from this URL
                if self.try_download_from_url(url):
                    return True
            except Exception as e:
                print(f"Download from {url} failed: {e}")
                continue
        
        # All URLs failed
        messagebox.showerror("Download Failed", 
                            "Could not download the update from any source.\n" +
                            "Please check your internet connection and try again later.")
        return False
    def try_download_from_url(self, url):
        """Try to download from a specific URL"""
        # Create temp directory for download
        temp_dir = tempfile.mkdtemp()
        temp_exe = os.path.join(temp_dir, f"update_{uuid.uuid4().hex}.exe")
        
        # Handle Google Drive URL specifically
        if "drive.google.com" in url:
            # Extract file ID from the URL
            file_id = None
            if "id=" in url:
                file_id = url.split("id=")[1].split("&")[0]
            elif "/file/d/" in url:
                file_id = url.split("/file/d/")[1].split("/")[0]
            
            if file_id:
                # Use the direct download URL format for Google Drive
                url = f"https://docs.google.com/uc?export=download&id={file_id}"
        
        # Create session
        session = requests.Session()
        
        # Initial request
        response = session.get(url, stream=True)
        
        # Check if Google Drive requires confirmation for large files
        if "Confirming" in response.text or "Virus scan warning" in response.text:
            # Extract confirmation token
            import re
            match = re.search(r'confirm=([^&]+)', response.text)
            if match:
                confirm_token = match.group(1)
                # Make the request again with confirmation token
                url = f"{url}&confirm={confirm_token}"
                response = session.get(url, stream=True)
        
        # Check if we got a valid response
        if response.status_code != 200:
            raise Exception(f"Server returned status code: {response.status_code}")
        
        # Download the file
        with open(temp_exe, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        # Verify the downloaded file is not empty
        if os.path.getsize(temp_exe) == 0:
            raise Exception("Downloaded file is empty")
        
        # Get current executable info
        current_exe = sys.executable
        
        # Proceed with update
        self.replace_and_restart(current_exe, temp_exe)
        
        return True
    # Add these methods to your ProfessionalSealApp class
    def download_update(self, popup=None):
        """Download and automatically install the update"""
        try:
            if popup and popup.winfo_exists():
                popup.destroy()
                
            # Get update data
            update_data = db.child("app_versions").child("latest").get().val()
            if not update_data:
                messagebox.showerror("Error", "No update information available")
                return
                
            download_url = update_data.get("url", "")
            if not download_url:
                messagebox.showerror("Error", "Download URL not available")
                return
            
            # Get current executable info
            current_exe = sys.executable
            if not getattr(sys, 'frozen', False):
                messagebox.showinfo("Update", "Please download the update from your browser.")
                webbrowser.open(download_url)
                return
                    
            # Create temp directory for download
            temp_dir = tempfile.mkdtemp(prefix="pdf_sealer_update_")
            print(f"Created temp directory: {temp_dir}")
            
            # Determine filename from URL
            filename = os.path.basename(download_url.split("?")[0])  # Remove query params
            temp_file = os.path.join(temp_dir, filename)
            
            # Show downloading progress
            progress_win = tk.Toplevel(self.root)
            progress_win.title("Downloading Update")
            progress_win.geometry("400x150")
            progress_win.resizable(False, False)
            
            progress_label = tk.Label(progress_win, text="Downloading update...", font=("Segoe UI", 11))
            progress_label.pack(pady=10)
            
            progress_var = tk.DoubleVar()
            progress_bar = ttk.Progressbar(progress_win, variable=progress_var, maximum=100)
            progress_bar.pack(fill=tk.X, padx=20, pady=10)
            
            cancel_btn = tk.Button(progress_win, text="Cancel", command=progress_win.destroy)
            cancel_btn.pack(pady=5)
            progress_win.grab_set()
            
            def download_with_progress():
                try:
                    session = requests.Session()
                    
                    # Handle Google Drive URLs
                    if "drive.google.com" in download_url:
                        # Extract file ID
                        file_id = None
                        if "id=" in download_url:
                            file_id = download_url.split("id=")[1].split("&")[0]
                        elif "/file/d/" in download_url:
                            file_id = download_url.split("/file/d/")[1].split("/")[0]
                        
                        if file_id:
                            # Use direct download URL
                            download_url = f"https://docs.google.com/uc?export=download&id={file_id}"
                    
                    # Start download
                    response = session.get(download_url, stream=True)
                    response.raise_for_status()
                    
                    total_size = int(response.headers.get('content-length', 0))
                    downloaded = 0
                    
                    with open(temp_file, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            if chunk:
                                f.write(chunk)
                                downloaded += len(chunk)
                                progress = (downloaded / total_size) * 100 if total_size > 0 else 100
                                progress_var.set(progress)
                                progress_win.update()
                    
                    # Verify download
                    if total_size > 0 and downloaded != total_size:
                        raise Exception("Incomplete download")
                    
                    if not os.path.exists(temp_file) or os.path.getsize(temp_file) == 0:
                        raise Exception("Downloaded file is invalid or empty")
                    
                    # Close progress window
                    progress_win.destroy()
                    
                    # Handle different file types
                    if temp_file.lower().endswith('.zip'):
                        # Extract ZIP file
                        extract_dir = tempfile.mkdtemp(prefix="pdf_sealer_extract_")
                        print(f"Created extract directory: {extract_dir}")
                        
                        with zipfile.ZipFile(temp_file, 'r') as zip_ref:
                            zip_ref.extractall(extract_dir)
                        
                        # Find the main executable in the extracted files
                        exe_files = []
                        for root, dirs, files in os.walk(extract_dir):
                            for file in files:
                                if file.lower().endswith('.exe'):
                                    exe_files.append(os.path.join(root, file))
                        
                        if not exe_files:
                            raise Exception("No executable found in update package")
                        
                        # Use the first executable found
                        new_exe = exe_files[0]
                        print(f"Found executable: {new_exe}")
                        
                        # Replace current executable
                        self.replace_executable(current_exe, new_exe)
                        
                    elif temp_file.lower().endswith('.exe'):
                        # Direct EXE download
                        print(f"Direct EXE download: {temp_file}")
                        self.replace_executable(current_exe, temp_file)
                    
                    else:
                        raise Exception("Unsupported file format")
                    
                except Exception as e:
                    progress_win.destroy()
                    messagebox.showerror("Download Failed", f"Failed to download update: {str(e)}")
                    # Clean up temp files
                    try:
                        shutil.rmtree(temp_dir, ignore_errors=True)
                    except:
                        pass
            
            # Start download in a separate thread
            threading.Thread(target=download_with_progress, daemon=True).start()
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start update: {str(e)}")
            if popup and popup.winfo_exists():
                popup.destroy()
    def replace_executable(self, current_exe, new_exe):
        """Replace the current executable with the new version"""
        try:
            # Get directory of current executable
            app_dir = os.path.dirname(current_exe)
            
            # Create a temporary batch script to handle the replacement
            if sys.platform == 'win32':
                # Windows version
                script_path = os.path.join(os.path.dirname(new_exe), "update_script.bat")
                with open(script_path, 'w') as f:
                    f.write(f"""@echo off
    echo Updating application...
    timeout /t 3 /nobreak >nul
    :: Backup user session file if it exists
    if exist "{app_dir}\\user_session.json" (
        copy "{app_dir}\\user_session.json" "{os.path.dirname(new_exe)}\\user_session.json"
    )
    :: Replace the executable
    move /Y "{new_exe}" "{current_exe}" >nul
    :: Copy any other files from update directory
    xcopy "{os.path.dirname(new_exe)}\\*" "{app_dir}\\" /E /H /C /I /Y >nul
    :: Restore user session file
    if exist "{os.path.dirname(new_exe)}\\user_session.json" (
        copy /Y "{os.path.dirname(new_exe)}\\user_session.json" "{app_dir}\\user_session.json"
    )
    :: Start the new version
    start "" "{current_exe}"
    :: Clean up after a delay
    timeout /t 5 /nobreak >nul
    rmdir /S /Q "{os.path.dirname(new_exe)}" >nul
    :: Delete this script
    del "%~f0"
    """)
                # Execute the batch script
                subprocess.Popen([script_path], creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            else:
                # Unix-like systems
                script_path = os.path.join(os.path.dirname(new_exe), "update_script.sh")
                with open(script_path, 'w') as f:
                    f.write(f"""#!/bin/bash
    sleep 3
    # Backup user session file
    if [ -f "{app_dir}/user_session.json" ]; then
        cp "{app_dir}/user_session.json" "{os.path.dirname(new_exe)}/user_session.json"
    fi
    # Replace the executable
    cp -f "{new_exe}" "{current_exe}"
    chmod +x "{current_exe}"
    # Copy any other files
    if [ -d "{os.path.dirname(new_exe)}" ]; then
        cp -r "{os.path.dirname(new_exe)}"* "{app_dir}/"
    fi
    # Restore user session file
    if [ -f "{os.path.dirname(new_exe)}/user_session.json" ]; then
        cp -f "{os.path.dirname(new_exe)}/user_session.json" "{app_dir}/user_session.json"
    fi
    # Start new version
    "{current_exe}" &
    # Clean up after delay
    sleep 5
    rm -rf "{os.path.dirname(new_exe)}"
    # Delete this script
    rm -- "$0"
    """)
                os.chmod(script_path, 0o755)
                subprocess.Popen([script_path], start_new_session=True)
            
            # Exit current application
            self.safe_exit()
            
        except Exception as e:
            messagebox.showerror("Update Failed", f"Failed to install update: {str(e)}")
            # Clean up temp files
            try:
                shutil.rmtree(os.path.dirname(new_exe), ignore_errors=True)
            except:
                pass
    def create_update_script(self, current_exe, new_exe, extract_dir):
        """Create a script to replace the application files and restart"""
        try:
            # Get the directory of the current executable
            app_dir = os.path.dirname(current_exe)
            
            # For Windows, we need to handle the case where the exe is in use
            if sys.platform == 'win32':
                # Create a batch script that will wait for this process to exit
                # then replace the exe and restart
                script_path = os.path.join(extract_dir, "update_script.bat")
                with open(script_path, 'w') as f:
                    f.write(f"""@echo off
    echo Updating application...
    timeout /t 3 /nobreak >nul
    :: Copy all files from the update directory to the application directory
    xcopy "{extract_dir}\\*" "{app_dir}\\" /E /H /C /I /Y
    :: Start the updated application
    start "" "{current_exe}"
    :: Clean up temporary files
    timeout /t 2 /nobreak >nul
    rmdir /S /Q "{extract_dir}"
    :: Delete this script
    del "%~f0"
    """)
                # Start the batch script
                subprocess.Popen([script_path], creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            else:
                # For Unix-like systems
                script_path = os.path.join(extract_dir, "update_script.sh")
                with open(script_path, 'w') as f:
                    f.write(f"""#!/bin/bash
    echo "Updating application..."
    sleep 3
    # Copy all files from the update directory to the application directory
    cp -r "{extract_dir}/"* "{app_dir}/"
    # Make the executable file executable
    chmod +x "{current_exe}"
    # Start the updated application
    "{current_exe}" &
    # Clean up temporary files
    sleep 2
    rm -rf "{extract_dir}"
    # Delete this script
    rm -- "$0"
    """)
                os.chmod(script_path, 0o755)
                subprocess.Popen([script_path], start_new_session=True)
                
        except Exception as e:
            print(f"Failed to create update script: {e}")
            messagebox.showerror("Update Error", f"Failed to create update script: {str(e)}")
    def replace_and_restart(self, current_exe, new_exe):
        """Replace current executable with new one and restart"""
        try:
            # For Windows, we need to handle the case where the exe is in use
            if sys.platform == 'win32':
                # Create a batch script that will wait for this process to exit
                # then replace the exe and restart
                script_path = os.path.join(os.path.dirname(new_exe), "update_script.bat")
                with open(script_path, 'w') as f:
                    f.write(f"""@echo off
    echo Waiting for application to close...
    timeout /t 3 /nobreak >nul
    echo Replacing executable...
    move /Y "{new_exe}" "{current_exe}" >nul
    echo Starting new version...
    start "" "{current_exe}"
    echo Cleaning up...
    timeout /t 2 /nobreak >nul
    rmdir /s /q "{os.path.dirname(new_exe)}" >nul
    del "%~f0"
    """)
                # Start the batch script
                subprocess.Popen([script_path], creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            else:
                # For Unix-like systems
                script_path = os.path.join(os.path.dirname(new_exe), "update_script.sh")
                with open(script_path, 'w') as f:
                    f.write(f"""#!/bin/bash
    sleep 3
    mv -f "{new_exe}" "{current_exe}"
    chmod +x "{current_exe}"
    "{current_exe}" &
    rm -rf "{os.path.dirname(new_exe)}"
    rm -- "$0"
    """)
                os.chmod(script_path, 0o755)
                subprocess.Popen([script_path], start_new_session=True)
            
            # Exit current application
            self.safe_exit()
            
        except Exception as e:
            messagebox.showerror("Update Failed", f"Failed to install update: {str(e)}")
            # Clean up temp files
            try:
                shutil.rmtree(os.path.dirname(new_exe), ignore_errors=True)
            except:
                pass

    def safe_exit(self):
        """Clean exit of the application"""
        try:
            self.app_alive = False
            if hasattr(self, 'subscription_job'):
                self.root.after_cancel(self.subscription_job)
            self.root.quit()
            self.root.destroy()
        except Exception as e:
            print(f"Error during exit: {e}")
        finally:
            sys.exit(0)
    def handle_mandatory_update(self, update_data):
        """Handle a mandatory update by downloading and installing it"""
        try:
            # Create a progress window
            progress_win = tk.Toplevel(self.root)
            progress_win.title("Mandatory Update")
            progress_win.geometry("400x150")
            progress_win.resizable(False, False)
            progress_win.grab_set()
            progress_label = tk.Label(progress_win, text="Downloading mandatory update...", font=("Segoe UI", 11))
            progress_label.pack(pady=10)
            progress_var = tk.DoubleVar()
            progress_bar = ttk.Progressbar(progress_win, variable=progress_var, maximum=100)
            progress_bar.pack(fill=tk.X, padx=20, pady=10)
            # Get the download URL
            download_url = update_data.get("url", "")
            if not download_url:
                messagebox.showerror("Error", "Download URL not available")
                progress_win.destroy()
                return
            # Get current executable info
            current_exe = sys.executable
            if not getattr(sys, 'frozen', False):
                messagebox.showinfo("Update", "Please download the update from your browser.")
                webbrowser.open(download_url)
                progress_win.destroy()
                return
            # Create temp directory for download
            temp_dir = tempfile.mkdtemp()
            temp_exe = os.path.join(temp_dir, f"update_{uuid.uuid4().hex}.exe")
            # Download the file
            response = requests.get(download_url, stream=True)
            response.raise_for_status()
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            with open(temp_exe, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        progress = (downloaded / total_size) * 100 if total_size > 0 else 100
                        progress_var.set(progress)
                        progress_win.update()
            # Verify download completed
            if total_size > 0 and downloaded != total_size:
                raise Exception("Incomplete download")
            # Close progress window and proceed with update
            progress_win.destroy()
            self.replace_and_restart(current_exe, temp_exe)
        except Exception as e:
            # Show error and clean up
            if 'progress_win' in locals() and progress_win.winfo_exists():
                progress_win.destroy()
            messagebox.showerror("Download Failed", f"Failed to download update: {e}")
            if 'temp_dir' in locals() and os.path.exists(temp_dir):
                shutil.rmtree(temp_dir, ignore_errors=True)
    def check_updates_before_start(self):
        """Check for updates before showing main interface"""
        try:
            update_data = db.child("app_versions").child("latest").get().val()
            if update_data:
                latest_version = update_data.get("version", CURRENT_VERSION)
                if latest_version > CURRENT_VERSION:
                    if update_data.get("mandatory"):
                        messagebox.showwarning(
                            "Update Required",
                            "A mandatory update is available. The app will now close to download it.",
                            parent=self.root
                        )
                        self.handle_mandatory_update(update_data)
                        return False
        except Exception as e:
            print("Update check failed:", e)
        return True
    def check_for_updates_on_startup(self):
        """Check for updates after the app initializes"""
        try:
            update_data = db.child("app_versions").child("latest").get().val()
            if update_data:
                self.latest_version = update_data.get("version", CURRENT_VERSION)
                if self.latest_version > CURRENT_VERSION:
                    self.update_available = True
                    # If update is mandatory, we already handled it in check_updates_before_start
                    if not update_data.get("mandatory"):
                        self.show_update_popup()
        except Exception as e:
            print("Update check failed:", e)
    def log_debug(message):
        """Log debug messages to a file"""
        try:
            with open("debug_log.txt", "a") as f:
                f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {message}\n")
        except:
            pass
    def show_update_notification(self):
        """Show update notification in the UI"""
        if not self.update_available:
            return
            
        # Create a small notification button in the corner
        self.update_btn = tk.Button(
            self.root, 
            text="⬇ Update Available", 
            command=self.show_update_popup,
            bg="#4CAF50",
            fg="white",
            font=("Segoe UI", 9, "bold")
        )
        self.update_btn.place(relx=1.0, x=-10, y=40, anchor="ne")
    def show_update_popup(self):
        """Show update notification popup"""
        if not self.update_available:
            return
            
        popup = tk.Toplevel(self.root)
        popup.title("Update Available")
        popup.geometry("500x300")
        popup.resizable(False, False)
        popup.configure(bg="#f8f9fa")
        
        # Center the popup
        popup.update_idletasks()
        w = popup.winfo_screenwidth()
        h = popup.winfo_screenheight()
        x = (w - 500) // 2
        y = (h - 300) // 2
        popup.geometry(f"+{x}+{y}")
        
        # Content
        tk.Label(popup, 
                text=f"Version {self.latest_version} is available!",
                font=("Segoe UI", 16, "bold"),
                bg="#f8f9fa").pack(pady=20)
                
        tk.Label(popup, 
                text=f"Current version: {CURRENT_VERSION}",
                font=("Segoe UI", 12),
                bg="#f8f9fa").pack()
                
        tk.Label(popup, 
                text="Would you like to update now?",
                font=("Segoe UI", 12),
                bg="#f8f9fa").pack(pady=10)
        
        # Buttons
        btn_frame = tk.Frame(popup, bg="#f8f9fa")
        btn_frame.pack(pady=20)
        
        update_data = db.child("app_versions").child("latest").get().val()
        download_url = update_data.get("url", "") if update_data else ""
        
        # Debug information
        print(f"Update URL: {download_url}")
        
        tk.Button(btn_frame, text="Update Now", 
                command=lambda: self.download_update(popup),
                bg="#28a745", fg="white",
                font=("Segoe UI", 12)).pack(side=tk.LEFT, padx=10)
                
        # Add manual download button
        tk.Button(btn_frame, text="Download in Browser",
                command=lambda: webbrowser.open(download_url) if download_url else None,
                bg="#17a2b8", fg="white",
                font=("Segoe UI", 12)).pack(side=tk.LEFT, padx=10)
                
        tk.Button(btn_frame, text="Remind Me Later",
                command=popup.destroy,
                bg="#6c757d", fg="white",
                font=("Segoe UI", 12)).pack(side=tk.LEFT, padx=10)
        
        popup.grab_set()

    def enable_folder_button(self):
        try:
            if hasattr(self, 'folder_button'):
                self.folder_button.config(state="normal")
                print("✅ Folder button enabled.")
        except Exception as e:
            print("❌ Could not enable folder button:", e)
    def disable_folder_button(self):
        try:
            if hasattr(self, 'folder_button'):
                self.folder_button.config(state="disabled")
                print("🚫 Folder button disabled.")
        except Exception as e:
            print("❌ Could not disable folder button:", e)

    def schedule_subscription_check(self):
        def check_and_update():
            if not self.app_alive:
                return
            try:
                latest_status = self.check_subscription_status()
                if latest_status != self.subscription:
                    self.subscription = latest_status
                self.update_subscription_badge()
            except Exception as e:
                print("Subscription check error:", e)
            # Save job id so we can cancel it later
            if self.app_alive:
                self.subscription_job = self.root.after(100, check_and_update)
        # Start the loop
        self.subscription_job = self.root.after(10, check_and_update)

    def refresh_subscription_status(self):
        try:
            with open("user_session.json", "r") as f:
                session_data = json.load(f)
            user_id = session_data.get("localId") or session_data.get("user_id")
            if not user_id:
                return
            import requests
            url = f"https://seal-827f7-default-rtdb.firebaseio.com/users/{user_id}/subscription.json"
            response = requests.get(url)
            if response.status_code == 200:
                subscription_status = response.json()
                self.subscription = subscription_status is True
                self.update_trial_label()
        except Exception as e:
            print("Subscription status refresh failed:", e)
    def back_to_plans(self, confirm_win):
        try:
            confirm_win.destroy()
            self.show_subscription_plans()
        except Exception as e:
            print("Error going back to plans:", e)

    def show_subscription_status(self):
        try:
            with open("user_session.json", "r") as f:
                session_data = json.load(f)
            sub_status = "Active" if self.subscription else "Inactive"
            trial_info = f"{self.trial_count}/3"
            expiry_str = session_data.get("subscription_expiry")
            if expiry_str and self.subscription:
                expiry_date = datetime.strptime(expiry_str, "%Y-%m-%d %H:%M:%S")
                days_left = (expiry_date - datetime.now()).days
                expiry_line = f"Expiry Date: {expiry_str}"
                days_info = f"{days_left} days remaining"
            else:
                expiry_line = "No active subscription or expiry date."
                days_info = ""
            # === Create styled window ===
            status_win = tk.Toplevel(self.root)
            status_win.title("Subscription Status")
            status_win.geometry("400x250")
            status_win.configure(bg="white")
            status_win.resizable(False, False)
            # Center the window
            status_win.update_idletasks()
            w = status_win.winfo_screenwidth()
            h = status_win.winfo_screenheight()
            x = (w - 400) // 2
            y = (h - 250) // 2
            status_win.geometry(f"+{x}+{y}")
            status_win.grab_set()
            # === Content ===
            container = tk.Frame(status_win, bg="white", pady=30, padx=30)
            container.pack(expand=True)
            # Bold subscription status
            tk.Label(container, text=f"Subscription: {sub_status}",
                    font=("Segoe UI", 14, "bold"),
                    fg="#28a745" if sub_status == "Active" else "red",
                    bg="white").pack(pady=(0, 10))
            # Centered info
            tk.Label(container, text=f"Trial Used: {trial_info}",
                    font=("Segoe UI", 11),
                    bg="white").pack(pady=(5, 5))
            tk.Label(container, text=expiry_line,
                    font=("Segoe UI", 11),
                    bg="white").pack(pady=2)
            if days_info:
                tk.Label(container, text=days_info,
                        font=("Segoe UI", 11),
                        bg="white").pack(pady=2)
            # Close button
            tk.Button(container, text="Close", command=status_win.destroy,
                    font=("Segoe UI", 10), bg="#007bff", fg="white", width=12).pack(pady=(20, 5))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load subscription data.")
    def update_folder_button_state(self):
        try:
            with open("user_session.json", "r") as f:
                session = json.load(f)
            subscribed = session.get("subscription", False)
            folder_button = self.root.nametowidget(".!frame.!frame.folder_button")
            if subscribed:
                folder_button.config(state="normal")
                print("✅ Folder button enabled (subscribed user).")
            else:
                folder_button.config(state="disabled")
                print("🚫 Folder button disabled (trial mode).")
        except Exception as e:
            print("❌ Error updating folder button:", e)
    def restart_app(self):
        """Restarts the current Python script."""
        try:
            python = sys.executable
            os.execl(python, python, *sys.argv)
        except Exception as e:
            print("App restart failed:", e)
            
    def check_trial_or_subscription(self, user_id):
        try:
            import requests
            url = f"https://seal-827f7-default-rtdb.firebaseio.com/users/{user_id}.json"
            response = requests.get(url)
            if response.status_code == 200:
                user_data = response.json()
                subscription = user_data.get("subscription", False)
                trial_count = user_data.get("trial_count", 0)
                if subscription:
                    return True, "Subscribed"
                elif trial_count < 3:
                    return True, "Trial Available"
                else:
                    return False, "Trial Expired"
            else:
                print("Failed to fetch user data:", response.text)
                return False, "Network Error"
        except Exception as e:
            print("Error checking subscription:", e)
            return False, "Error"
    def after_login_setup(self):
        # ❗ Prevent duplicate subscription windows
        if self.subscription_prompt_shown:
            return
        # ❗ Set flag early to block double execution
        self.subscription_prompt_shown = True
        if not self.check_subscription_status() and self.trial_count >= 3:
            self.show_subscription_plans()
        else:
            # Reset if subscription is valid or trial is not yet over
            self.subscription_prompt_shown = False
        # After determining trial/subscription status
        if not self.subscription:
            self.disable_folder_button()
        else:
            self.enable_folder_button()
    def show_user_details(self):
        """Show comprehensive user details in a professionally formatted window"""
        try:
            with open("user_session.json", "r") as f:
                session_data = json.load(f)
        except Exception as e:
            messagebox.showerror("Error", f"Could not load user data")
            return
        user_id = session_data.get("localId") or session_data.get("user_id")
        
        # === Default values ===
        company_name = "Not available"
        account_created = "Not available"
        plan_name = "Unknown"
        start_date = "Unknown"
        payment_method = "Unknown"
        expiry_date = "Unknown"
        # === Fetch live details from Firebase ===
        try:
            user_data = db.child("users").child(user_id).get().val()
            if user_data:
                company_name = user_data.get("company_name", "")
                full_name = user_data.get("full_name", "")
                company_name = company_name or "Not available"
                full_name = full_name or "Not available"
                account_created = user_data.get("registered_at", "Not available")
                plan_name = user_data.get("subscription_plan", "Unknown")
                start_date = user_data.get("subscription_start", "Unknown")
                payment_method = user_data.get("payment_method", "Unknown")
                expiry_date = user_data.get("subscription_expiry", "Unknown")
        except Exception as e:
            print("Error fetching user details from Firebase:", e)
        # === Create window ===
        details_win = tk.Toplevel(self.root)
        details_win.title("👤 Profile Details")
        details_win.geometry("520x650")  # Slightly larger for better spacing
        details_win.resizable(False, False)
        # === Center the window ===
        details_win.update_idletasks()
        w = details_win.winfo_screenwidth()
        h = details_win.winfo_screenheight()
        x = (w - 520) // 2
        y = (h - 650) // 2
        details_win.geometry(f"+{x}+{y}")
        # Main container with better padding
        container = tk.Frame(details_win, bg="#f8f9fa", padx=25, pady=22)
        container.pack(fill=tk.BOTH, expand=True)
        # === Header ===
        header_frame = tk.Frame(container, bg="#f8f9fa")
        header_frame.pack(pady=(0, 0))
        # 👤 Icon centered without background box
        tk.Label(header_frame, text="👤", 
                font=("Segoe UI", 35, "bold"), 
                fg="#2c3e50",
                bg="#f8f9fa").pack()
        # Full name below icon (also transparent)
        tk.Label(header_frame, text=full_name, 
                font=("Segoe UI", 17, "bold"), 
                fg="#0c71d5",
                bg="#f8f9fa").pack()
                # === Account Info ===
        user_frame = tk.LabelFrame(container, text="  Account Information  ", 
                                font=("Segoe UI", 11, "bold"),
                                bg="#ffffff", bd=1, relief="solid", 
                                padx=10, pady=10)
        user_frame.pack(fill=tk.X, pady=(0, 20))
        # Configure grid for aligned labels and values
        user_frame.grid_columnconfigure(1, weight=1)
        
        details = [
            ("Company Name:", company_name),  # ← changed label
            ("Email Address:", session_data.get("email", "Not available")),
            ("User ID:", user_id),
            ("Account Created:", account_created)
        ]
        for i, (label, value) in enumerate(details):
            tk.Label(user_frame, text=label, font=("Segoe UI", 10, "bold"), 
                    bg="#ffffff", anchor="w", fg="#495057").grid(row=i, column=0, sticky="w", pady=3)
            tk.Label(user_frame, text=value, font=("Segoe UI", 10), 
                    bg="#ffffff", anchor="w", fg="#212529").grid(row=i, column=1, sticky="w", pady=3)
        # === Subscription Details ===
        sub_frame = tk.LabelFrame(container, text="  Subscription Details  ",
                                font=("Segoe UI", 11, "bold"),
                                bg="#ffffff", bd=1, relief="solid",
                                padx=10, pady=10)
        sub_frame.pack(fill=tk.X, pady=(0, 20))
        sub_frame.grid_columnconfigure(1, weight=1)
        if self.subscription:
            try:
                expiry_date_obj = datetime.strptime(expiry_date, "%Y-%m-%d %H:%M:%S")
                days_left = (expiry_date_obj - datetime.now()).days
                status = f"Active ({days_left} days remaining)" if days_left > 0 else "Expired"
                status_emoji = "✅" if days_left > 0 else "❌"
                sub_details = [
                    ("Status:", f"{status_emoji} {status}"),
                    ("Plan:", f"📋 {plan_name.capitalize()}"),
                    ("Start Date:", f"📅 {start_date}"),
                    ("Expiry Date:", f"⏳ {expiry_date}"),
                    ("Payment Method:", f"💳 {payment_method.capitalize()}")
                ]
            except Exception as e:
                sub_details = [("Status:", "❌ Error loading subscription details")]
        else:
            sub_details = [("Status:", "❌ No active subscription")]
        for i, (label, value) in enumerate(sub_details):
            tk.Label(sub_frame, text=label, font=("Segoe UI", 10, "bold"), 
                    bg="#ffffff", anchor="w", fg="#495057").grid(row=i, column=0, sticky="w", pady=3)
            tk.Label(sub_frame, text=value, font=("Segoe UI", 10), 
                    bg="#ffffff", anchor="w", fg="#212529").grid(row=i, column=1, sticky="w", pady=3)
        # === Usage Statistics ===
        usage_frame = tk.LabelFrame(container, text="  Usage Statistics  ",
                                font=("Segoe UI", 11, "bold"),
                                bg="#ffffff", bd=1, relief="solid",
                                padx=10, pady=10)
        usage_frame.pack(fill=tk.X, pady=(0, 20))
        usage_frame.grid_columnconfigure(1, weight=1)
        usage_details = [
            ("Trial Uses:", f"🔢 {self.trial_count}/3"),
            ("Last Active:", f"🕒 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        ]
        for i, (label, value) in enumerate(usage_details):
            tk.Label(usage_frame, text=label, font=("Segoe UI", 10, "bold"), 
                    bg="#ffffff", anchor="w", fg="#495057").grid(row=i, column=0, sticky="w", pady=3)
            tk.Label(usage_frame, text=value, font=("Segoe UI", 10), 
                    bg="#ffffff", anchor="w", fg="#212529").grid(row=i, column=1, sticky="w", pady=3)
        # === Close Button ===
        btn_frame = tk.Frame(container, bg="#f8f9fa")
        btn_frame.pack(pady=(10, 0))
        close_btn = tk.Button(btn_frame, text="✕ Close", command=details_win.destroy,
                            font=("Segoe UI", 10, "bold"), bg="#dc3545", fg="white",
                            width=15, bd=0, activebackground="#c82333")
        close_btn.pack(pady=5)
        close_btn.bind("<Enter>", lambda e: close_btn.config(bg="#c82333"))
        close_btn.bind("<Leave>", lambda e: close_btn.config(bg="#dc3545"))
        details_win.grab_set()
                
    def refresh_trial_from_file(self):
        try:
            with open("user_session.json", "r") as f:
                session_data = json.load(f)
                self.trial_count = session_data.get("trial_count", 0)
            self.update_trial_label()
        except:
            pass
    def increment_trial_count(self):
        try:
            # Load current session data
            try:
                with open("user_session.json", "r") as f:
                    session_data = json.load(f)
            except:
                session_data = {}
                
            # Increment count
            self.trial_count = session_data.get("trial_count", 0) + 1
            session_data["trial_count"] = self.trial_count
            
            # Ensure we have a user_id for trial users
            if "localId" not in session_data and "user_id" not in session_data:
                session_data["user_id"] = str(uuid.uuid4())
                
            # Save updated session
            with open("user_session.json", "w") as f:
                json.dump(session_data, f)
                
            # Update Firebase if user is logged in
            if "localId" in session_data:
                db.child("users").child(session_data["localId"]).update({
                    "trial_count": self.trial_count
                })
                
            self.trial_incremented = True
        except Exception as e:
            print("Error updating trial count:", e)
        
    def activate_trial_from_button(self, window):
        if self.trial_count >= 3:
            messagebox.showwarning("Free trials Completed. Please subscribe to Continue.")
            self.show_subscription_plans()
            return
        window.destroy()
        self.update_trial_label()
        messagebox.showinfo("Trial Activated", "You can now use your free trials!")
    
    def check_existing_session(self):
        try:
            if os.path.exists("user_session.json"):
                with open("user_session.json", "r") as f:
                    session = json.load(f)
                email = session.get("email")
                user_id = session.get("user_id")
                if email and user_id:
                    self.root.destroy()
                    new_root = tk.Tk()
                    MainApp(new_root, email, user_id)  # pass directly to app
                    return
        except Exception as e:
            print("Session check failed:", e)
    def safe_exit(self):
        try:
            self.app_alive = False  # Prevent future after() or loops
            if hasattr(self, 'subscription_job'):
                self.root.after_cancel(self.subscription_job)  # Cancel scheduled tasks
            # Clear any lingering windows
            for child in self.root.winfo_children():
                if isinstance(child, tk.Toplevel):
                    try:
                        child.destroy()
                    except:
                        pass
            self.root.quit()  # Exit mainloop
            self.root.update()  # Force UI to process pending actions
            self.root.destroy()  # Destroy main window
            print("✅ App exited cleanly.")
        except Exception as e:
            print("❌ Safe exit error:", e)


    def load_trial_info(self):
        try:
            with open("user_session.json", "r") as f:
                session_data = json.load(f)
                self.subscription = session_data.get("subscription", False)
                self.trial_count = session_data.get("trial_count", 0)
        except FileNotFoundError:
            self.subscription = False
            self.trial_count = 0
    def check_subscription_expiry(self, user_id):
        try:
            response = requests.get(f"https://seal-827f7-default-rtdb.firebaseio.com/users/{user_id}.json")
            if response.status_code == 200:
                data = response.json()
                expiry = data.get("subscription_expiry")
                if expiry:
                    expiry_date = datetime.strptime(expiry, "%Y-%m-%d %H:%M:%S").date()
                    if date.today() > expiry_date:
                        self.subscription = False  # Expired
                        return False
                    else:
                        self.subscription = True
                        self.update_subscription_badge()
                        return True
            return False
        except Exception as e:
            print("Subscription check error:", e)
            return False
    def process_subscription(self):
        selected_plan = self.selected_plan.get()
        if not selected_plan:
            messagebox.showwarning("No Plan Selected", "Please select a subscription plan.")
            return
        
        # Get current user session
        try:
            with open("user_session.json", "r") as f:
                session_data = json.load(f)
            user_id = session_data.get("localId")
            if not user_id:
                messagebox.showerror("Error", "User session not found. Please log in again.")
                return
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load user session: {e}")
            return
        
        # Calculate subscription expiry based on selected plan
        now = datetime.now()
        expiry_date = None
        
        if selected_plan == "basic":
            expiry_date = now + timedelta(days=30)  # 1 month
            plan_name = "Basic (1 Month)"
        elif selected_plan == "pro":
            expiry_date = now + timedelta(days=90)  # 3 months
            plan_name = "Pro (3 Months)"
        elif selected_plan == "Max":
            expiry_date = now + timedelta(days=365)  # 1 year
            plan_name = "Max (1 Year)"
        
        # Prepare subscription data
        subscription_data = {
            "subscription": True,
            "subscription_plan": selected_plan,
            "subscription_start": now.strftime("%Y-%m-%d %H:%M:%S"),
            "subscription_expiry": expiry_date.strftime("%Y-%m-%d %H:%M:%S"),
            "last_payment_date": now.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        try:
            # Update Firebase
            db.child("users").child(user_id).update(subscription_data)
            
            # Update local session
            session_data.update(subscription_data)
            with open("user_session.json", "w") as f:
                json.dump(session_data, f)
            
            # Update app state
            self.subscription = True
            self.trial_count = 0
            self.update_trial_label()
            self.update_subscription_badge()
            self.enable_folder_button() 
    # === Open a new instance automatically ===
            self.update_subscription_badge()
            self.update_trial_label()
            
            messagebox.showinfo("Subscription Successful", 
                            f"You have successfully subscribed to {plan_name}!\n"
                            f"Expiry date: {expiry_date.strftime('%Y-%m-%d')}")
            self.restart_app() 
            # Close subscription window if it exists
            for child in self.root.winfo_children():
                if isinstance(child, tk.Toplevel) and child.title().startswith("PDF Sealer Subscription"):
                    child.destroy()
                    
        except Exception as e:
            messagebox.showerror("Subscription Failed", f"Error processing subscription: {e}")

    def can_use_app(self):
        if self.check_subscription_status():
            return True
        if self.trial_enabled and self.trial_count < 3:
            return True
        return False
        

# Add this method to show subscription status
    def check_subscription_status(self):
        try:
            with open("user_session.json", "r") as f:
                session_data = json.load(f)
            
            user_id = session_data.get("localId")
            
            def _set_expired():
                session_data["subscription"] = False
                session_data["subscription_expiry"] = ""
                with open("user_session.json", "w") as fw:
                    json.dump(session_data, fw)
             # Hide the label immediately if it exists
            if hasattr(self, "subscription_status_label"):
                self.subscription_status_label.place_forget()
            # === 1. Local session check ===
            if session_data.get("subscription"):
                expiry_str = session_data.get("subscription_expiry")
                if expiry_str:
                    try:
                        expiry_date = datetime.strptime(expiry_str, "%Y-%m-%d %H:%M:%S")
                        if datetime.now() < expiry_date:
                            return True
                        else:
                            _set_expired()
                            return False
                    except ValueError:
                        _set_expired()
                        return False
            # === 2. Firebase check if local failed ===
            if user_id:
                user_data = db.child("users").child(user_id).get().val()
                if user_data and user_data.get("subscription"):
                    expiry_str = user_data.get("subscription_expiry")
                    if expiry_str:
                        try:
                            expiry_date = datetime.strptime(expiry_str, "%Y-%m-%d %H:%M:%S")
                            if datetime.now() < expiry_date:
                                # Update session with valid subscription
                                session_data.update({
                                    "subscription": True,
                                    "subscription_expiry": expiry_str
                                })
                                with open("user_session.json", "w") as f:
                                    json.dump(session_data, f)
                                return True
                            else:
                                _set_expired()
                                return False
                        except ValueError:
                            _set_expired()
                            return False
            # No active subscription found
            _set_expired()
            return False
        except Exception as e:
            print("Subscription check error:", e)
            return False
    
    def load_trial_count(self):
        try:
            with open("trial_data.json", "r") as f:
                data = json.load(f)
                return data.get("trial_count", 0)
        except:
            return 0
        

    def save_trial_count(self):
        try:
            with open("user_session.json", "r") as f:
                session_data = json.load(f)
            session_data["trial_count"] = self.trial_count
            with open("user_session.json", "w") as f:
                json.dump(session_data, f, indent=4)
        except Exception as e:
            print("Failed to update trial count:", str(e))

            # ✅ Update Firebase if user exists
            user_id = data.get("localId")
            if user_id:
                firebase = pyrebase.initialize_app(firebase_config)
                db = firebase.database()
                db.child("users").child(user_id).update({"trial_count": self.trial_count})
        except Exception as e:
            print("Trial count update failed:", e)
    def browse_seal(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", ".png;.jpg;*.jpeg")])
        if file_path:
            self.seal_path = file_path
            self.selected_seal.set(os.path.basename(file_path))
            if self.selected_seal.get() != "Choose a seal":
                seal_file = self.selected_seal.get()
                seal_path = resource_path(os.path.join("seals", seal_file))
                if os.path.exists(seal_path):
                    self.seal_img = Image.open(seal_path)
                    self.seal_path = seal_path

            # Do not call show_page() here — let the user click "Preview"
    def browse_signature_image(self):
        file_path = filedialog.askopenfilename(title="Select Signature Image", filetypes=[("Image files", ".png;.jpg;*.jpeg")])
        if file_path:
            self.signature_path.set(file_path)
                        
    def choose_signature_text_color(self):
        color = colorchooser.askcolor(title="Choose Signature Text Color")[1]
        if color:
            self.signature_text_color = color
            self.show_page(self.current_page)
  # Refresh preview
    
    def select_folder(self):
        folder = filedialog.askdirectory(title="Select Folder")
        if folder:
            self.folder_path = folder
            self.pdf_path = None
            self.doc = None
            self.canvas.delete("all")
            self.page_info.config(text="Folder selected.")
            # Optionally preview the first PDF in folder
    def _seal_and_save_pdf(self, input_path, output_path):
        print("Trial incremented flag before seal:", self.trial_incremented)  # ✅ Move here
        if not self.subscription:
            if self.trial_count >= 3:
                messagebox.showwarning("Access Denied", "Trial expired. Please subscribe to continue.")
                return
            
            if not self.trial_incremented:
                self.trial_incremented = True
        doc = fitz.open(input_path)
        seal_img = Image.open(self.seal_path)
        if self.add_date_flag.get():
            draw = ImageDraw.Draw(seal_img)
            date_text = datetime.now().strftime("%d-%m-%Y")
            try:
                font = ImageFont.truetype("arial.ttf", 63)
            except:
                font = ImageFont.load_default()
            bbox = draw.textbbox((0, 0), date_text, font=font)
            text_w = bbox[2] - bbox[0]
            text_h = bbox[3] - bbox[1]
            seal_w, seal_h = seal_img.size
            text_x = (seal_w - text_w) // 2
            text_y = (seal_h - text_h) // 2 + 155
            draw.text((text_x, text_y), date_text, fill="red", font=font)
        if self.signature_path.get():
            try:
                sig_path = self.signature_path.get()
                if os.path.exists(sig_path):
                    sig_img = Image.open(sig_path)
                    sig_img.thumbnail((160, 160))
                    sig_w, sig_h = sig_img.size
                    seal_w, seal_h = seal_img.size
                    paste_x = (seal_w - sig_w) // 2
                    paste_y = (seal_h - sig_h) // 2
                    if sig_img.mode != "RGBA":
                        sig_img = sig_img.convert("RGBA")
                    seal_img.paste(sig_img, (paste_x, paste_y), sig_img)
                else:
                    draw = ImageDraw.Draw(seal_img)
                    try:
                        font = ImageFont.truetype("arial.ttf", 60)
                    except:
                        font = ImageFont.load_default()
                    text = sig_path
                    bbox = draw.textbbox((0, 0), text, font=font)
                    text_w = bbox[2] - bbox[0]
                    text_h = bbox[3] - bbox[1]
                    seal_w, seal_h = seal_img.size
                    text_x = (seal_w - text_w) // 2
                    text_y = (seal_h - text_h) // 2
                    draw.text((text_x, text_y), text, fill=self.signature_text_color, font=font)
            except Exception as e:
                print("Signature error while saving:", e)
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            pos = self.seal_positions.get(page_num, self.default_position)
            size = self.seal_sizes.get(page_num, self.default_size)
            seal_resized = seal_img.resize((int(size[0]), int(size[1])))
            img_bytes = io.BytesIO()
            seal_resized.save(img_bytes, format='PNG')
            img_bytes = img_bytes.getvalue()
            page.insert_image(
                fitz.Rect(pos[0], pos[1], pos[0] + size[0], pos[1] + size[1]),
                stream=img_bytes,
                overlay=True
            )
        
        doc.save(output_path)
        self.trial_incremented = False
        doc.close()
        # ✅ Only increment trial once per seal operation
        
    def open_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if file_path:
            self.pdf_path = file_path
            self.folder_path = None  # Clear folder path if opening individual file
            self.doc = fitz.open(file_path)
            self.current_page = 0
            self.zoom_level = 1.0
            self.show_page(self.current_page)
            # === UPDATE the input entry box with the file name ===
            self.pdf_entry.delete(0, tk.END)
            self.pdf_entry.insert(0, os.path.basename(file_path))
            self.page_info.config(text=f"Page: {self.current_page + 1}/{len(self.doc)}")
    
    def seal_pdfs_in_selected_folder(self):
        folder = filedialog.askdirectory(title="Select Folder Containing PDFs")
        if not folder:
            return
        # ✅ Trial protection check
        if not self.subscription:
            if self.trial_count >= 3:
                messagebox.showwarning("Trial Expired", "You have used all free trials. Subscribe to continue.")
                self.show_subscription_plans()
                return
            if not self.trial_incremented:
                self.increment_trial_count()
                self.trial_incremented = True
        pdf_files = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith('.pdf')]
        if not pdf_files:
            messagebox.showwarning("No PDFs", "No PDF files found in selected folder.")
            return
        # Create subfolder to save sealed PDFs
        folder_name = os.path.basename(folder)
        output_folder = os.path.join(folder, f"sealed_{folder_name}")
        os.makedirs(output_folder, exist_ok=True)
        for pdf_path in pdf_files:
            try:
                doc = fitz.open(pdf_path)
                original_name = os.path.basename(pdf_path)
                base_name = os.path.splitext(original_name)[0]
                output_path = os.path.join(output_folder, f"sealed_{base_name}.pdf")
                for page_num in range(len(doc)):
                    page = doc[page_num]
                    pos = self.seal_positions.get(0, self.default_position)
                    size = self.seal_sizes.get(0, self.default_size)
                    seal_to_embed = self.seal_img.copy()
                    # === Add date ===
                    if self.add_date_flag.get():
                        date_text = datetime.now().strftime("%d-%m-%Y")
                        draw = ImageDraw.Draw(seal_to_embed)
                        try:
                            font = ImageFont.truetype("arial.ttf", 63)
                        except:
                            font = ImageFont.load_default()
                        bbox = draw.textbbox((0, 0), date_text, font=font)
                        text_w = bbox[2] - bbox[0]
                        text_h = bbox[3] - bbox[1]
                        seal_w, seal_h = seal_to_embed.size
                        text_x = (seal_w - text_w) // 2
                        text_y = (seal_h - text_h) // 2 + 155
                        draw.text((text_x, text_y), date_text, fill="red", font=font)
                    # === Add signature ===
                    if self.signature_path.get():
                        try:
                            sig_path = self.signature_path.get()
                            if os.path.exists(sig_path):
                                sig_img = Image.open(sig_path)
                                sig_img.thumbnail((160, 160))
                                sig_w, sig_h = sig_img.size
                                seal_w, seal_h = seal_to_embed.size
                                paste_x = (seal_w - sig_w) // 2
                                paste_y = (seal_h - sig_h) // 2
                                if sig_img.mode != "RGBA":
                                    sig_img = sig_img.convert("RGBA")
                                seal_to_embed.paste(sig_img, (paste_x, paste_y), sig_img)
                            else:
                                draw = ImageDraw.Draw(seal_to_embed)
                                try:
                                    font = ImageFont.truetype("arial.ttf", 60)
                                except:
                                    font = ImageFont.load_default()
                                text = sig_path
                                bbox = draw.textbbox((0, 0), text, font=font)
                                text_w = bbox[2] - bbox[0]
                                text_h = bbox[3] - bbox[1]
                                seal_w, seal_h = seal_to_embed.size
                                text_x = (seal_w - text_w) // 2
                                text_y = (seal_h - text_h) // 2
                                draw.text((text_x, text_y), text, fill=self.signature_text_color, font=font)
                        except Exception as e:
                            print("Signature error in folder seal:", e)
                    # Save seal image temporarily
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_img_file:
                        seal_to_embed.save(temp_img_file.name)
                        rect = fitz.Rect(pos[0], pos[1], pos[0] + size[0], pos[1] + size[1])
                        page.insert_image(rect, filename=temp_img_file.name)
                doc.save(output_path)
                doc.close()
            except Exception as e:
                print(f"Error sealing {pdf_path}: {e}")
        self.trial_incremented = False  # ✅ reset after successful sealing
        messagebox.showinfo("Success", f"All PDFs sealed and saved to:\n{output_folder}")
    
    def check_updates(self):
        """Show update information window"""
        update_win = tk.Toplevel(self.root)
        update_win.title("Update Information")
        update_win.geometry("500x300")
        update_win.resizable(False, False)
        update_win.configure(bg="#f8f9fa")
        
        # Center window
        update_win.update_idletasks()
        w = update_win.winfo_screenwidth()
        h = update_win.winfo_screenheight()
        x = (w - 500) // 2
        y = (h - 300) // 2
        update_win.geometry(f"+{x}+{y}")

        # Content
        if self.update_available:
            status_text = f"Update Available: Version {self.latest_version}"
            status_color = "#dc3545"  # Red
            current_text = f"Your version: {CURRENT_VERSION}"
            action_text = "Click below to download the latest version"
            
            
            # Add manual download button
            update_data = db.child("app_versions").child("latest").get().val()
            download_url = update_data.get("url", "") if update_data else ""
            
            if download_url:
                tk.Button(update_win, text="Download Update",
                        command=lambda: webbrowser.open(download_url),
                        bg="#17a2b8", fg="white",
                        font=("Segoe UI", 11)).pack(pady=10)
        else:
            status_text = "You're using the latest version"
            status_color = "#28a745"  # Green
            current_text = f"Current version: {CURRENT_VERSION}"
            action_text = "No updates available at this time"
            
        tk.Label(update_win, text=status_text,
                font=("Segoe UI", 14, "bold"),
                fg=status_color, bg="#f8f9fa").pack(pady=20)
                
        tk.Label(update_win, text=current_text,
                font=("Segoe UI", 12),
                bg="#f8f9fa").pack()
                
        tk.Label(update_win, text=action_text,
                font=("Segoe UI", 10),
                bg="#f8f9fa").pack(pady=10)
                
        tk.Button(update_win, text="Close",
                command=update_win.destroy,
                bg="#6c757d", fg="white",
                font=("Segoe UI", 10)).pack(pady=20)
        
        update_win.grab_set()
        
    def logout_user(self):
        confirm = messagebox.askyesno("Logout", "Are you sure you want to Logout?")
        if confirm:
            try:
                # Cancel scheduled after job properly
                if hasattr(self, "subscription_job"):
                    self.root.after_cancel(self.subscription_job)
                    print("Cancelled scheduled subscription check.")
                # Remove session file
                if os.path.exists("user_session.json"):
                    os.remove("user_session.json")
            except Exception as e:
                print("Logout cleanup failed:", e)
            messagebox.showinfo("Logged Out", "You have been logged out.")
            self.app_alive = False  # Mark app as no longer alive
            self.root.destroy()
            # Fresh login screen
            new_root = tk.Tk()
            auth = AuthWindow(new_root, on_success=start_main_app)
            new_root.mainloop()

    def lighter_color(self, hex_color, factor=0.2):
        """Return a lighter shade of the given hex color."""
        hex_color = hex_color.lstrip('#')
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        r = int(r + (255 - r) * factor)
        g = int(g + (255 - g) * factor)
        b = int(b + (255 - b) * factor)
        return f'#{r:02x}{g:02x}{b:02x}'
    def go_to_first_page(self):
        if self.doc and self.doc.page_count > 0:
            self.current_page = 0
            self.show_page(self.current_page)
    def go_to_previous_page(self):
        if self.doc and self.current_page > 0:
            self.current_page -= 1
            self.show_page(self.current_page)
    def go_to_next_page(self):
        if self.doc and self.current_page < self.doc.page_count - 1:
            self.current_page += 1
            self.show_page(self.current_page)
    def go_to_last_page(self):
        if self.doc:
            self.current_page = self.doc.page_count - 1
            self.show_page(self.current_page)

    def load_selected_seal_and_preview(self):
        if not self.can_use_app():
            messagebox.showwarning("Access Denied", "Please subscribe or activate your free trial to continue.")
            self.show_subscription_plans()
            return
        if not self.subscription and self.trial_count >= 3:
            messagebox.showwarning("Trial Expired", "You have used all free trials. Subscribe to continue.")
            return
    # Load seal if selected
        if self.selected_seal.get() != "Choose a seal":
            seal_file = self.selected_seal.get()
            seal_path = resource_path(os.path.join("seals", seal_file))
            if os.path.exists(seal_path):
                self.seal_img = Image.open(seal_path)
                self.seal_path = seal_path
        # If custom seal was browsed
        if self.seal_path and os.path.exists(self.seal_path):
            self.seal_img = Image.open(self.seal_path)
        # Show page only if PDF is selected and loaded
        if self.pdf_path and self.doc:
            self.show_page(self.current_page)
        if not self.subscription and self.trial_count_label:
            self.trial_count_label.config(text=f"Trial Used: {self.trial_count}/3")
            self.trial_display_label.config(text=f"")
        self.trial_count_label.place(x=20, y=20)


    
    def reset_all(self):
        self.pdf_path = None
        self.seal_path = None
        self.doc = None
        self.seal_img = None
        self.seal_canvas_id = None
        self.pdf_img = None
        # Clear the canvas
        self.canvas.delete("all")
        self.canvas.update()
        # Clear PDF entry
        self.pdf_entry.delete(0, tk.END)
        # Reset Signature
        self.signature_path.set("")
        # Reset checkbox
        self.add_date_flag.set(False)
        # Reset page & zoom
        self.current_page = 0
        self.zoom_level = 1.0
        # Clear seal position/size per page
        self.seal_positions.clear()
        self.seal_sizes.clear()
        # Reset position & size to defaults
        self.x_spin.delete(0, tk.END)
        self.y_spin.delete(0, tk.END)
        self.size_spin.delete(0, tk.END)
        self.x_spin.insert(0, str(self.default_position[0]))
        self.y_spin.insert(0, str(self.default_position[1]))
        self.size_spin.insert(0, str(self.default_size[0]))
        # Reset page info label
        self.page_info.config(text="Page: 0/0")
        # Notify user
    # === Constants ===
    SEALS = ["AZ.png", "CA.png", "IL.png", "MA.png", "MO.png", "FL.jpg"]
    TEMP_SEAL = "temp_seal.png"
    selected_pdf_paths = []
    pdf_folder_path = ""
    
    def center_window(win, width, height):
        screen_width = win.winfo_screenwidth()
        screen_height = win.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        win.geometry(f"{width}x{height}+{x}+{y}")
        
    def show_subscription_plans(self):
        for win in self.root.winfo_children():
            if isinstance(win, tk.Toplevel) and win.title().startswith("PDF Sealer Subscription"):
                return  # Already open
        sub_win = tk.Toplevel(self.root)
        sub_win.title("PDF Sealer Subscription Plans")
        sub_win.geometry("780x520")
        sub_win.resizable(False, False)
        sub_win.configure(bg="#f8fafb", padx=20, pady=20)
        sub_win.grab_set()
        # Center window
        sub_win.update_idletasks()
        w = sub_win.winfo_screenwidth()
        h = sub_win.winfo_screenheight()
        x = (w - 780) // 2
        y = (h - 520) // 2
        sub_win.geometry(f"+{x}+{y}")
        # Header
        header_frame = tk.Frame(sub_win, bg="#f8fafb")
        header_frame.pack(pady=(0, 20))
        
        tk.Label(header_frame, 
                text="Unlock the full power of PDF Sealer", 
                font=("Helvetica Neue", 23, "bold"), 
                bg="#f8fafb").pack()
        # Plans container
        plans_frame = tk.Frame(sub_win, bg="#f8fafb")
        plans_frame.pack(fill="both", expand=True, pady=(0, 0))  # no vertical gap
        self.plan_details = {
            "basic": {
                "name": "Basic",
                "price": "$30",
                "duration": "per month",
                "color": "#2196F3",
                "expiry_days": 30,
                "features": [
                    "Basic support",
                    "Unlimited PDF seals per month",
                    "Upload Custom Signature"
                ]
            },
            "pro": {
                "name": "Pro",
                "price": "$80",
                "duration": "per 3 months",
                "color": "#4CAF50",
                "expiry_days": 90,
                "badge": "MOST POPULAR",
                "features": [
                    "Priority support",
                    "Unlimited PDF seals",
                    "Custom Seal Image",
                    "Upload Custom Signature"
                ]
            },
            "max": {
                "name": "Max",
                "price": "$325",
                "duration": "per year",
                "color": "#9C27B0",
                "expiry_days": 365,
                "features": [
                    "24/7 priority support",
                    "Unlimited PDF seals",
                    "Custom Seal Image",
                    "Upload Custom Signature"
                ]
            }
        }
        self.plan_frames = {}
        self.selected_plan = tk.StringVar(value="")
        def highlight_plan(plan_type):
            for frame in self.plan_frames.values():
                frame.config(highlightbackground="#e0e0e0", highlightthickness=1)
            self.plan_frames[plan_type].config(highlightbackground="#2196F3", highlightthickness=3)
            self.selected_plan.set(plan_type)
            self.show_plan_confirmation(plan_type, sub_win)
        for i, (plan_id, plan) in enumerate(self.plan_details.items()):
            card = tk.Frame(plans_frame, bg="white", highlightbackground="#e0e0e0", 
                            highlightthickness=1, padx=10, pady=10)
            card.grid(row=0, column=i, padx=10, sticky="nsew")
            plans_frame.columnconfigure(i, weight=1)
            self.plan_frames[plan_id] = card
            
            card.bind("<Button-1>", lambda e, p=plan_id: highlight_plan(p))
            if "badge" in plan:
                badge_frame = tk.Frame(card, bg="#FF9800", height=14)
                badge_frame.pack(fill="x", pady=(0, 0))
                tk.Label(badge_frame, text=plan["badge"], 
                        font=("Helvetica Neue", 7, "bold"), 
                        bg="#FF9800", fg="white").pack()
            tk.Label(card, text=plan["name"], 
                    font=("Helvetica Neue", 19, "bold"), 
                    bg="white").pack(pady=(12 if "badge" not in plan else 0, 5))
            tk.Label(card, text=plan["price"], 
                    font=("Helvetica Neue", 24, "bold"), 
                    bg="white").pack()
            tk.Label(card, text=plan["duration"], 
                    font=("Helvetica Neue", 12), 
                    bg="white").pack(pady=(0, 8))
              # New text below duration for Pro and Max
            if plan_id == "pro":
                tk.Label(card, text="Save 5% vs monthly plan", 
                        font=("Helvetica Neue", 9, "normal"), fg="gray", bg="white").pack(pady=(0, 0))
            elif plan_id == "max":
                tk.Label(card, text="Best Value – Save 12%", 
                        font=("Helvetica Neue", 9, "normal"), fg="gray", bg="white").pack(pady=(0, 0))
            else:
                tk.Label(card, text="", bg="white").pack(pady=(0, 0))  # Empty space for consistency

            btn = tk.Button(card, text=f"Get {plan['name']}", 
                            font=("Helvetica Neue", 13, "bold"),
                            bg=plan["color"], fg="white", bd=0,
                            command=lambda p=plan_id: highlight_plan(p),
                            width=20,
                            height=1)
            btn.pack(pady=(0, 15))
            for feature in plan["features"]:
                tk.Label(card, text=f"✓ {feature}", 
                        font=("Helvetica Neue", 11), 
                        bg="white", anchor="w").pack(anchor="w", padx=5, pady=2)
        separator_frame = tk.Frame(sub_win, bg="#f8fafb")
        separator_frame.pack(pady=(0, 0))
        tk.Label(separator_frame, text="────────────  or  ────────────", 
                font=("Helvetica Neue", 10), bg="#f8fafb", fg="gray").pack()
        btn = tk.Button(
            sub_win,
            text="Use Free Trial",
            font=("Helvetica Neue", 14, "bold"),
            bg="#0078d4",
            fg="white",
            activebackground="#339ce6",
            activeforeground="white",
            bd=1,
            relief="solid",
            padx=10,     # more horizontal padding
            pady=2,      # less vertical padding
            width=12,    # wider horizontally (in characters)
            height=1,    # tighter vertically (in text lines)
            command=lambda: self.activate_free_trial(sub_win)
        )
        btn.pack(pady=(4, 5))
        # Hover effects
        def on_enter(e, btn, color):
            btn['background'] = self.lighter_color(color)
        def on_leave(e, btn, color):
            btn['background'] = color
        def on_card_enter(e, card):
            if card != self.plan_frames.get(self.selected_plan.get()):
                card.config(highlightbackground="#c0c0c0")
        def on_card_leave(e, card):
            if card != self.plan_frames.get(self.selected_plan.get()):
                card.config(highlightbackground="#e0e0e0")
        for child in sub_win.winfo_children():
            if isinstance(child, tk.Button):
                color = child.cget("bg")
                child.bind("<Enter>", lambda e, btn=child, c=color: on_enter(e, btn, c))
                child.bind("<Leave>", lambda e, btn=child, c=color: on_leave(e, btn, c))
        
        for card in self.plan_frames.values():
            card.bind("<Enter>", lambda e, c=card: on_card_enter(e, c))
            card.bind("<Leave>", lambda e, c=card: on_card_leave(e, c))
        sub_win.protocol("WM_DELETE_WINDOW", sub_win.destroy)
    def on_sub_win_close(self):
        if hasattr(self, 'sub_win'):
            self.sub_win.destroy()
            self.sub_win.lift()
    def show_plan_confirmation(self, plan_type,sub_win=None):
        try:
            with open("user_session.json", "r") as f:
                session_data = json.load(f)
            user_id = session_data.get("localId")
            if not user_id:
                raise Exception("User ID not found")

            if self.check_subscription_status():
                messagebox.showinfo("Already Subscribed",
                    "You are already subscribed.\nNo need to subscribe again.")
                if sub_win and sub_win.winfo_exists():
                    sub_win.destroy()
                return                
        except Exception as e:
            print("Error checking subscription:", e)
        details = self.plan_details[plan_type]
        if sub_win and sub_win.winfo_exists():
            sub_win.destroy()  # ✅ Close only if passed and valid
        
        # Create confirmation window
        confirm_win = tk.Toplevel(self.root)
        confirm_win.title(f"Confirm {details['name']} Subscription")
        confirm_win.geometry("500x650")
        confirm_win.resizable(False, False)
        confirm_win.configure(bg="#f5f5f5")
        
        # Center window
        confirm_win.update_idletasks()
        w = confirm_win.winfo_screenwidth()
        h = confirm_win.winfo_screenheight()
        x = (w - 500) // 2
        y = (h - 650) // 2
        confirm_win.geometry(f"+{x}+{y}")
        
        # Header with plan name
        header_frame = tk.Frame(confirm_win, bg=details["color"], padx=20, pady=15)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, 
                text=details["name"], 
                font=("Segoe UI", 18, "bold"), 
                bg=details["color"], fg="white").pack()
        
        # Price display
        price_frame = tk.Frame(confirm_win, bg="#f5f5f5", pady=20)
        price_frame.pack()
        
        tk.Label(price_frame, 
                text=details["price"], 
                font=("Segoe UI", 36, "bold"), 
                bg="#f5f5f5").pack()
        
        tk.Label(price_frame, 
                text=details["duration"], 
                font=("Segoe UI", 14), 
                bg="#f5f5f5").pack()
        
        # Features list
        features_frame = tk.Frame(confirm_win, bg="#f5f5f5", padx=30, pady=20)
        features_frame.pack(fill="both", expand=True)
        
        for feature in details["features"]:
            tk.Label(features_frame, 
                    text=feature, 
                    font=("Segoe UI", 11), 
                    bg="#f5f5f5", 
                    anchor="w").pack(fill="x", pady=3)
        
        # Payment method selection
        payment_frame = tk.LabelFrame(confirm_win, 
                                    text=" Payment Method ", 
                                    font=("Segoe UI", 10, "bold"),
                                    bg="#f5f5f5",
                                    padx=10, pady=10)
        payment_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        self.payment_method = tk.StringVar(value="stripe")
        
        # Update the payment methods list in show_plan_confirmation
        payment_methods = [
            ("💳 Credit/Debit Card", "stripe"),
            ("📱 Mobile Payment", "mobile"),
            ("💰 PayPal", "paypal"),
            ("🟦 Square", "square")  # New Square option
        ]
        
        for text, value in payment_methods:
            tk.Radiobutton(payment_frame, 
                        text=text, 
                        variable=self.payment_method, 
                        value=value,
                        bg="#f5f5f5").pack(anchor="w")
        
        # Subscribe button
        subscribe_btn = tk.Button(confirm_win,
                                text=f"Subscribe to {details['name']} Plan",
                                font=("Segoe UI", 12, "bold"),
                                bg=details["color"],
                                fg="white",
                                command=lambda: self.process_payment(plan_type, details["expiry_days"], confirm_win),
                                padx=20,
                                pady=10)
        subscribe_btn.pack(pady=(0, 20))
        
        # Back button
        tk.Button(confirm_win,
            text="← Back to Plans",
            font=("Segoe UI", 9),
            command=lambda: self.back_to_plans(confirm_win)).pack()
    def enable_folder_button(self):
        try:
            self.folder_button.config(state="normal")
            print("✅ Folder button enabled.")
        except Exception as e:
            print("❌ Could not enable folder button:", e)
    def poll_payment(self, payment_id, on_success):
        def check():
            for i in range(60):  # Try for ~1 minute
                payment = paypalrestsdk.Payment.find(payment_id)
                if payment.state == "approved":
                    on_success()  # Call function to finalize subscription
                    return
                time.sleep(5)
            messagebox.showwarning("Timeout", "Payment not completed in time.")
        threading.Thread(target=check).start()
    def create_paypal_payment(self, plan_name, plan_price_usd, on_success):
        payment = paypalrestsdk.Payment({
            "intent": "sale",
            "payer": {"payment_method": "paypal"},
            "redirect_urls": {
                "return_url": "https://example.com/return",  # Can be dummy
                "cancel_url": "https://example.com/cancel"
            },
            "transactions": [{
                "item_list": {
                    "items": [{
                        "name": f"{plan_name} Plan Subscription",
                        "sku": "subscription",
                        "price": str(plan_price_usd),
                        "currency": "USD",
                        "quantity": 1
                    }]
                },
                "amount": {
                    "total": str(plan_price_usd),
                    "currency": "USD"
                },
                "description": f"Subscription to {plan_name} plan."
            }]
        })
        if payment.create():
            # Get approval URL
            for link in payment.links:
                if link.rel == "approval_url":
                    approval_url = str(link.href)
                    import webbrowser
                    webbrowser.open(approval_url)  # Open PayPal in browser
                    self.poll_payment(payment.id, on_success)
                    return
        else:
            print(payment.error)
            messagebox.showerror("PayPal Error", "Failed to create PayPal payment.")

    def process_payment(self, plan_type, expiry_days, confirm_win):
        method = self.payment_method.get()
        details = self.plan_details[plan_type]
        price_usd = float(details["price"].replace("$", ""))
        def after_payment():
            self.finalize_subscription(plan_type, expiry_days, None, confirm_win)
        if method == "paypal":
            self.create_paypal_payment(details["name"], price_usd, after_payment)
        else:
            # Stripe or other simulated logic
            self.root.after(2000, lambda: self.finalize_subscription(
                plan_type, expiry_days, None, confirm_win
            ))
    def finalize_subscription(self, plan_type, expiry_days, processing_win, confirm_win):
        """Finalize subscription after successful payment"""
        try:
            # Get current user session
            with open("user_session.json", "r") as f:
                session_data = json.load(f)
            
            user_id = session_data.get("localId")
            if not user_id:
                messagebox.showerror("Error", "User session not found")
                processing_win.destroy()
                return
            existing_trial_count = session_data.get("trial_count", 0)
            
            # Calculate dates
            now = datetime.now()
            expiry_date = now + timedelta(days=expiry_days)
            
            # Prepare subscription data
            subscription_data = {
                "subscription": True,
                "subscription_plan": plan_type,
                "subscription_start": now.strftime("%Y-%m-%d %H:%M:%S"),
                "subscription_expiry": expiry_date.strftime("%Y-%m-%d %H:%M:%S"),
                "last_payment_date": now.strftime("%Y-%m-%d %H:%M:%S"),
                "payment_method": self.payment_method.get(),
                "trial_count": existing_trial_count  # ✅ Use preserved value
            }
            
            # Update Firebase
            db.child("users").child(user_id).update(subscription_data)
            
            # Update local session
            session_data.update(subscription_data)
            with open("user_session.json", "w") as f:
                json.dump(session_data, f)
            
            # Update app state
            self.subscription = True
            self.update_trial_label()  # ✅ This will remove the trial label
            self.update_subscription_badge()
            self.enable_folder_button()
            self.trial_count = 0
            self.update_trial_label()
            # === Enable folder button immediately after subscription ===
            try:
                folder_button = self.main_frame.nametowidget(".!frame.!labelframe.!frame.folder_button")
                folder_button.config(state="normal")
            except Exception as e:
                print("Could not enable folder button after subscription:", e)
    # === Open a new instance automatically ===
            self.subscription_expiry = expiry_date
            self.trial_count = existing_trial_count 
            
            # Close windows
            processing_win.destroy()
            confirm_win.destroy()
            
            # Close any other subscription windows
            for child in self.root.winfo_children():
                if isinstance(child, tk.Toplevel) and ("Subscription" in child.title() or "Confirm" in child.title()):
                    child.destroy()
            
            messagebox.showinfo("Subscribed", f"Subscription to {plan_type.capitalize()} plan successful!")
        except Exception as e:
            messagebox.showerror("Subscription Failed", f"Subscription failed: {e}")
        finally:
            if processing_win and processing_win.winfo_exists():
                processing_win.destroy()
            if confirm_win and confirm_win.winfo_exists():
                confirm_win.destroy()
                
       
    def highlight_plan(self, plan_type):
        # Reset all frames to default
        for frame in self.plan_frames.values():
            frame.config(highlightbackground="#e0e0e0", highlightthickness=1)
        
        # Highlight selected frame with blue border
        self.plan_frames[plan_type].config(highlightbackground="#2196F3", highlightthickness=3)
        self.selected_plan.set(plan_type)
        self.confirm_btn.config(state="normal")
        
    def activate_free_trial(self, sub_win):
        if self.subscription:
            messagebox.showinfo("Already Subscribed", "You already have an active subscription. No need for trial.")
            sub_win.lift()
            return
        if self.trial_count >= 3:
            messagebox.showwarning("Free Trials Used", "You have used all your free trials.\nSubscribe to continue using the app.")
            sub_win.lift()
            self.show_subscription_plans()
            return
        self.subscription = False
        self.trial_enabled = True
        self.update_trial_label()
        sub_win.destroy()
        try:
            if hasattr(self, 'folder_button'):
                self.folder_button.config(state="disabled")
            else:
                print("⚠️ folder_button not available yet.")
        except Exception as e:
            print("❌ Could not disable folder button for trial:", e)
        messagebox.showinfo("Free Trial Activated", "You can now seal PDFs using the free trial.")
    def disable_folder_button(self):
        try:
            if hasattr(self, 'folder_button'):
                self.folder_button.config(state="disabled")
        except Exception as e:
            print("❌ Could not disable folder button:", e)
        
    def browse_signature(sig_var):
        pass  # sound disabled
        path = filedialog.askopenfilename(title="Select Signature", filetypes=[("Image files", "*.png *.jpg *.jpeg")])
        if path: sig_var.set(path)
    def verify_downloaded_file(self, file_path):
        """Verify that the downloaded file is valid"""
        try:
            if not os.path.exists(file_path):
                return False, "File does not exist"
            
            if os.path.getsize(file_path) == 0:
                return False, "File is empty"
            
            # If it's an EXE, check if it has a valid PE header
            if file_path.lower().endswith('.exe'):
                with open(file_path, 'rb') as f:
                    # Check for MZ header
                    if f.read(2) != b'MZ':
                        return False, "Invalid EXE file"
            
            # If it's a ZIP, check if it's a valid archive
            elif file_path.lower().endswith('.zip'):
                try:
                    with zipfile.ZipFile(file_path, 'r') as zip_ref:
                        # Try to read the file list
                        zip_ref.namelist()
                except:
                    return False, "Invalid ZIP file"
            
            return True, "File is valid"
        except Exception as e:
            return False, f"Error verifying file: {str(e)}"
    def silent_info(self, title, message):
        popup = tk.Toplevel(self.root)
        popup.title(title)
        popup.configure(bg="#f8f9fa")
        tk.Label(popup, text=message, font=("Segoe UI", 11), bg="#f8f9fa", fg="#212529").pack(pady=20)
        tk.Button(popup, text="OK", command=popup.destroy, bg="#007bff", fg="white", padx=10, pady=5).pack(pady=10)
    signature_text_color = (0, 0, 0)  # Default black in RGB (0–1 scale used by PyMuPDF)
    
    def create_menu(self):
        custom_font = ("Segoe UI", 11)
        menubar = Menu(self.root, font=custom_font)
        file_menu = Menu(menubar, tearoff=0, font=custom_font, background="#ffffff", foreground="#000000", activebackground="#007bff", activeforeground="#ffffff")
        help_menu = Menu(menubar, tearoff=0, font=custom_font, background="#ffffff", foreground="#000000", activebackground="#007bff", activeforeground="#ffffff")
        def open_file(entry=None):
            files = filedialog.askopenfilenames(title="Select PDF file(s)", filetypes=[("PDF files", "*.pdf")])
            if files:
                self.selected_pdf_paths.extend(files)
                if entry:
                    entry.delete(0, tk.END)
                    entry.insert(0, os.path.basename(files[0]))
                self.silent_info("Files Selected", f"{len(files)} PDF(s) selected.")
        def open_folder(self, entry):
            folder = filedialog.askdirectory(title="Select Folder")
            if folder:
                entry.delete(0, tk.END)
                entry.insert(0, os.path.basename(folder))
                self.folder_path = folder  # Store for saving later if needed
            
        def open_folder(entry):
            if not self.can_use_app():
                messagebox.showwarning("Access Denied", "Please subscribe or activate your free trial continue.")
                return
            folder = filedialog.askdirectory(title="Select Folder")
            if folder:
                self.folder_path = folder  # ✅ Save selected folder path for saving all PDFs  # <-- store selected folder
                pdf_files = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith('.pdf')]
                if pdf_files:
                    self.pdf_path = pdf_files[0]  # preview only first one
                    entry.delete(0, tk.END)
                    entry.insert(0, os.path.basename(folder))
                    self.doc = fitz.open(self.pdf_path)
                    self.current_page = 0
                    self.zoom_level = 1.0
                    self.page_info.config(text=f"Page: {self.current_page + 1}/{len(self.doc)}")
                else:
                    messagebox.showwarning("No PDFs", "No PDF files found in selected folder.")

        def new_instance():
            if not os.path.exists("user_session.json"):
                messagebox.showerror("Error", "Session file 'user_session.json' not found.")
                return
            try:
                with open("user_session.json", "r") as f:
                    session = json.load(f)
            except Exception:
                messagebox.showerror("Error", "Session file is invalid or unreadable.")
                return
            self.app_alive = False
            if self.subscription_job:
                self.root.after_cancel(self.subscription_job)
            # Destroy current window
            current_root = tk._default_root
            if current_root:
                current_root.destroy()
            # Launch new instance
            new_root = tk.Tk()
            app = ProfessionalSealApp(new_root)
            new_root.mainloop()


        def exit_app():
            self.root.quit()
            self.root.destroy()
        def show_about():
            about_win = tk.Toplevel(self.root)
            about_win.title("About PDF Sealer 1.0")
            about_win.geometry("510x350")
            about_win.resizable(False, False)
            about_win.configure(bg="#f8f9fa")
            about_win.update_idletasks()
            screen_w = about_win.winfo_screenwidth()
            screen_h = about_win.winfo_screenheight()
            x = (screen_w - 510) // 2
            y = (screen_h - 350) // 2
            about_win.geometry(f"+{x}+{y}")
            container = tk.Frame(about_win, bg="#f8f9fa")
            container.place(relx=0.5, rely=0.5, anchor="center")
            tk.Label(container, text="PDF Sealer 1.0", font=("Segoe UI", 18, "bold"), fg="#212529", bg="#f8f9fa").pack(pady=(10, 10))
            tk.Label(container, text="A professional tool for adding digital seals\nand signatures to PDF documents", font=("Segoe UI", 11), fg="#495057", bg="#f8f9fa", justify="center").pack(pady=(0, 20))
            dev_frame = tk.Frame(container, bg="#f8f9fa")
            dev_frame.pack(pady=(0, 10))
            tk.Label(dev_frame, text="Developed by: ", font=("Segoe UI", 10), fg="#495057", bg="#f8f9fa").pack(side="left")
            dev_link = tk.Label(dev_frame, text="Arch Engineering Services, LLC", font=("Segoe UI", 10, "underline"), fg="#007bff", bg="#f8f9fa", cursor="hand2")
            dev_link.pack(side="left")
            def open_link(event):
                webbrowser.open_new("https://www.archengg.com")
            dev_link.bind("<Button-1>", open_link)
            tk.Label(container, text="© 2025. All rights reserved.\nFor professional use only.", font=("Segoe UI", 9), fg="#6c757d", bg="#f8f9fa", justify="center").pack(pady=(0, 30))
            tk.Button(container, text="OK", command=about_win.destroy, bg="#007bff", fg="white", font=("Segoe UI", 10, "bold"), width=12, height=1, relief="flat", bd=1).pack()
            about_win.grab_set()
        menu_font = tkFont.Font(family="Segoe UI", size=9)  # Or try size=8 for smaller
        menubar = Menu(self.root, font=menu_font)
        file_menu = Menu(menubar, tearoff=0, font=menu_font)
        file_menu.add_command(label="Open File", command=self.open_file)
        file_menu.add_command(label="Open Folder", accelerator="Ctrl+Shift+O", command=lambda: open_folder(self.pdf_entry))
    
        file_menu.add_separator()
        file_menu.add_command(label="Save", accelerator="Ctrl+S", command=self.save_pdf)
        file_menu.add_separator()
        file_menu.add_command(label="New", command=new_instance)
        file_menu.add_command(label="Exit", command=exit_app)
        subscription_menu = Menu(menubar, tearoff=0, font=menu_font)
        subscription_menu.add_command(label="Upgrade Plan", command=self.show_subscription_plans)
        subscription_menu.add_separator()
        subscription_menu.add_command(
            label="Subscription Status",
            command=lambda: self.show_subscription_status()
        )

        # Add User Details menu
        user_menu = Menu(menubar, tearoff=0, font=menu_font)
        user_menu.add_command(label="User Details", command=self.show_user_details)
        user_menu.add_separator()
        user_menu.add_command(label="Logout", command=self.logout_user)

        help_menu = Menu(menubar, tearoff=0, font=menu_font)
        help_menu.add_command(label="Check Updates", command=self.check_updates)
        help_menu.add_command(label="About", command=show_about)
        
        
        menubar.add_cascade(label="File", menu=file_menu)
        menubar.add_cascade(label="Subscription", menu=subscription_menu)
        menubar.add_cascade(label="Help", menu=help_menu)
        menubar.add_cascade(label="User", menu=user_menu)  # This is the new menu
        
        self.root.config(menu=menubar)
        self.root.config(menu=menubar)
        self.root.bind_all("<Control-o>", lambda e: open_file(self.pdf_entry))
        self.root.bind_all("<Control-Shift-O>", lambda e: open_folder(self.pdf_entry))
        self.root.bind_all("<Control-s>", lambda e: self.save_pdf())   
    def create_interface(self):
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        panel = tk.LabelFrame(self.main_frame, text="🛠 Seal Configuration", 
                            bg="#dcdad5", fg="black",
                            font=("Segoe UI", 13, "bold"),
                            bd=2, relief="groove",
                            labelanchor="n", width=300)
        panel.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        self.preview_frame = tk.Frame(self.main_frame, bg="white")
        self.preview_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # === Select PDF/Folder UI ===
        tk.Label(panel, text="Select PDF or Folder :", bg="#dcdad5", font=("Segoe UI", 11, "bold")).grid(row=0, column=0, sticky="w", pady=(20, 2), padx=(15, 0))
        self.pdf_entry = tk.Entry(panel, font=("Segoe UI", 12), width=23, bg="white", relief="sunken")
        self.pdf_entry.grid(row=2, column=0, sticky="w", padx=(15,2))
        file_folder_frame = tk.Frame(panel, bg="#dcdad5")
        file_folder_frame.grid(row=2, column=1, sticky="w", padx=5)
        def open_file(entry):
            files = filedialog.askopenfilenames(title="Select PDF file(s)", filetypes=[("PDF files", "*.pdf")])
            if files:
                self.pdf_path = files[0]
                self.folder_path = ""  # <-- Clear previous folder path!
                entry.delete(0, tk.END)
                entry.insert(0, os.path.basename(files[0]))
                self.doc = fitz.open(self.pdf_path)
                self.current_page = 0
                self.zoom_level = 1.0
                self.page_info.config(text=f"Page: {self.current_page + 1}/{len(self.doc)}")
        def open_folder(entry):
            folder = filedialog.askdirectory(title="Select Folder")
            if folder:
                pdf_files = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith('.pdf')]
                if pdf_files:
                    self.folder_path = folder  # <-- Remember folder path
                    self.pdf_path = pdf_files[0]
                    entry.delete(0, tk.END)
                    entry.insert(0, os.path.basename(folder))
                    self.doc = fitz.open(self.pdf_path)
                    self.current_page = 0
                    self.zoom_level = 1.0
                    self.page_info.config(text=f"Page: {self.current_page + 1}/{len(self.doc)}")
                else:
                    messagebox.showwarning("No PDFs", "No PDF files found in selected folder.")

        tk.Button(file_folder_frame, text="📄 File", font=("Segoe UI", 9, "bold"), bg="#007bff", fg="white",
                command=lambda: open_file(self.pdf_entry)).pack(side="left", padx=(0, 2))
        folder_button = tk.Button(
            file_folder_frame,
            text="📁 Folder",
            font=("Segoe UI", 9, "bold"),
            bg="#6c757d",
            fg="white",
            command=lambda: open_folder(self.pdf_entry),
            name="folder_button"  # <--- Give the button a name
        )
        folder_button.pack(side="left")
        # Disable if not subscribed
        if not subscription:
            folder_button.config(state="disabled")
        self.update_folder_button_state()

        # === Select Seal ===
        # === Stylish Seal Selection Dropdown with Custom Browse ===
        self.selected_seal = tk.StringVar()
        self.seal_image_path = tk.StringVar()
        # Apply theme style for OptionMenu
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Centered.TMenubutton",
                        background="#ffffff",
                        foreground="black",
                        font=("Segoe UI", 10, "bold"),
                        relief="solid",
                        borderwidth=1,
                        padding=4,
                        anchor="center")
        style.map("Centered.TMenubutton",
                background=[("active", "#d0e2f2")],
                relief=[("pressed", "sunken")])

        # Remove dropdown and directly show only the Browse Seal button
        tk.Label(panel, text="Browse Seal:", bg="#dcdad5", font=("Segoe UI", 11, "bold")).grid(
            row=3, column=0, sticky="w", padx=(15, 0), pady=(10, 2)
        )
        tk.Button(
            panel, 
            text="🔍 Browse Seal Image", 
            font=("Segoe UI", 10, "bold"), 
            bg="#007bff", 
            fg="Black", 
            width=30, 
            command=self.browse_seal
        ).grid(row=4, column=0, columnspan=2, sticky="w", padx=(15, 0), pady=(0, 10))

                
       # === Seal Position ===
        tk.Label(panel, text="Seal Position:", font=("Segoe UI", 11, "bold"),
                bg=panel["bg"]).grid(row=8, column=0, sticky="w", pady=(13, 2), padx=(15, 0))
        tk.Label(panel, text="  X Position", bg=panel["bg"]).grid(row=9, column=0, sticky="e", padx=(5, 85))
        self.x_spin = tk.Spinbox(panel, from_=0, to=2000, command=self.update_position)
        self.x_spin.grid(row=9, column=1, sticky="w", padx=(0, 0), pady=(5, 2))
        tk.Label(panel, text="  Y Position", bg=panel["bg"]).grid(row=10, column=0, sticky="e", padx=(5, 85))
        self.y_spin = tk.Spinbox(panel, from_=0, to=2000, command=self.update_position)
        self.y_spin.grid(row=10, column=1, sticky="w", padx=(0, 0), pady=(5, 2))
        tk.Label(panel, text="Seal Size  ", bg=panel["bg"]).grid(row=11, column=0, sticky="e", padx=(5, 85))
        self.size_spin = tk.Spinbox(panel, from_=10, to=500, command=self.update_size)
        self.size_spin.grid(row=11, column=1, sticky="w", padx=(0, 0), pady=(5, 2))
        self.size_spin.delete(0, tk.END)
        self.size_spin.insert(0, "100")

        tk.Label(panel, text="Signature (optional):", bg="#dcdad5",  font=("Segoe UI", 11, "bold")).grid(row=5, column=0, sticky="w", pady=(20, 2), padx=(18, 2))
        sig_frame = tk.Frame(panel, bg="#dcdad5")
        sig_frame.grid(row=6, column=0, columnspan=3, sticky="w", padx=(18, 2))
        sig_entry = tk.Entry(sig_frame, textvariable=self.signature_path, font=("Segoe UI", 11), width=26, bg="white", relief="sunken")
        sig_entry.grid(row=0, column=0, padx=(0, 6))
        self.signature_browse_btn = tk.Button(
            sig_frame,
            text="🔍 Browse",
            font=("Segoe UI", 9, "bold"),
            bg="#6f42c1",
            fg="white",
            command=self.browse_signature_image
        )
        self.signature_browse_btn.grid(row=0, column=1)
        self.signature_color_btn = tk.Button(
            sig_frame,
            text="🎨",
            font=("Segoe UI", 9),
            bg="#ffc107",
            fg="black",
            command=self.choose_signature_text_color
        )
        self.signature_color_btn.grid(row=0, column=2, padx=(5, 0))

        tk.Checkbutton(panel, text="📅 Add Date on Seal",
                       variable=self.add_date_flag,
                       font=("Segoe UI", 11, "bold"),
                       bg="#dcdad5",
                       activebackground="#eaeaea",
                       selectcolor="#eaeaea",
                       padx=2, pady=2,
                       indicatoron=True,
                       width=20).grid(row=7, column=0, columnspan=2, sticky="w", padx=(1, 2), pady=15)
        # === Page Info Label ===
        self.page_info = tk.Label(panel, text="Page: 0/0", font=("Segoe UI", 11, "bold"), bg="#dcdad5")
        self.page_info.grid(row=14, column=0, columnspan=2, pady=(10, 0))

        btn_frame = tk.Frame(panel, bg="#dcdad5")
        btn_frame.grid(row=15, column=0, columnspan=3, pady=30)
        tk.Button(btn_frame, text="🔁 Reset", bg="#e74c3c", fg="white", width=11, font=("Segoe UI", 10, "bold"),
                command=self.reset_all).pack(side="left", padx=10)
        tk.Button(btn_frame, text="Preview&update", bg="#3498db", fg="white", width=13, font=("Segoe UI", 10, "bold"),
                command=self.load_selected_seal_and_preview).pack(side="left", padx=10)
        tk.Button(btn_frame, text="💾 Save PDF", bg="#2ecc71", fg="white", width=11, font=("Segoe UI", 10, "bold"),
                command=self.save_pdf).pack(side="left", padx=10)              
        nav_frame = tk.Frame(panel, bg="#dcdad5")
        nav_frame.grid(row=12, column=0, columnspan=2, pady=(5, 0))
        tk.Button(nav_frame, text="<<", width=4, bg="#6c757d", fg="white", command=self.go_to_first_page).pack(side=tk.LEFT, padx=2)
        tk.Button(nav_frame, text="<", width=4, bg="#6c757d", fg="white", command=self.go_to_previous_page).pack(side=tk.LEFT, padx=2)
        tk.Button(nav_frame, text=">", width=4, bg="#6c757d", fg="white", command=self.go_to_next_page).pack(side=tk.LEFT, padx=2)
        tk.Button(nav_frame, text=">>", width=4, bg="#6c757d", fg="white", command=self.go_to_last_page).pack(side=tk.LEFT, padx=2)

        # === Preview Area ===
        toolbar = tk.Frame(self.preview_frame)
        toolbar.pack(fill=tk.X)
        tk.Button(toolbar, text="Zoom In", command=lambda: self.adjust_zoom(1.25)).pack(side=tk.LEFT)
        tk.Button(toolbar, text="Zoom Out", command=lambda: self.adjust_zoom(0.8)).pack(side=tk.LEFT)
        tk.Button(toolbar, text="Fit to Window", command=self.fit_to_window).pack(side=tk.LEFT)
        # === Setup Scrollable Canvas ===
        self.canvas = tk.Canvas(self.preview_frame, bg="#1e1e1e")
        y_scroll = tk.Scrollbar(self.preview_frame, orient="vertical", command=self.canvas.yview)
        x_scroll = tk.Scrollbar(self.preview_frame, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        y_scroll.pack(side="right", fill="y")
        x_scroll.pack(side="bottom", fill="x")
        self.canvas.pack(side="left", fill="both", expand=True)
        # Optional: make the canvas scrollable even if content is outside
        self.canvas.bind('<Configure>', lambda e: self.canvas.config(scrollregion=self.canvas.bbox("all")))
        # Bind scrolling with mousewheel
        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)
        # Drag bindings
        self.canvas.bind("<ButtonPress-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.do_drag)
        self.canvas.bind("<ButtonRelease-1>", self.end_drag)
        # Top-right Trial Display (once at the start)
        self.trial_display_label = tk.Label(self.root, font=("Segoe UI", 10, "bold"), fg="red", bg="#f0f0f0")
        self.trial_display_label.place_forget()  # Initially hidden

    def select_pdf(self):
        file_path = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if file_path:
            self.folder_path = None  # Ensure folder mode is cleared
            self.pdf_path = file_path
            self.doc = fitz.open(self.pdf_path)
            self.current_page = 0
            self.zoom_level = 1.0
            self.show_page(self.current_page)
            self.page_info.config(text=f"Page: {self.current_page + 1}/{len(self.doc)}")
    def select_seal(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", ".png;.jpg;*.jpeg")])
        if file_path:
            self.seal_path = file_path
        if self.selected_seal.get() != "Choose a seal":
            seal_file = self.selected_seal.get()
            seal_path = resource_path(os.path.join("seals", seal_file))
            if os.path.exists(seal_path):
                self.seal_img = Image.open(seal_path)
                self.seal_path = seal_path
            #self.show_page(self.current_page)

    def show_page(self, page_number):
        self.current_page = page_number
        self.page_info.config(text=f"Page: {self.current_page + 1}/{self.doc.page_count}")
        self.canvas.delete("all")
        if not self.doc:
            return
        if not self.seal_img and self.selected_seal.get() != "Choose a seal":
            seal_file = self.selected_seal.get()
            seal_path = resource_path(os.path.join("seals", seal_file))
            if os.path.exists(seal_path):
                self.seal_img = Image.open(seal_path)
                self.seal_path = seal_path
        page = self.doc.load_page(self.current_page)
        mat = fitz.Matrix(self.zoom_level, self.zoom_level)
        pix = page.get_pixmap(matrix=mat)
        img = Image.open(io.BytesIO(pix.tobytes()))
        self.pdf_img = ImageTk.PhotoImage(img)
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        img_x = max((canvas_width - img.width) // 2, 0)
        img_y = max((canvas_height - img.height) // 2, 0)
        # Draw PDF page
        self.canvas.create_image(img_x, img_y, anchor=tk.NW, image=self.pdf_img)
        self.canvas.config(scrollregion=(0, 0, img.width, img.height))
        # Get position and size of seal
        pos = self.seal_positions.get(self.current_page, self.default_position)
        size = self.seal_sizes.get(self.current_page, self.default_size)
        self.seal_position = pos
        self.seal_size = size
        self.x_spin.delete(0, tk.END)
        self.x_spin.insert(0, str(int(self.seal_position[0])))
        self.y_spin.delete(0, tk.END)
        self.y_spin.insert(0, str(int(self.seal_position[1])))
        self.size_spin.delete(0, tk.END)
        self.size_spin.insert(0, str(int(self.seal_size[0])))
        if self.seal_img:
            seal_to_draw = self.seal_img.copy()
            # Add date
            if self.add_date_flag.get():
                date_text = datetime.now().strftime("%d-%m-%Y")
                draw = ImageDraw.Draw(seal_to_draw)
                try:
                    font = ImageFont.truetype("arial.ttf", 63)
                except:
                    font = ImageFont.load_default()
                bbox = draw.textbbox((0, 0), date_text, font=font)
                text_w = bbox[2] - bbox[0]
                text_h = bbox[3] - bbox[1]
                seal_w, seal_h = seal_to_draw.size
                text_x = (seal_w - text_w) // 2
                text_y = (seal_h - text_h) // 2 + 155
                draw.text((text_x, text_y), date_text, fill="red", font=font)
            # Add signature image or text
            if self.signature_path.get():
                try:
                    sig_path = self.signature_path.get()
                    if os.path.exists(sig_path):
                        sig_img = Image.open(sig_path)
                        sig_img.thumbnail((160, 160))
                        sig_w, sig_h = sig_img.size
                        seal_w, seal_h = seal_to_draw.size
                        paste_x = (seal_w - sig_w) // 2
                        paste_y = (seal_h - sig_h) // 2
                        if sig_img.mode != "RGBA":
                            sig_img = sig_img.convert("RGBA")
                        seal_to_draw.paste(sig_img, (paste_x, paste_y), sig_img)
                    else:
                        draw = ImageDraw.Draw(seal_to_draw)
                        try:
                            font = ImageFont.truetype("arial.ttf", 60)
                        except:
                            font = ImageFont.load_default()
                        text = sig_path
                        bbox = draw.textbbox((0, 0), text, font=font)
                        text_w = bbox[2] - bbox[0]
                        text_h = bbox[3] - bbox[1]
                        seal_w, seal_h = seal_to_draw.size
                        text_x = (seal_w - text_w) // 2
                        text_y = (seal_h - text_h) // 2
                        draw.text((text_x, text_y), text, fill=self.signature_text_color, font=font)
                except Exception as e:
                    print("Signature error:", e)
            # === Calculate scaled seal position and size ===
            page_width = page.rect.width * self.zoom_level
            page_height = page.rect.height * self.zoom_level
            seal_w = self.seal_size[0] * self.zoom_level
            seal_h = self.seal_size[1] * self.zoom_level
            # Clamp seal to stay inside actual page
            raw_x = self.seal_position[0] * self.zoom_level
            raw_y = self.seal_position[1] * self.zoom_level
            clamped_x = min(max(0, raw_x), page_width - seal_w)
            clamped_y = min(max(0, raw_y), page_height - seal_h)
            # Save clamped values for consistency
            self.seal_position = [clamped_x / self.zoom_level, clamped_y / self.zoom_level]
            # Adjust for centering offset
            canvas_x = img_x + clamped_x
            canvas_y = img_y + clamped_y
            seal_resized = seal_to_draw.resize((int(seal_w), int(seal_h)))
            self.seal_tk = ImageTk.PhotoImage(seal_resized)
            self.seal_canvas_id = self.canvas.create_image(canvas_x, canvas_y, anchor=tk.NW, image=self.seal_tk)
    def update_subscription_badge(self):
        if self.subscription:
            if not hasattr(self, "subscription_status_label"):
                self.subscription_status_label = tk.Label(
                    self.root,
                    text="Subscription Active ✅",
                    font=("Segoe UI", 10, "bold"),
                    fg="green",
                    bg="white"
                )
            self.subscription_status_label.place(relx=1.0, x=-10, y=10, anchor="ne")
        else:
            if hasattr(self, "subscription_status_label"):
                self.subscription_status_label.place_forget()
    
    def update_trial_label(self):
        if self.subscription:
            self.trial_display_label.place_forget()  # ✅ Hide the label if subscribed
            return
        elif self.trial_enabled:
            if self.trial_count >= 3:
                self.trial_display_label.config(text="Free trials used ❌ Subscribe to continue", fg="red")
                self.show_subscription_plans()
            else:
                self.trial_display_label.config(text=f"Trial Used: {self.trial_count}/3", fg="red")
            self.trial_display_label.place(relx=1.0, y=5, anchor="ne", x=-10)
        else:
            self.trial_display_label.place_forget()
   
    def update_position(self):
        try:
            x = int(self.x_spin.get())
            y = int(self.y_spin.get())
            self.seal_position = [x, y]
            for page_num in range(self.doc.page_count):
                self.seal_positions[page_num] = self.seal_position.copy()
            self.show_page(self.current_page)
        except:
            pass

    def update_size(self):
        try:
            size = int(self.size_spin.get())
            self.seal_size = [size, size]
            for page_num in range(self.doc.page_count):
                self.seal_sizes[page_num] = self.seal_size.copy()
            self.show_page(self.current_page)
        except:
            pass
    def adjust_zoom(self, factor):
        # Get current scroll position (0 to 1)
        x_scroll = self.canvas.xview()
        y_scroll = self.canvas.yview()
        # Get current scroll center (in 0-1 range)
        x_center = (x_scroll[0] + x_scroll[1]) / 2
        y_center = (y_scroll[0] + y_scroll[1]) / 2
        # Apply zoom
        self.zoom_level *= factor
        self.zoom_level = max(0.1, min(self.zoom_level, 10))
        self.show_page(self.current_page)
        # After redrawing, reposition scroll to previous center
        self.canvas.update_idletasks()
        self.canvas.xview_moveto(x_center)
        self.canvas.yview_moveto(y_center)

    def set_zoom(self, zoom):
        self.zoom_level = zoom
        self.show_page(self.current_page)

    def fit_to_window(self):
        if not self.doc:
            return
        # Ensure canvas is updated
        self.root.update_idletasks()
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        if canvas_width <= 1 or canvas_height <= 1:
            # Retry after a short delay if window is still resizing
            self.root.after(100, self.fit_to_window)
            return
        page = self.doc.load_page(self.current_page)
        page_width = page.rect.width
        page_height = page.rect.height
        scale_x = canvas_width / page_width
        scale_y = canvas_height / page_height
        fit_zoom = min(scale_x, scale_y)
        self.set_zoom(fit_zoom)

    def start_drag(self, event):
        if not self.seal_canvas_id:
            return
        x, y = self.canvas.canvasx(event.x), self.canvas.canvasy(event.y)
        bbox = self.canvas.bbox(self.seal_canvas_id)
        if bbox and bbox[0] <= x <= bbox[2] and bbox[1] <= y <= bbox[3]:
            self.dragging = True
            self.drag_offset = (x - self.seal_position[0] * self.zoom_level, y - self.seal_position[1] * self.zoom_level)
            # Backup current seal positions before dragging
            self._backup_seal_positions = {pg: pos.copy() for pg, pos in self.seal_positions.items()}
    def do_drag(self, event):
        if self.dragging:
            x, y = self.canvas.canvasx(event.x), self.canvas.canvasy(event.y)
            new_x = (x - self.drag_offset[0]) / self.zoom_level
            new_y = (y - self.drag_offset[1]) / self.zoom_level
            # Clamp within page bounds
            page = self.doc.load_page(self.current_page)
            page_width = page.rect.width
            page_height = page.rect.height
            seal_w = self.seal_size[0]
            seal_h = self.seal_size[1]
            clamped_x = max(0, min(new_x, page_width - seal_w))
            clamped_y = max(0, min(new_y, page_height - seal_h))
            self.seal_position = [clamped_x, clamped_y]
            # ✅ Temporarily store only for current page during drag
            self.seal_positions[self.current_page] = self.seal_position.copy()
            self.x_spin.delete(0, tk.END)
            self.x_spin.insert(0, str(int(clamped_x)))
            self.y_spin.delete(0, tk.END)
            self.y_spin.insert(0, str(int(clamped_y)))
            self.show_page(self.current_page)


    def end_drag(self, event):
        if not self.dragging:
            return
        self.dragging = False
        # === Folder mode: apply silently to all ===
        if self.folder_path:
            for page_num in range(self.doc.page_count):
                self.seal_positions[page_num] = self.seal_position.copy()
            return
        # === Backup current page position separately ===
        dragged_position = self.seal_position.copy()
        current_page = self.current_page
        previous_positions = self._backup_seal_positions.copy() if hasattr(self, "_backup_seal_positions") else {}
        def apply_to_all():
            for page_num in range(self.doc.page_count):
                self.seal_positions[page_num] = dragged_position.copy()
            popup.destroy()
        def apply_to_current():
            self.seal_positions[current_page] = dragged_position.copy()
            for pg in range(self.doc.page_count):
                if pg != current_page and pg in previous_positions:
                    self.seal_positions[pg] = previous_positions[pg]
            popup.destroy()
        def cancel_drag():
            for pg, pos in previous_positions.items():
                self.seal_positions[pg] = pos
            popup.destroy()
            self.show_page(self.current_page)
        # === Create popup ===
        popup = tk.Toplevel(self.root)
        popup.title("Apply Seal Position")
        popup.configure(bg="#f0f0f0")
        popup.resizable(False, False)
        popup.grab_set()
        # Handle clicking the ❌ close symbol
        popup.protocol("WM_DELETE_WINDOW", cancel_drag)
        # === Center the popup ===
        popup.update_idletasks()
        w, h = 290, 110
        x = (popup.winfo_screenwidth() // 2) - (w // 2)
        y = (popup.winfo_screenheight() // 2) - (h // 2)
        popup.geometry(f"{w}x{h}+{x}+{y}")
        tk.Label(
            popup,
            text="Apply the dragged seal position to:",
            font=("Segoe UI", 10),
            bg="#f0f0f0", pady=16
        ).pack()
        button_frame = tk.Frame(popup, bg="#f0f0f0")
        button_frame.pack(pady=4)
        tk.Button(
            button_frame, text="✅ All Pages",
            font=("Segoe UI", 8), fg="Black",
            padx=12, pady=6, command=apply_to_all
        ).pack(side="left", padx=10)
        tk.Button(
            button_frame, text="📄Current Page",
            font=("Segoe UI", 8), fg="Black",
            padx=12, pady=6, command=apply_to_current
        ).pack(side="left", padx=10)


    def change_page(self, delta):
        if not self.doc:
            return
        new_page = self.current_page + delta
        new_page = max(0, min(new_page, len(self.doc) - 1))
        if new_page != self.current_page:
            self.current_page = new_page
            self.show_page(self.current_page)
    def save_pdf(self):
        # First check if user can use the app
        if not self.can_use_app():
            messagebox.showwarning("Access Denied", 
                                "Please subscribe or activate your free trial to continue.")
            self.show_subscription_plans()
            return
        # Try to load session data
        try:
            with open("user_session.json", "r") as f:
                session_data = json.load(f)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load session: {str(e)}")
            return
        # Get user ID - handle both logged in and trial users
        user_id = session_data.get("localId") or session_data.get("user_id")
        if not user_id:
            # If no user_id found, create one for trial users
            if not hasattr(self, 'user_id'):
                self.user_id = str(uuid.uuid4())
                session_data['user_id'] = self.user_id
                with open("user_session.json", "w") as f:
                    json.dump(session_data, f)
            user_id = self.user_id
        # Rest of your existing save_pdf logic...
        if not self.pdf_path and not self.folder_path:
            messagebox.showerror("Missing Input", "Please select a PDF file or folder.")
            return
        if not self.seal_path:
            selected = self.selected_seal.get()
            if selected and selected != "Choose a seal":
                seal_path = resource_path(os.path.join("seals", selected))
                if os.path.exists(seal_path):
                    self.seal_path = seal_path
                else:
                    messagebox.showerror("Seal Error", "Selected seal not found.")
                    return
            else:
                messagebox.showerror("Seal Error", "Please select a Seal image.")
                return
        # === Folder sealing ===
        if self.folder_path:
            folder_name = os.path.basename(self.folder_path.rstrip("/\\"))
            sealed_folder = os.path.join(self.folder_path, f"sealed_{folder_name}")
            os.makedirs(sealed_folder, exist_ok=True)
            pdf_files = [f for f in os.listdir(self.folder_path) if f.lower().endswith(".pdf")]
            if not pdf_files:
                messagebox.showwarning("No PDFs", "No PDF files found in the selected folder.")
                return
            for pdf_file in pdf_files:
                full_pdf_path = os.path.join(self.folder_path, pdf_file)
                base_name = os.path.splitext(pdf_file)[0]
                save_path = os.path.join(sealed_folder, f"sealed_{base_name}.pdf")
                self._seal_and_save_pdf(full_pdf_path, save_path)
            messagebox.showinfo("Success", f"All PDFs saved to:\n{sealed_folder}")
            self.reset_all()
            
            # Only increment trial count if not subscribed
            if not self.subscription:
                self.increment_trial_count()
                self.update_trial_label()
                if self.trial_count < 3:
                    messagebox.showinfo("Trial Info", f"")
                else:
                    messagebox.showwarning("Trial Expired", "You have used all free trials. Subscribe to continue.")
                
        # === Single PDF sealing ===
        else:
            base_name = os.path.splitext(os.path.basename(self.pdf_path))[0]
            default_name = f"sealed_{base_name}.pdf"
            save_path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF Files", "*.pdf")],
                initialfile=default_name
            )
            if save_path:
                self._seal_and_save_pdf(self.pdf_path, save_path)
                self.reset_all()
                messagebox.showinfo("Success", f"PDF saved: {save_path}")
                # Only increment trial count if not subscribed
                if not self.subscription:
                    self.increment_trial_count()
                    self.update_trial_label()
                    if self.trial_count < 3:
                        messagebox.showinfo("Trial Info", f"You have {3 - self.trial_count} trial(s) left.")
                    else:
                        messagebox.showwarning("Trial Expired", "You have used all free trials. Subscribe to continue.")
def update_trial_count_on_server(user_id, count):
    import requests
    url = f"https://seal-827f7-default-rtdb.firebaseio.com/users/{user_id}/trial_count.json"
    response = requests.put(url, json=count)
    if response.status_code != 200:
        print("Failed to update trial count:", response.text)

def check_for_updates(current_version="1.0"):
    """Check for app updates on Firebase"""
    try:
        update_data = db.child("app_versions").child("latest").get().val()
        if update_data:
            latest_version = update_data.get("version")
            if latest_version and latest_version > current_version:
                response = messagebox.askyesno(
                    "Update Available",
                    f"Version {latest_version} is available. Would you like to download it now?",
                    parent=root  # Use your root window variable here
                )
                if response:
                    webbrowser.open(update_data.get("url"))
                elif update_data.get("mandatory"):
                    messagebox.showwarning(
                        "Mandatory Update",
                        "This update contains critical fixes. The app will now close.",
                        parent=root
                    )
                    sys.exit()
    except Exception as e:
        print("Update check failed:", e)
def start_main_app():
    main_root = tk.Tk()
    app = ProfessionalSealApp(main_root)
    
    # ✅ Refresh status before proceeding
    app.refresh_subscription_status()
    if not app.can_use_app():
        app.show_subscription_plans()
    if not app.subscription and app.trial_count >= 3:
        app.show_subscription_plans()
        messagebox.showwarning("Access Denied", "You have used all your free trials.\nPlease subscribe to continue.")
    elif not app.subscription:
        app.show_subscription_plans()
    main_root.mainloop()

if __name__ == "__main__":
    root = tk.Tk()
    auth = AuthWindow(root, on_success=lambda: start_main_app() if ProfessionalSealApp.check_updates_before_start(None) else None)
    root.mainloop()