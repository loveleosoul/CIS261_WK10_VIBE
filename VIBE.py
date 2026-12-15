#Leo Bright
#CIS261
#WK10 VIBE Coding

import csv
import math
import os
import sys


STUDENT_FILE = "student_grades.txt"
STUDENT_FIELDS = (
    "name",
    "id",
    "test1",
    "test2",
    "test3",
    "average",
    "grade",
)


def calculate_average(scores):
    """Return the average of a student's test scores."""
    return sum(scores) / len(scores)


def calculate_letter_grade(average):
    """Return a letter grade based on the student's average."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def format_student_name(name):
    """Return a student name in last-name-first format."""
    name = name.strip()
    if not name or "," in name:
        return name

    name_parts = name.rsplit(maxsplit=1)
    if len(name_parts) == 1:
        return name
    return f"{name_parts[1]}, {name_parts[0]}"


def get_test_scores():
    """Prompt for exactly three test scores from 0 to 100."""
    scores = []
    for test_number in range(1, 4):
        while True:
            score_text = input(
                f"Enter Test {test_number} score (0-100): "
            ).strip()
            try:
                score = float(score_text)
            except ValueError:
                print("Please enter a valid number.")
                continue

            if not math.isfinite(score) or score < 0 or score > 100:
                print("Each test score must be between 0 and 100.")
                continue

            scores.append(score)
            break
    return scores


def save_test_scores(student, scores):
    student["test1"], student["test2"], student["test3"] = scores
    student["average"] = calculate_average(scores)
    student["grade"] = calculate_letter_grade(student["average"])


def display_student(student):
    print(
        f"{student['id']:<12} {format_student_name(student['name']):<24} "
        f"{student['test1']:>7.2f} {student['test2']:>7.2f} "
        f"{student['test3']:>7.2f} {student['average']:>8.2f} "
        f"{student['grade']:>6}"
    )


def display_students(students):
    if not students:
        print("No student records found.")
        return

    print(
        f"{'Student ID':<12} {'Name':<24} {'Test 1':>7} {'Test 2':>7} "
        f"{'Test 3':>7} {'Average':>8} {'Grade':>6}"
    )
    print("-" * 84)
    for student in students:
        display_student(student)


def display_class_statistics(students):
    if not students:
        print("No student records available for class statistics.")
        return

    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(
        student["average"] for student in students
    ) / len(students)

    print(
        f"Highest average: {highest['average']:.2f} "
        f"({format_student_name(highest['name'])})"
    )
    print(
        f"Lowest average:  {lowest['average']:.2f} "
        f"({format_student_name(lowest['name'])})"
    )
    print(f"Class average:   {class_average:.2f}")


def search_students_by_name(students):
    name_query = input("Enter a name to search for: ").strip().casefold()
    if not name_query:
        print("Search name cannot be blank.")
        return

    matches = [
        student for student in students
        if name_query in student["name"].casefold()
    ]
    if not matches:
        print("No matching students found.")
        return

    display_students(matches)


def load_students(filename=None):
    if filename is None:
        filename = STUDENT_FILE
    students = []
    try:
        with open(filename, newline="", encoding="utf-8") as file:
            reader = csv.reader(file, delimiter="|")
            if next(reader, None) != list(STUDENT_FIELDS):
                print(f"Could not load records: {filename} has an invalid header.")
                return students

            for line_number, row in enumerate(reader, start=2):
                if len(row) != len(STUDENT_FIELDS):
                    print(f"Skipping invalid record on line {line_number}.")
                    continue

                name, student_id = row[:2]
                try:
                    scores = [float(score) for score in row[2:5]]
                except ValueError:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue

                if (
                    not student_id
                    or not name
                    or any(
                        student["id"] == student_id for student in students
                    )
                    or any(
                        not math.isfinite(score) or score < 0 or score > 100
                        for score in scores
                    )
                ):
                    print(f"Skipping invalid record on line {line_number}.")
                    continue

                student = {"name": name, "id": student_id}
                save_test_scores(student, scores)
                students.append(student)
    except FileNotFoundError:
        print(
            f"No saved records found in {filename}; "
            "starting with an empty list."
        )
        return students
    except OSError as error:
        print(f"Could not read student records from {filename}: {error}")
        return students

    print(f"Loaded {len(students)} student record(s) from {filename}.")
    return students


def save_students(students, filename=None):
    if filename is None:
        filename = STUDENT_FILE
    try:
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file, delimiter="|")
            writer.writerow(STUDENT_FIELDS)
            for student in students:
                writer.writerow(
                    [
                        student["name"],
                        student["id"],
                        f"{student['test1']:.2f}",
                        f"{student['test2']:.2f}",
                        f"{student['test3']:.2f}",
                        f"{student['average']:.2f}",
                        student["grade"],
                    ]
                )
    except OSError as error:
        print(f"Could not save student records to {filename}: {error}")
        return False

    print(f"Saved {len(students)} student record(s) to {filename}.")
    return True


def get_menu_choice():
    prompt = "Choose an option (or press ESC to exit): "
    if not sys.stdin.isatty():
        return input(prompt).strip()

    if os.name == "nt":
        import msvcrt

        print(prompt, end="", flush=True)
        characters = []
        while True:
            character = msvcrt.getwch()
            if character == "\x1b":
                print()
                return "\x1b"
            if character in ("\r", "\n"):
                print()
                return "".join(characters).strip()
            if character == "\b":
                if characters:
                    characters.pop()
                    print("\b \b", end="", flush=True)
            else:
                characters.append(character)
                print(character, end="", flush=True)

    import termios
    import tty

    file_descriptor = sys.stdin.fileno()
    previous_settings = termios.tcgetattr(file_descriptor)
    characters = []
    try:
        tty.setraw(file_descriptor)
        print(prompt, end="", flush=True)
        while True:
            character = sys.stdin.read(1)
            if character == "\x1b":
                return "\x1b"
            if character in ("\r", "\n"):
                return "".join(characters).strip()
            if character in ("\x7f", "\b"):
                if characters:
                    characters.pop()
                    sys.stdout.write("\b \b")
                    sys.stdout.flush()
            else:
                characters.append(character)
                sys.stdout.write(character)
                sys.stdout.flush()
    finally:
        termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)
        print()


def add_student(students):
    name = input("Enter student name: ").strip()
    if not name:
        print("Student name cannot be blank.")
        return False

    student_id = input("Enter student ID: ").strip()
    if not student_id:
        print("Student ID cannot be blank.")
        return False
    if any(student["id"] == student_id for student in students):
        print("A student with that ID already exists.")
        return False

    student = {"name": name, "id": student_id}
    save_test_scores(student, get_test_scores())
    students.append(student)
    print("Student record added.")
    return True


def update_student(students):
    student_id = input("Enter the student ID to update: ").strip()
    student = next(
        (student for student in students if student["id"] == student_id),
        None,
    )
    if student is None:
        print("Student not found.")
        return False

    name = input(f"Enter student name [{student['name']}]: ").strip()
    if name:
        student["name"] = name
    save_test_scores(student, get_test_scores())
    print("Student record updated.")
    return True


def delete_student(students):
    student_id = input("Enter the student ID to delete: ").strip()
    student = next(
        (student for student in students if student["id"] == student_id),
        None,
    )
    if student is None:
        print("Student not found.")
        return False

    students.remove(student)
    print("Student record deleted.")
    return True


def main():
    students = load_students()
    menu = (
        "\nStudent Record Manager\n"
        "1. Add student\n"
        "2. Update student\n"
        "3. Delete student\n"
        "4. Display all students\n"
        "5. Display class statistics\n"
        "6. Search students by name\n"
        "7. Save student records\n"
        "Press ESC to exit\n"
    )

    while True:
        print(menu)
        choice = get_menu_choice()
        if choice == "\x1b":
            save_students(students)
            print("Goodbye.")
            break
        changed = False
        if choice == "1":
            changed = add_student(students)
        elif choice == "2":
            changed = update_student(students)
        elif choice == "3":
            changed = delete_student(students)
        elif choice == "4":
            display_students(students)
        elif choice == "5":
            display_class_statistics(students)
        elif choice == "6":
            search_students_by_name(students)
        elif choice == "7":
            save_students(students)
        else:
            print("Invalid choice. Select 1-7 or press ESC to exit.")
        if changed:
            save_students(students)


if __name__ == "__main__":
    main()
