# Face Detection Attendance System

This system uses facial recognition to record and manage attendance automatically.

## Features
- Face detection and recognition
- Real-time attendance tracking
- User-friendly GUI
- Attendance export to CSV
- Timestamp recording
- Error handling and logging
- Automatic directory creation

## Setup

### Prerequisites
1. Install Python 3.8 or higher
2. **For Windows users**: Install Visual Studio Build Tools and CMake:
   - Download Visual Studio Build Tools from Microsoft
   - Install CMake from cmake.org
   - Add CMake to your PATH

### Installation
1. **Option 1: Using pip (requires CMake)**:
   ```
   pip install -r requirements.txt
   ```

2. **Option 2: If CMake installation fails, use conda**:
   ```
   conda install -c conda-forge dlib
   pip install face-recognition opencv-python pandas pillow customtkinter
   ```

3. **Option 3: Pre-compiled wheels (recommended for Windows)**:
   ```
   pip install opencv-python pandas pillow customtkinter
   pip install --no-dependencies face-recognition
   pip install dlib-binary
   ```

### Running the Application
Simply run:
```
python main.py
```

The system will:
- Automatically create required directories
- Load any existing face models
- Start the GUI interface

## Directory Structure
- `main.py`: Main application file
- `face_detector.py`: Face detection and recognition logic
- `attendance_manager.py`: Attendance recording and management
- `gui.py`: User interface
- `known_faces/`: Directory containing reference face images
- `attendance_records/`: Directory containing attendance CSV files 