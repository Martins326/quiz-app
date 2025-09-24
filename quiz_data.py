import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import time
import random
import requests
import html  # To decode HTML entities from API responses

# ---------------- Fetch Quiz Data from API ---------------- #
def fetch_quiz_data(amount=20, category=None, difficulty=None):
    """
    Fetches quiz questions from Open Trivia DB API.
    :param amount: number of questions
    :param category: category ID (optional)
    :param difficulty: 'easy', 'medium', or 'hard' (optional)
    :return: list of dicts with question, choices, answer
    """
    base_url = "https://opentdb.com/api.php"
    params = {"amount": amount, "type": "multiple"}  # multiple-choice only
    if category:
        params["category"] = category
    if difficulty:
        params["difficulty"] = difficulty

    response = requests.get(base_url, params=params)
    data = response.json()

    quiz_list = []
    for item in data["results"]:
        question = html.unescape(item["question"])  # decode HTML entities
        correct_answer = html.unescape(item["correct_answer"])
        incorrect_answers = [html.unescape(ans) for ans in item["incorrect_answers"]]
        choices = incorrect_answers + [correct_answer]
        random.shuffle(choices)

        quiz_list.append({
            "question": question,
            "choices": choices,
            "answer": correct_answer
        })
    return quiz_list


# ---------------- Quiz Application ---------------- #
class QuizApp:
    def __init__(self, root, quiz_data):
        self.root = root
        self.root.title("Quiz App")
        self.root.geometry("800x700")
        self.root.resizable(False, False)

        # Background image
        self.bg_image = Image.open("quiz_app_background.jfif")  # Replace with your image path
        self.bg_image = self.bg_image.resize((800, 700), Image.Resampling.LANCZOS)
        self.bg_photo = ImageTk.PhotoImage(self.bg_image)

        self.canvas = tk.Canvas(self.root, width=800, height=700)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.create_image(0, 0, anchor="nw", image=self.bg_photo)

        # Quiz state
        self.quiz_data = quiz_data
        self.question_index = 0
        self.score = 0
        self.start_time = None
        self.time_elapsed = 0
        self.selected_answer = None

        # Main frame
        self.main_frame = tk.Frame(self.root, bg="#ffffff", bd=5, relief="flat", width=800, height=550)
        self.main_frame.pack_propagate(False)
        self.main_frame.place(x=10, y=10)

        # Welcome screen
        self.title_label = tk.Label(self.main_frame, text="Welcome to the Quiz!", font=("Arial", 20, "bold"),
                                    bg="#ffffff", fg="#333")
        self.title_label.pack(pady=50)

        self.start_button = tk.Button(self.main_frame, text="Start Quiz", font=("Arial", 14),
                                      bg="#FF5733", fg="white", relief="flat",
                                      width=20, height=2, command=self.show_instructions, cursor="hand2")
        self.start_button.pack(pady=20)

    # ---------------- Screens ---------------- #
    def show_instructions(self):
        self.start_button.pack_forget()
        self.title_label.config(text=f"You will answer {len(self.quiz_data)} questions.\nGood luck!")

        self.enter_button = tk.Button(self.main_frame, text="Enter Quiz", font=("Arial", 14),
                                      bg="#FF1493", fg="white", relief="flat",
                                      width=20, height=2, command=self.confirm_enter_quiz, cursor="hand2")
        self.enter_button.pack(pady=20)

    def confirm_enter_quiz(self):
        confirmation_popup = tk.Toplevel(self.root)
        confirmation_popup.title("Confirm Quiz Entry")
        confirmation_popup.geometry("400x200")

        label = tk.Label(confirmation_popup, text="Are you sure you want to enter the quiz?",
                         font=("Arial", 14), pady=20)
        label.pack()

        button_frame = tk.Frame(confirmation_popup)
        button_frame.pack(pady=20)

        enter_button = tk.Button(button_frame, text="Enter", font=("Arial", 12),
                                 bg="#4CAF50", fg="white", relief="flat",
                                 width=10, height=2,
                                 command=lambda: self.start_quiz(confirmation_popup), cursor="hand2")
        enter_button.grid(row=0, column=0, padx=10)

        quit_button = tk.Button(button_frame, text="Quit", font=("Arial", 12),
                                bg="#FF5733", fg="white", relief="flat",
                                width=10, height=2,
                                command=self.quit_quiz, cursor="hand2")
        quit_button.grid(row=0, column=1, padx=10)

    def quit_quiz(self):
        self.root.quit()

    def start_quiz(self, confirmation_popup):
        confirmation_popup.destroy()
        self.start_time = time.time()
        self.display_question()

    # ---------------- Quiz Flow ---------------- #
    def display_question(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

        question = self.quiz_data[self.question_index]
        question_text = f"Q{self.question_index + 1}. {question['question']}"

        self.question_label = tk.Label(self.main_frame, text=question_text, font=("Arial", 16, "bold"),
                                       bg="#ffffff", fg="#222", wraplength=700, justify="left")
        self.question_label.pack(pady=20)

        self.choice_frame = tk.Frame(self.main_frame, bg="#ffffff")
        self.choice_frame.pack(pady=10)

        button_style = {"font": ("Arial", 12, "bold"), "bg": "#8A2BE2", "fg": "white",
                        "relief": "flat", "width": 20, "height": 2}

        self.choice_buttons = []
        for idx, choice in enumerate(question["choices"]):
            button = tk.Button(self.choice_frame, text=choice, **button_style,
                               command=lambda c=choice: self.check_answer(c))
            button.grid(row=idx, column=0, pady=5, padx=10, sticky="ew")
            self.choice_buttons.append(button)

        self.next_button = tk.Button(self.main_frame, text="Next", font=("Arial", 12, "bold"),
                                     bg="#FF8C00", fg="white", relief="flat",
                                     width=15, height=2, state="disabled",
                                     command=self.next_question, cursor="hand2")
        self.next_button.pack(pady=20)

    def check_answer(self, chosen_answer):
        self.selected_answer = chosen_answer
        question = self.quiz_data[self.question_index]

        for btn in self.choice_buttons:
            btn.config(state="disabled")

        if chosen_answer == question["answer"]:
            self.score += 1
            for btn in self.choice_buttons:
                if btn.cget("text") == chosen_answer:
                    btn.config(bg="green")
        else:
            for btn in self.choice_buttons:
                if btn.cget("text") == chosen_answer:
                    btn.config(bg="red")
                if btn.cget("text") == question["answer"]:
                    btn.config(bg="green")

        self.next_button.config(state="normal")

    def next_question(self):
        self.question_index += 1
        if self.question_index < len(self.quiz_data):
            self.display_question()
        else:
            self.show_score()

    def show_score(self):
        self.time_elapsed = time.time() - self.start_time
        minutes, seconds = divmod(int(self.time_elapsed), 60)
        time_str = f"{minutes} minutes and {seconds} seconds"

        for widget in self.main_frame.winfo_children():
            widget.destroy()

        result_text = f"Quiz Completed!\n\nYour final score: {self.score}/{len(self.quiz_data)}\nTime taken: {time_str}"
        result_label = tk.Label(self.main_frame, text=result_text, font=("Arial", 18, "bold"),
                                bg="#ffffff", fg="#333", justify="center")
        result_label.pack(pady=100)

        exit_button = tk.Button(self.main_frame, text="Exit", font=("Arial", 14),
                                bg="#FF5733", fg="white", relief="flat",
                                width=15, height=2, command=self.root.quit, cursor="hand2")
        exit_button.pack(pady=20)


# ---------------- Run App ---------------- #
if __name__ == "__main__":
    quiz_data = fetch_quiz_data(amount=20, difficulty="medium")  # change amount/difficulty if you like
    root = tk.Tk()
    app = QuizApp(root, quiz_data)
    root.mainloop()
