import csv
import os

class ReportService:
    @staticmethod
    def generate_student_txt_report(student, grades, avg, attendance_pct):
        os.makedirs("reports", exist_ok=True)
        filename = f"reports/report_{student.username}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"STUDENT PROGRESS REPORT\n")
            f.write("="*30 + "\n")
            f.write(f"Student: {student.full_name}\n")
            f.write(f"Average Grade: {avg:.2f}\n")
            f.write(f"Attendance: {attendance_pct:.1f}%\n")
            f.write("-" * 30 + "\n")
            f.write("Detailed Grades:\n")
            for g in grades:
                f.write(f"- {g.subject}: {g.grade} ({g.date})\n")
        return filename

    @staticmethod
    def generate_admin_csv_summary(users, user_repo):
        os.makedirs("reports", exist_ok=True)
        filename = "reports/system_summary.csv"
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Username", "Full Name", "Role"])
            for u in users:
                writer.writerow([u.id, u.username, u.full_name, u.role])
        return filename