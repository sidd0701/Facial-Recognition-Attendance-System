from face_detector import FaceDetectorOpenCV
from attendance_manager import AttendanceManager
from gui import AttendanceSystemGUI

def main():
    # Initialize components with OpenCV face detector
    face_detector = FaceDetectorOpenCV()
    attendance_manager = AttendanceManager()
    
    # Create and run GUI
    app = AttendanceSystemGUI(face_detector, attendance_manager)
    app.run()

if __name__ == "__main__":
    main()
