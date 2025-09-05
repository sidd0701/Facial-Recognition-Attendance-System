import cv2
import numpy as np
import os
import pickle
from PIL import Image

class FaceDetectorOpenCV:
    def __init__(self):
        # Load the Haar cascade for face detection
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Initialize face recognizer
        self.face_recognizer = cv2.face.LBPHFaceRecognizer_create()
        
        self.known_face_names = []
        self.known_face_ids = []
        self.next_face_id = 0
        
        # Files to store the trained model and names
        self.model_file = "face_model.yml"
        self.names_file = "face_names.pkl"
        
        self.load_known_faces()

    def load_known_faces(self):
        """Load known faces from the known_faces directory."""
        known_faces_dir = "known_faces"
        
        # Create directory if it doesn't exist
        if not os.path.exists(known_faces_dir):
            os.makedirs(known_faces_dir)
            print(f"Created directory: {known_faces_dir}")
            return
        
        # Load existing model and names if they exist
        if os.path.exists(self.model_file) and os.path.exists(self.names_file):
            try:
                self.face_recognizer.read(self.model_file)
                with open(self.names_file, 'rb') as f:
                    data = pickle.load(f)
                    self.known_face_names = data['names']
                    self.known_face_ids = data['ids']
                    self.next_face_id = max(self.known_face_ids) + 1 if self.known_face_ids else 0
                print(f"Loaded existing model with {len(self.known_face_names)} faces")
                return
            except Exception as e:
                print(f"Error loading existing model: {e}")
        
        # Train new model from images in directory
        try:
            faces = []
            labels = []
            
            for filename in os.listdir(known_faces_dir):
                if filename.endswith((".jpg", ".jpeg", ".png")):
                    path = os.path.join(known_faces_dir, filename)
                    name = os.path.splitext(filename)[0]
                    
                    # Load and process image
                    image = cv2.imread(path)
                    if image is not None:
                        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                        
                        # Detect faces in the image
                        face_locations = self.face_cascade.detectMultiScale(
                            gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
                        )
                        
                        for (x, y, w, h) in face_locations:
                            face_roi = gray[y:y+h, x:x+w]
                            # Resize face to standard size
                            face_roi = cv2.resize(face_roi, (100, 100))
                            faces.append(face_roi)
                            labels.append(self.next_face_id)
                            
                        if len(face_locations) > 0:
                            self.known_face_names.append(name)
                            self.known_face_ids.append(self.next_face_id)
                            self.next_face_id += 1
                            print(f"Loaded face for: {name}")
                        else:
                            print(f"No face found in: {filename}")
            
            # Train the recognizer if we have faces
            if faces:
                self.face_recognizer.train(faces, np.array(labels))
                self.save_model()
                print(f"Trained model with {len(faces)} face samples")
            else:
                print("No faces found to train")
                
        except Exception as e:
            print(f"Error loading known faces: {e}")

    def save_model(self):
        """Save the trained model and face names."""
        try:
            self.face_recognizer.write(self.model_file)
            with open(self.names_file, 'wb') as f:
                pickle.dump({
                    'names': self.known_face_names,
                    'ids': self.known_face_ids
                }, f)
        except Exception as e:
            print(f"Error saving model: {e}")

    def add_known_face(self, image_path, name):
        """Add a new known face to the system."""
        try:
            if not os.path.exists(image_path):
                print(f"Image file not found: {image_path}")
                return False
                
            image = cv2.imread(image_path)
            if image is None:
                print(f"Could not load image: {image_path}")
                return False
                
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            print(f"Image loaded successfully: {image.shape}, Gray: {gray.shape}")
            
            # Try multiple detection parameters for better results
            face_locations = None
            detection_params = [
                {'scaleFactor': 1.05, 'minNeighbors': 3, 'minSize': (20, 20)},  # More sensitive
                {'scaleFactor': 1.1, 'minNeighbors': 5, 'minSize': (30, 30)},   # Default
                {'scaleFactor': 1.2, 'minNeighbors': 3, 'minSize': (40, 40)},   # Less sensitive
                {'scaleFactor': 1.1, 'minNeighbors': 3, 'minSize': (20, 20)},   # Relaxed
            ]
            
            for i, params in enumerate(detection_params):
                face_locations = self.face_cascade.detectMultiScale(gray, **params)
                print(f"Detection attempt {i+1} with {params}: Found {len(face_locations)} faces")
                if len(face_locations) > 0:
                    break
            
            if len(face_locations) > 0:
                # Take the first detected face
                (x, y, w, h) = face_locations[0]
                face_roi = gray[y:y+h, x:x+w]
                face_roi = cv2.resize(face_roi, (100, 100))
                
                # Update the recognizer with the new face
                if hasattr(self.face_recognizer, 'update'):
                    self.face_recognizer.update([face_roi], np.array([self.next_face_id]))
                else:
                    # Retrain with all faces
                    faces = [face_roi]
                    labels = [self.next_face_id]
                    
                    # Load existing training data if available
                    if os.path.exists(self.model_file):
                        # For simplicity, we'll retrain from scratch
                        # In production, you might want to keep training data
                        pass
                    
                    self.face_recognizer.train(faces, np.array(labels))
                
                self.known_face_names.append(name)
                self.known_face_ids.append(self.next_face_id)
                self.next_face_id += 1
                
                self.save_model()
                return True
            else:
                print(f"No face found in image: {image_path}")
                return False
                
        except Exception as e:
            print(f"Error adding face {name}: {e}")
            return False

    def process_frame(self, frame):
        """Process a video frame and return recognized faces."""
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces with more sensitive parameters for real-time
            face_locations = self.face_cascade.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=3, minSize=(40, 40), maxSize=(300, 300)
            )
            
            face_names = []
            
            for (x, y, w, h) in face_locations:
                # Extract face region
                face_roi = gray[y:y+h, x:x+w]
                face_roi = cv2.resize(face_roi, (100, 100))
                
                name = "Unknown"
                
                # Only try recognition if we have trained the model
                if len(self.known_face_names) > 0:
                    try:
                        # Predict using the face recognizer
                        label, confidence = self.face_recognizer.predict(face_roi)
                        
                        # Lower confidence means better match
                        # Typical threshold is around 50-100
                        if confidence < 80 and label in self.known_face_ids:
                            name_idx = self.known_face_ids.index(label)
                            name = self.known_face_names[name_idx]
                    except Exception as e:
                        print(f"Error in face recognition: {e}")
                
                face_names.append(name)
            
            # Convert OpenCV rectangles to the format expected by other parts
            face_locations_formatted = [(y, x+w, y+h, x) for (x, y, w, h) in face_locations]
            
            return face_locations_formatted, face_names
            
        except Exception as e:
            print(f"Error processing frame: {e}")
            return [], []

    def draw_results(self, frame, face_locations, face_names):
        """Draw boxes and labels on the frame."""
        try:
            for (top, right, bottom, left), name in zip(face_locations, face_names):
                # Choose color based on recognition
                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                
                # Draw rectangle around face
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                
                # Draw label background
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                
                # Draw label text
                cv2.putText(frame, name, (left + 6, bottom - 6), 
                           cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
            
            return frame
        except Exception as e:
            print(f"Error drawing results: {e}")
            return frame
