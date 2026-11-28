import os
import tkinter as tk
from tkinter import messagebox

BG = "#E8EEF2"
HEADER = "#3A5A78"
ACCENT = "#D97724"
BOX = "#FFFFFF"
TEXT = "#1D2935"

LINE = "-" * 46


def findFile(name):
    # check the script folder first, then the resources folder one level up
    here = os.path.dirname(os.path.abspath(__file__))
    places = [
        os.path.join(here, name),
        os.path.join(here, "..", "A1 - Resources", name),
        os.path.join(here, "A1 - Resources", name),
    ]
    for path in places:
        if os.path.exists(path):
            return os.path.normpath(path)
    return None


def loadStudents(path):
    students = []
    with open(path, "r", encoding="utf-8-sig") as f:
        lines = f.read().splitlines()

    # line 1 is only the count, so I just count the records I actually read
    for line in lines[1:]:
        parts = line.strip().split(",")
        if len(parts) != 6:
            continue
        try:
            students.append({
                "code": int(parts[0]),
                "name": parts[1].strip(),
                "cw": [int(parts[2]), int(parts[3]), int(parts[4])],
                "exam": int(parts[5]),
            })
        except ValueError:
            continue
    return students


def saveStudents(path, students):
    with open(path, "w", encoding="utf-8") as f:
        f.write(str(len(students)) + "\n")
        rows = []
        for s in students:
            rows.append(f"{s['code']},{s['name']},{s['cw'][0]},{s['cw'][1]},{s['cw'][2]},{s['exam']}")
        f.write("\n".join(rows))


def totalMarks(s):
    # three coursework marks plus the exam, so out of 160
    return sum(s["cw"]) + s["exam"]


def percentage(s):
    return totalMarks(s) / 160 * 100


def gradeFor(pct):
    if pct >= 70:
        return "A"
    if pct >= 60:
        return "B"
    if pct >= 50:
        return "C"
    if pct >= 40:
        return "D"
    return "F"


def formatRecord(s):
    pct = percentage(s)
    return (f"Student Name: {s['name']}\n"
            f"Student Number: {s['code']}\n"
            f"Total Coursework Mark: {sum(s['cw'])} / 60\n"
            f"Exam Mark: {s['exam']} / 100\n"
            f"Overall Percentage: {pct:.1f}%\n"
            f"Grade: {gradeFor(pct)}\n")


class StudentManager:
    def __init__(self, root):
        self.root = root
        root.title("Student Manager")
        root.configure(bg=BG)
        root.geometry("920x620")

        self.path = findFile("studentMarks.txt")
        self.students = []
        if self.path is None:
            messagebox.showerror("File not found",
                                 "Could not find studentMarks.txt.\n"
                                 "Put it next to student_manager.py or in the A1 - Resources folder.\n"
                                 "A new file will be created if you add students.")
            self.path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "studentMarks.txt")
        else:
            self.students = loadStudents(self.path)

        self.build_screen()
        self.show(f"Welcome to the Student Manager.\n\nLoaded {len(self.students)} student records.\n"
                  "Pick an option from the menu on the left.")

    def build_screen(self):
        header = tk.Frame(self.root, bg=HEADER)
        header.pack(fill="x")
        tk.Label(header, text="Student Manager", font=("Helvetica", 18, "bold"),
                 bg=HEADER, fg="white", pady=10).pack()

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True)

        menu = tk.Frame(body, bg=HEADER, padx=10, pady=10)
        menu.pack(side="left", fill="y")

        options = [
            ("1. View all student records", self.view_all),
            ("2. View individual student record", self.view_one),
            ("3. Show highest total score", self.show_highest),
            ("4. Show lowest total score", self.show_lowest),
            ("5. Sort student records", self.sort_records),
            ("6. Add a student record", self.add_student),
            ("7. Delete a student record", self.delete_student),
            ("8. Update a student record", self.update_student),
        ]
        for text, command in options:
            tk.Button(menu, text=text, command=command, width=30, anchor="w",
                      bg=ACCENT, fg="white", activebackground="#B8601A",
                      activeforeground="white", font=("Helvetica", 11, "bold"),
                      relief="flat", padx=8, pady=6, cursor="hand2").pack(pady=4)

        outputFrame = tk.Frame(body, bg=BG, padx=10, pady=10)
        outputFrame.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(outputFrame)
        scrollbar.pack(side="right", fill="y")
        self.output = tk.Text(outputFrame, wrap="word", bg=BOX, fg=TEXT,
                              font=("Consolas", 11), padx=12, pady=12,
                              yscrollcommand=scrollbar.set, state="disabled")
        self.output.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.output.yview)

    def show(self, text):
        # the box is read only so I unlock it just while writing
        self.output.config(state="normal")
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, text)
        self.output.config(state="disabled")
        self.output.yview_moveto(0)

    def show_records(self, heading, records, summary=False):
        text = heading + "\n" + "=" * 46 + "\n\n"
        for s in records:
            text += formatRecord(s) + LINE + "\n\n"

        if summary:
            count = len(self.students)
            # careful not to divide by zero if the class is empty
            average = sum(percentage(s) for s in self.students) / count if count else 0
            text += f"Number of students in the class: {count}\n"
            text += f"Average percentage mark: {average:.1f}%\n"
        self.show(text)

    def save(self):
        try:
            saveStudents(self.path, self.students)
            return True
        except OSError as error:
            messagebox.showerror("Save failed", f"Could not write to studentMarks.txt:\n{error}")
            return False

    def need_students(self):
        if not self.students:
            messagebox.showinfo("No records", "There are no student records loaded.")
            return False
        return True

    def find_student(self, text):
        # numbers match the student code, anything else matches the name
        text = text.strip()
        if text.isdigit():
            for s in self.students:
                if s["code"] == int(text):
                    return s
            return None
        lowered = text.lower()
        for s in self.students:
            if s["name"].lower() == lowered:
                return s
        for s in self.students:
            if lowered in s["name"].lower():
                return s
        return None

    def make_dialog(self, title):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg=BG, padx=20, pady=15)
        win.transient(self.root)
        win.resizable(False, False)
        win.wait_visibility()
        win.grab_set()
        return win

    def dialog_button(self, parent, text, command):
        return tk.Button(parent, text=text, command=command, bg=ACCENT, fg="white",
                         activebackground="#B8601A", activeforeground="white",
                         font=("Helvetica", 10, "bold"), relief="flat", padx=14, pady=4,
                         cursor="hand2")

    def pick_student(self, title):
        if not self.need_students():
            return None

        result = {"student": None}
        win = self.make_dialog(title)

        tk.Label(win, text="Choose a student from the list:", bg=BG, fg=TEXT).pack(anchor="w")
        options = [f"{s['code']} - {s['name']}" for s in self.students]
        choice = tk.StringVar(value=options[0])
        menu = tk.OptionMenu(win, choice, *options)
        menu.config(width=32, bg=BOX, fg=TEXT)
        menu.pack(pady=(3, 12))

        tk.Label(win, text="Or type a name or student number:", bg=BG, fg=TEXT).pack(anchor="w")
        entry = tk.Entry(win, width=34)
        entry.pack(pady=(3, 12))

        def confirm():
            typed = entry.get().strip()
            if typed:
                found = self.find_student(typed)
                if found is None:
                    messagebox.showwarning("Not found", "No student matches that name or number.", parent=win)
                    return
            else:
                code = int(choice.get().split(" - ")[0])
                found = self.find_student(str(code))
            result["student"] = found
            win.destroy()

        row = tk.Frame(win, bg=BG)
        row.pack()
        self.dialog_button(row, "OK", confirm).pack(side="left", padx=5)
        self.dialog_button(row, "Cancel", win.destroy).pack(side="left", padx=5)

        self.root.wait_window(win)
        return result["student"]

    def parse_mark(self, text, label, high):
        try:
            mark = int(text)
        except ValueError:
            return None, f"{label} must be a whole number."
        if not 0 <= mark <= high:
            return None, f"{label} must be between 0 and {high}."
        return mark, None

    def validate_student(self, values, ignoreCode=None):
        codeText, name, cw1, cw2, cw3, examText = values

        if not codeText.isdigit() or not 1000 <= int(codeText) <= 9999:
            return None, "Student number must be a whole number between 1000 and 9999."
        code = int(codeText)

        for s in self.students:
            if s["code"] == code and code != ignoreCode:
                return None, "That student number is already being used."

        if name == "":
            return None, "Name can't be empty."
        if "," in name:
            # a comma would break the csv format in the file
            return None, "Name can't contain a comma."

        marks = []
        for text, label in ((cw1, "Coursework 1"), (cw2, "Coursework 2"), (cw3, "Coursework 3")):
            mark, error = self.parse_mark(text, label, 20)
            if error:
                return None, error
            marks.append(mark)

        exam, error = self.parse_mark(examText, "Exam mark", 100)
        if error:
            return None, error

        return {"code": code, "name": name, "cw": marks, "exam": exam}, None

    def student_form(self, title, existing=None):
        result = {"student": None}
        win = self.make_dialog(title)

        labels = ["Student number (1000-9999)", "Name", "Coursework 1 (0-20)",
                  "Coursework 2 (0-20)", "Coursework 3 (0-20)", "Exam mark (0-100)"]
        entries = []
        for i, label in enumerate(labels):
            tk.Label(win, text=label, bg=BG, fg=TEXT).grid(row=i, column=0, sticky="w", pady=4)
            entry = tk.Entry(win, width=28)
            entry.grid(row=i, column=1, padx=(10, 0), pady=4)
            entries.append(entry)

        # when updating, start with the current values filled in
        if existing:
            current = [existing["code"], existing["name"], *existing["cw"], existing["exam"]]
            for entry, value in zip(entries, current):
                entry.insert(0, str(value))

        def submit():
            values = [e.get().strip() for e in entries]
            ignore = existing["code"] if existing else None
            student, error = self.validate_student(values, ignore)
            if error:
                messagebox.showwarning("Invalid input", error, parent=win)
                return
            result["student"] = student
            win.destroy()

        row = tk.Frame(win, bg=BG)
        row.grid(row=len(labels), column=0, columnspan=2, pady=(12, 0))
        self.dialog_button(row, "Save", submit).pack(side="left", padx=5)
        self.dialog_button(row, "Cancel", win.destroy).pack(side="left", padx=5)

        self.root.wait_window(win)
        return result["student"]

    def view_all(self):
        if not self.need_students():
            return
        self.show_records("ALL STUDENT RECORDS", self.students, summary=True)

    def view_one(self):
        student = self.pick_student("View student record")
        if student:
            self.show_records("STUDENT RECORD", [student])

    def show_highest(self):
        if not self.need_students():
            return
        best = max(totalMarks(s) for s in self.students)
        # more than one student can tie for the top spot
        winners = [s for s in self.students if totalMarks(s) == best]
        self.show_records(f"HIGHEST TOTAL SCORE ({best} / 160)", winners)

    def show_lowest(self):
        if not self.need_students():
            return
        worst = min(totalMarks(s) for s in self.students)
        losers = [s for s in self.students if totalMarks(s) == worst]
        self.show_records(f"LOWEST TOTAL SCORE ({worst} / 160)", losers)

    def sort_records(self):
        if not self.need_students():
            return

        win = self.make_dialog("Sort student records")
        keyVar = tk.StringVar(value="Overall percentage")
        orderVar = tk.StringVar(value="Ascending")

        tk.Label(win, text="Sort by:", bg=BG, fg=TEXT, font=("Helvetica", 10, "bold")).pack(anchor="w")
        for name in ("Overall percentage", "Name", "Student number"):
            tk.Radiobutton(win, text=name, variable=keyVar, value=name, bg=BG, fg=TEXT,
                           activebackground=BG).pack(anchor="w")

        tk.Label(win, text="Order:", bg=BG, fg=TEXT, font=("Helvetica", 10, "bold")).pack(anchor="w", pady=(10, 0))
        for name in ("Ascending", "Descending"):
            tk.Radiobutton(win, text=name, variable=orderVar, value=name, bg=BG, fg=TEXT,
                           activebackground=BG).pack(anchor="w")

        chosen = {}

        def confirm():
            chosen["key"] = keyVar.get()
            chosen["order"] = orderVar.get()
            win.destroy()

        row = tk.Frame(win, bg=BG)
        row.pack(pady=(12, 0))
        self.dialog_button(row, "Sort", confirm).pack(side="left", padx=5)
        self.dialog_button(row, "Cancel", win.destroy).pack(side="left", padx=5)

        self.root.wait_window(win)
        if not chosen:
            return

        keys = {
            "Overall percentage": percentage,
            "Name": lambda s: s["name"].lower(),
            "Student number": lambda s: s["code"],
        }
        descending = chosen["order"] == "Descending"
        # sorted() makes a new list so the order in the file doesn't change
        ordered = sorted(self.students, key=keys[chosen["key"]], reverse=descending)
        self.show_records(f"SORTED BY {chosen['key'].upper()} ({chosen['order'].upper()})",
                          ordered, summary=True)

    def add_student(self):
        student = self.student_form("Add a student record")
        if not student:
            return
        self.students.append(student)
        if self.save():
            self.show_records("STUDENT ADDED AND SAVED", [student])

    def delete_student(self):
        student = self.pick_student("Delete a student record")
        if not student:
            return
        sure = messagebox.askyesno("Confirm delete",
                                   f"Delete {student['name']} ({student['code']})?\nThis can't be undone.")
        if not sure:
            return
        self.students.remove(student)
        if self.save():
            self.show(f"Deleted {student['name']} ({student['code']}).\n\n"
                      f"There are now {len(self.students)} students in the class.")

    def update_student(self):
        student = self.pick_student("Update a student record")
        if not student:
            return
        updated = self.student_form("Update student record", existing=student)
        if not updated:
            return
        # change the existing dictionary so it keeps its place in the list
        student.update(updated)
        if self.save():
            self.show_records("STUDENT UPDATED AND SAVED", [student])


if __name__ == "__main__":
    root = tk.Tk()
    StudentManager(root)
    root.mainloop()