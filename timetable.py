import streamlit as st
import pandas as pd
import random

# Constants
CSV_MIME_TYPE = "text/csv"
TIME_SLOTS = ['8:00', '9:00', '10:00', '11:00', '12:00', '1:00', '2:00', '3:00']
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']  # Exclude Saturday and Sunday

@st.cache_data
def load_data(uploaded_file):
    """Load CSV data and ensure correct column names."""
    data = pd.read_csv(uploaded_file)
    data.columns = data.columns.str.strip()  # Clean up any leading/trailing spaces in column names
    return data

def create_blank_timetable():
    """Create an empty timetable with 'Free' periods."""
    return pd.DataFrame(index=DAYS, columns=TIME_SLOTS).fillna("Free")

def assign_subjects(teacher_subjects):
    """Assign subjects ensuring 3 free periods each day."""
    timetable_schedule = []

    for _ in DAYS:  # Replace 'day' with '_', as it's not used in the loop
        # Ensure 3 free periods per day
        free_periods = random.sample(TIME_SLOTS, 3)  # Randomly choose 3 time slots for 'Free'
        assigned_subjects = [f"{row['SubjectName']} ({row['Section']}, {row['Year']})" for _, row in teacher_subjects.iterrows()]
        
        # Fill time slots with subjects and free periods
        day_schedule = ['Free' if time in free_periods else assigned_subjects.pop(0) for time in TIME_SLOTS]
        timetable_schedule.extend(day_schedule)
        
    return timetable_schedule

def generate_teacher_timetable(data):
    """Generate a single timetable per teacher covering all sections."""
    teacher_timetables = {}

    # Iterate over unique faculty members in the data
    for faculty_id in data['FacultyID'].unique():
        faculty_data = data[data['FacultyID'] == faculty_id]
        teacher_name = faculty_data['FacultyName'].iloc[0]
        
        # Create blank timetable
        timetable = create_blank_timetable()
        assigned_schedule = assign_subjects(faculty_data)

        index = 0
        for day in DAYS:
            for time in TIME_SLOTS:
                timetable.loc[day, time] = assigned_schedule[index]
                index += 1

        teacher_timetables[teacher_name] = timetable

    return teacher_timetables

def main():
    st.title("📅 Teacher's Timetable Generator (Monday to Friday)")

    st.sidebar.header("📤 Upload Data")
    uploaded_file = st.sidebar.file_uploader("Upload Faculty and Subject Data (CSV)", type=["csv"])

    if uploaded_file:
        # Load the CSV data
        data = load_data(uploaded_file)

        if 'FacultyID' not in data.columns or 'FacultyName' not in data.columns or 'SubjectName' not in data.columns or 'Section' not in data.columns or 'Year' not in data.columns:
            st.error("❌ Error: The CSV file is missing required columns!")
            return

        # Generate the timetables
        teacher_timetables = generate_teacher_timetable(data)

        for teacher, timetable in teacher_timetables.items():
            st.write(f"### 📖 Timetable for {teacher}")
            st.dataframe(timetable)

            # Download option
            timetable_csv = timetable.to_csv(index=True).encode('utf-8')
            st.download_button(f"Download {teacher}'s Timetable", timetable_csv, f"{teacher}_timetable.csv", CSV_MIME_TYPE)

if __name__ == "__main__":
    main()
