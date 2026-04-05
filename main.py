import json
import csv
import os
from datetime import datetime

ALLOWED_NAME_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-' ")
ALLOWED_FORMATS = {"txt", "csv", "json"}

STATES = [
    (0, 15, "Flourishing", "Your emotional state is excellent."),
    (16, 30, "Content", "You are doing well."),
    (31, 45, "Mildly Distressed", "Some strain detected."),
    (46, 55, "Moderately Distressed", "Consider support."),
    (56, 65, "Significantly Distressed", "Needs attention."),
    (66, 75, "Severely Distressed", "Professional help advised."),
    (76, 80, "Critical State", "Immediate support recommended."),
]


def load_questions(filepath="questions.json"):
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)["questions"]


def validate_name(name):
    return len(name) > 0 and all(c in ALLOWED_NAME_CHARS for c in name)


def validate_date_of_birth(dob):
    try:
        datetime.strptime(dob, "%d/%m/%Y")
        return True
    except:
        return False


def validate_student_id(sid):
    return sid.isdigit() and len(sid) > 0


def calculate_result(scores):
    total = sum(scores)
    avg = total / len(scores) if scores else 0

    for min_v, max_v, label, desc in STATES:
        if min_v <= total <= max_v:
            return total, avg, label, desc

    return total, avg, "Unknown", ""


def save_result(fmt, user_info, result, scores):
    os.makedirs("results", exist_ok=True)
    path = f"results/{user_info['student_id']}_result.{fmt}"

    total, avg, label, desc = result

    if fmt == "txt":
        with open(path, "w") as f:
            f.write(f"{user_info}\n{result}\n{scores}")

    elif fmt == "csv":
        with open(path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Total", total])
            writer.writerow(["Average", avg])

    elif fmt == "json":
        with open(path, "w") as f:
            json.dump({
                "user": user_info,
                "result": result,
                "scores": scores
            }, f, indent=2)

    return path



def run_cli():
    print("--- CLI MODE ---")

    while True:
        surname = input("Surname: ")
        if validate_name(surname):
            break
        print("Invalid surname. Please use only allowed characters.")

    while True:
        given = input("Given name: ")
        if validate_name(given):
            break
        print("Invalid given name. Please use only allowed characters.")

    while True:
        dob = input("DOB (DD/MM/YYYY): ")
        if validate_date_of_birth(dob):
            break
        print("Invalid Date of Birth. Please use DD/MM/YYYY format.")

    while True:
        sid = input("Student ID: ")
        if validate_student_id(sid):
            break
        print("Invalid Student ID. Must be numerical.")

    while True:
        fmt = input(f"Save format ({'/'.join(ALLOWED_FORMATS)}): ")
        if fmt in ALLOWED_FORMATS:
            break
        print(f"Invalid format. Choose from: {', '.join(ALLOWED_FORMATS)}")

    questions = load_questions()
    scores = []

    for q in questions:
        print(q["text"])
        for i, opt in enumerate(q["options"]):
            print(i+1, opt["label"])

        while True:
            try:
                choice = int(input("Choice: ")) - 1
                if 0 <= choice < len(q["options"]):
                    scores.append(q["options"][choice]["score"])
                    break
                else:
                    print("Invalid choice. Please select a valid option number.")
            except ValueError:
                print("Invalid input. Please enter a valid number.")

    result = calculate_result(scores)
    print("Result:", result)

    user_info = {
        "surname": surname,
        "given_name": given,
        "dob": dob,
        "student_id": sid
    }
    path = save_result(fmt, user_info, result, scores)
    print(f"Result saved to {path}")

def run_streamlit():
    import streamlit as st

    st.title("Survey")

    if "answers" not in st.session_state:
        st.session_state.answers = {}

    surname = st.text_input("Surname")
    given = st.text_input("Given name")
    dob = st.text_input("DOB (DD/MM/YYYY)")
    sid = st.text_input("Student ID")
    fmt = st.selectbox("Save format", list(ALLOWED_FORMATS))

    questions = load_questions()

    for i, q in enumerate(questions):
        options = [o["label"] for o in q["options"]]

        choice = st.radio(q["text"], options, key=i)

        for opt in q["options"]:
            if opt["label"] == choice:
                st.session_state.answers[i] = opt["score"]

    if st.button("Submit"):
        if not validate_name(surname):
            st.error("Invalid surname")
        elif not validate_name(given):
            st.error("Invalid given name")
        elif not validate_date_of_birth(dob):
            st.error("Invalid DOB (Must be DD/MM/YYYY)")
        elif not validate_student_id(sid):
            st.error("Invalid Student ID (Must be numerical)")
        else:
            scores = [st.session_state.answers.get(i, 0) for i in range(len(questions))]
            result = calculate_result(scores)
            st.write("Result:", result)

            user_info = {
                "surname": surname,
                "given_name": given,
                "dob": dob,
                "student_id": sid
            }
            path = save_result(fmt, user_info, result, scores)
            st.success(f"Result saved to {path}")

if __name__ == "__main__":
    mode = input("Run mode (cli/streamlit): ")

    if mode == "cli":
        run_cli()
    else:
        run_streamlit()