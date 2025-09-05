import customtkinter as ctk
import cv2
from PIL import Image, ImageTk
import tkinter as tk
from datetime import datetime
import os

class AttendanceSystemGUI:
    def __init__(self, face_detector, attendance_manager):
        self.face_detector = face_detector
        self.attendance_manager = attendance_manager
        
        self.window = ctk.CTk()
        self.window.title("Face Detection Attendance System")
        self.window.geometry("1200x800")
        
        # Configure grid
        self.window.grid_rowconfigure(0, weight=1)
        self.window.grid_columnconfigure(1, weight=1)
        
        # Create frames
        self.create_sidebar()
        self.create_main_frame()
        
        self.cap = None
        self.is_camera_running = False
        
    def create_sidebar(self):
        sidebar = ctk.CTkFrame(self.window, width=200, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_rowconfigure(4, weight=1)
        
        logo_label = ctk.CTkLabel(sidebar, text="Attendance\nSystem", 
                                 font=ctk.CTkFont(size=20, weight="bold"))
        logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.start_button = ctk.CTkButton(sidebar, text="Start Camera", 
                                        command=self.toggle_camera)
        self.start_button.grid(row=1, column=0, padx=20, pady=10)
        
        add_face_button = ctk.CTkButton(sidebar, text="Add New Face", 
                                      command=self.show_add_face_dialog)
        add_face_button.grid(row=2, column=0, padx=20, pady=10)
        
        export_button = ctk.CTkButton(sidebar, text="Export Attendance", 
                                    command=self.export_attendance)
        export_button.grid(row=3, column=0, padx=20, pady=10)
        
    def create_main_frame(self):
        main_frame = ctk.CTkFrame(self.window)
        main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        # Video frame
        self.video_label = ctk.CTkLabel(main_frame, text="")
        self.video_label.grid(row=0, column=0, padx=10, pady=10)
        
        # Attendance list
        attendance_frame = ctk.CTkFrame(main_frame)
        attendance_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        
        attendance_label = ctk.CTkLabel(attendance_frame, text="Today's Attendance",
                                      font=ctk.CTkFont(size=16, weight="bold"))
        attendance_label.pack(pady=10)
        
        self.attendance_text = tk.Text(attendance_frame, height=20, width=30)
        self.attendance_text.pack(padx=10, pady=10)
        self.update_attendance_list()
        
    def update_attendance_list(self):
        self.attendance_text.delete(1.0, tk.END)
        df = self.attendance_manager.get_attendance_record()
        if not df.empty:
            self.attendance_text.insert(tk.END, df.to_string())
            
    def show_add_face_dialog(self):
        dialog = ctk.CTkInputDialog(text="Enter person's name:", title="Add New Face")
        name = dialog.get_input()
        if name:
            self.add_new_face(name)
            
    def add_new_face(self, name):
        try:
            # Create known_faces directory if it doesn't exist
            if not os.path.exists("known_faces"):
                os.makedirs("known_faces")
                
            if self.cap is None or not self.cap.isOpened():
                self.cap = cv2.VideoCapture(0)
                if not self.cap.isOpened():
                    self.show_message("Error", "Could not access camera")
                    return
            
            # Take multiple frames and try to find the best one with a face
            best_frame = None
            face_found = False
            
            print(f"Attempting to add face for: {name}")
            
            for attempt in range(10):  # Try 10 frames
                ret, frame = self.cap.read()
                if ret:
                    # Test if this frame has a face
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                    
                    # Try sensitive detection parameters
                    faces = face_cascade.detectMultiScale(
                        gray, scaleFactor=1.05, minNeighbors=3, minSize=(20, 20)
                    )
                    
                    print(f"Attempt {attempt + 1}: Found {len(faces)} faces")
                    
                    if len(faces) > 0:
                        best_frame = frame
                        face_found = True
                        print(f"Face found on attempt {attempt + 1}!")
                        break
                else:
                    print(f"Failed to capture frame on attempt {attempt + 1}")
                    
            if best_frame is not None:
                file_path = os.path.join("known_faces", f"{name}.jpg")
                cv2.imwrite(file_path, best_frame)
                print(f"Saved image to: {file_path}")
                
                if self.face_detector.add_known_face(file_path, name):
                    self.show_message("Success", f"Face added for {name}! Face was detected successfully.")
                else:
                    if face_found:
                        self.show_message("Warning", f"Image saved but face recognition training may have failed. Check console for details.")
                    else:
                        self.show_message("Error", "No face detected in any of the captured frames. Please ensure:\n1. You're facing the camera\n2. Good lighting\n3. Face is clearly visible")
                        if os.path.exists(file_path):
                            os.remove(file_path)
            else:
                self.show_message("Error", "Could not capture any frames from camera")
                
        except Exception as e:
            print(f"Exception in add_new_face: {e}")
            self.show_message("Error", f"Failed to add face: {e}")
                
    def show_message(self, title, message):
        dialog = ctk.CTkInputDialog(text=message, title=title)
        dialog.after(2000, dialog.destroy)
        
    def toggle_camera(self):
        if self.is_camera_running:
            self.is_camera_running = False
            self.start_button.configure(text="Start Camera")
            if self.cap is not None:
                self.cap.release()
                self.cap = None
        else:
            try:
                self.cap = cv2.VideoCapture(0)
                if not self.cap.isOpened():
                    self.show_message("Error", "Could not open camera")
                    return
                self.is_camera_running = True
                self.start_button.configure(text="Stop Camera")
                self.update_camera()
            except Exception as e:
                self.show_message("Error", f"Camera initialization failed: {e}")
            
    def update_camera(self):
        if self.is_camera_running and self.cap is not None:
            try:
                ret, frame = self.cap.read()
                if ret:
                    face_locations, face_names = self.face_detector.process_frame(frame)
                    frame = self.face_detector.draw_results(frame, face_locations, face_names)
                    
                    # Mark attendance for recognized faces
                    for name in face_names:
                        if self.attendance_manager.mark_attendance(name):
                            self.update_attendance_list()
                    
                    # Convert frame to PhotoImage
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    image = Image.fromarray(frame)
                    image = image.resize((640, 480))
                    photo = ImageTk.PhotoImage(image=image)
                    self.video_label.configure(image=photo)
                    self.video_label.image = photo
                else:
                    print("Failed to read frame from camera")
                    
            except Exception as e:
                print(f"Error in camera update: {e}")
                
            self.window.after(10, self.update_camera)
            
    def export_attendance(self):
        export_file = self.attendance_manager.export_attendance()
        if export_file:
            self.show_message("Success", f"Attendance exported to {export_file}")
        else:
            self.show_message("Error", "No attendance records to export")
            
    def run(self):
        self.window.mainloop()
        if self.cap is not None:
            self.cap.release() 