import pandas as pd
import os
from datetime import datetime

class AttendanceManager:
    def __init__(self):
        self.attendance_dir = "attendance_records"
        
        # Create directory if it doesn't exist
        if not os.path.exists(self.attendance_dir):
            os.makedirs(self.attendance_dir)
            print(f"Created directory: {self.attendance_dir}")
            
        self.current_date = datetime.now().strftime("%Y-%m-%d")
        self.attendance_file = os.path.join(self.attendance_dir, f"attendance_{self.current_date}.csv")
        self.recorded_attendance = set()
        self._initialize_attendance_file()

    def _initialize_attendance_file(self):
        """Initialize the attendance file if it doesn't exist."""
        try:
            if not os.path.exists(self.attendance_file):
                df = pd.DataFrame(columns=['Name', 'Time', 'Date'])
                df.to_csv(self.attendance_file, index=False)
                print(f"Created attendance file: {self.attendance_file}")
        except Exception as e:
            print(f"Error initializing attendance file: {e}")

    def mark_attendance(self, name):
        """Mark attendance for a person."""
        if name == "Unknown" or name in self.recorded_attendance:
            return False

        try:
            current_time = datetime.now().strftime("%H:%M:%S")
            
            df = pd.DataFrame({
                'Name': [name],
                'Time': [current_time],
                'Date': [self.current_date]
            })

            df.to_csv(self.attendance_file, mode='a', header=False, index=False)
            self.recorded_attendance.add(name)
            print(f"Marked attendance for: {name} at {current_time}")
            return True
        except Exception as e:
            print(f"Error marking attendance for {name}: {e}")
            return False

    def get_attendance_record(self):
        """Get the attendance record for the current date."""
        try:
            if os.path.exists(self.attendance_file):
                return pd.read_csv(self.attendance_file)
            return pd.DataFrame()
        except Exception as e:
            print(f"Error reading attendance record: {e}")
            return pd.DataFrame()

    def reset_daily_attendance(self):
        """Reset the attendance tracking for a new day."""
        self.current_date = datetime.now().strftime("%Y-%m-%d")
        self.attendance_file = os.path.join(self.attendance_dir, f"attendance_{self.current_date}.csv")
        self.recorded_attendance = set()
        self._initialize_attendance_file()

    def export_attendance(self, start_date=None, end_date=None):
        """Export attendance records between given dates."""
        all_records = []
        for filename in os.listdir(self.attendance_dir):
            if filename.startswith("attendance_") and filename.endswith(".csv"):
                file_date = filename.replace("attendance_", "").replace(".csv", "")
                if ((not start_date or file_date >= start_date) and 
                    (not end_date or file_date <= end_date)):
                    file_path = os.path.join(self.attendance_dir, filename)
                    df = pd.read_csv(file_path)
                    all_records.append(df)

        if all_records:
            combined_records = pd.concat(all_records)
            export_file = os.path.join(self.attendance_dir, "attendance_export.csv")
            combined_records.to_csv(export_file, index=False)
            return export_file
        return None 