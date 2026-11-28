import tkinter as tk
import random

BG = "#DCE8DC"
CARD = "#FFFFFF"
PRIMARY = "#2F5D46"
SECONDARY = "#A3BFA8"
TEXT = "#1B2A22"

TOTAL_QUESTIONS = 10

# level number > (name, smallest number, biggest number)
LEVELS = {
    1: ("Easy", 1, 9),
    2: ("Moderate", 10, 99),
    3: ("Advanced", 1000, 9999),
}


def makeButton(parent, text, command, primary=True):
    colour = PRIMARY if primary else SECONDARY
    fg = "white" if primary else TEXT
    return tk.Button(parent, text=text, command=command, bg=colour, fg=fg,
                     activebackground=colour, font=("Helvetica", 12, "bold"),
                     relief="flat", padx=18, pady=6, cursor="hand2")


def displayMenu(parent, levelVar, startCommand):
    # builds the difficulty menu card and gives the frame back so the app can show it
    menu = tk.Frame(parent, bg=CARD, padx=40, pady=30)
    tk.Label(menu, text="MATHS QUIZ", font=("Helvetica", 20, "bold"),
             bg=CARD, fg=TEXT).pack()
    tk.Label(menu, text="DIFFICULTY LEVEL", font=("Helvetica", 13),
             bg=CARD, fg=TEXT).pack(pady=(10, 12))

    for number, (name, low, high) in LEVELS.items():
        tk.Radiobutton(menu, text=f"{number}. {name}", variable=levelVar, value=number,
                       bg=CARD, fg=TEXT, selectcolor=SECONDARY, activebackground=CARD,
                       font=("Helvetica", 13)).pack(anchor="w", pady=3)

    makeButton(menu, "Start Quiz", startCommand).pack(pady=(20, 0))
    return menu


def randomInt(level):
    # pick the min and max for the chosen level then roll a number between them
    name, low, high = LEVELS[level]
    return random.randint(low, high)


def decideOperation():
    return random.choice(["+", "-"])


def displayProblem(questionLabel, answerEntry, num1, op, num2):
    # show the question, wipe the old answer and work out what the right answer is
    questionLabel.config(text=f"{num1} {op} {num2} =")
    answerEntry.delete(0, tk.END)
    answerEntry.focus_set()
    if op == "+":
        return num1 + num2
    return num1 - num2


def isCorrect(userAnswer, correctAnswer, attempt, feedbackLabel):
    # first go is worth 10, second go is worth 5
    if userAnswer == correctAnswer:
        points = 10 if attempt == 1 else 5
        feedbackLabel.config(text=f"Correct! +{points} points", fg=PRIMARY)
        return True

    if attempt == 1:
        feedbackLabel.config(text="Not quite, try again!", fg="#9E2A2B")
    else:
        feedbackLabel.config(text=f"Wrong again, the answer was {correctAnswer}", fg="#9E2A2B")
    return False


def displayResults(score, scoreLabel, gradeLabel):
    # score is out of 100 so the grade bands are just the score itself
    if score > 90:
        grade = "A+"
    elif score > 80:
        grade = "A"
    elif score > 70:
        grade = "B"
    elif score > 60:
        grade = "C"
    elif score > 50:
        grade = "D"
    else:
        grade = "F"

    scoreLabel.config(text=f"Your Final Score: {score} / 100")
    gradeLabel.config(text=f"Your Grade: {grade}")
    return grade


class QuizApp:
    def __init__(self, root):
        self.root = root
        root.title("Maths Quiz")
        root.configure(bg=BG)
        root.geometry("520x460")

        self.level = tk.IntVar(value=1)
        self.score = 0
        self.questionNumber = 0
        self.attempt = 1
        self.answer = 0

        self.menuFrame = displayMenu(root, self.level, self.start_quiz)
        self.build_quiz_frame()
        self.build_results_frame()
        self.show_frame(self.menuFrame)

    def show_frame(self, frame):
        for f in (self.menuFrame, self.quizFrame, self.resultsFrame):
            f.pack_forget()
        frame.pack(expand=True)

    def build_quiz_frame(self):
        self.quizFrame = tk.Frame(self.root, bg=CARD, padx=40, pady=30)

        self.progressLabel = tk.Label(self.quizFrame, text="", font=("Helvetica", 12),
                                      bg=CARD, fg=TEXT)
        self.progressLabel.pack()

        self.questionLabel = tk.Label(self.quizFrame, text="", font=("Helvetica", 30, "bold"),
                                      bg=CARD, fg=TEXT)
        self.questionLabel.pack(pady=15)

        self.answerEntry = tk.Entry(self.quizFrame, font=("Helvetica", 20), width=10,
                                    justify="center", bg="#F4F8F4", fg=TEXT, relief="solid")
        self.answerEntry.pack()
        # pressing enter does the same as clicking submit
        self.answerEntry.bind("<Return>", lambda event: self.submit_answer())

        makeButton(self.quizFrame, "Submit", self.submit_answer).pack(pady=15)

        self.feedbackLabel = tk.Label(self.quizFrame, text="", font=("Helvetica", 12),
                                      bg=CARD, fg=TEXT, wraplength=380, height=2)
        self.feedbackLabel.pack()

        self.scoreLabel = tk.Label(self.quizFrame, text="Score: 0", font=("Helvetica", 12, "bold"),
                                   bg=CARD, fg=TEXT)
        self.scoreLabel.pack(pady=(5, 0))

    def build_results_frame(self):
        self.resultsFrame = tk.Frame(self.root, bg=CARD, padx=40, pady=30)

        tk.Label(self.resultsFrame, text="Quiz Complete!", font=("Helvetica", 22, "bold"),
                 bg=CARD, fg=TEXT).pack(pady=(0, 15))

        self.finalScoreLabel = tk.Label(self.resultsFrame, text="", font=("Helvetica", 15),
                                        bg=CARD, fg=TEXT)
        self.finalScoreLabel.pack()

        self.gradeLabel = tk.Label(self.resultsFrame, text="", font=("Helvetica", 15, "bold"),
                                   bg=CARD, fg=PRIMARY)
        self.gradeLabel.pack(pady=8)

        tk.Label(self.resultsFrame, text="Would you like to play again?",
                 font=("Helvetica", 12), bg=CARD, fg=TEXT).pack(pady=(15, 10))

        row = tk.Frame(self.resultsFrame, bg=CARD)
        row.pack()
        makeButton(row, "Play Again", lambda: self.show_frame(self.menuFrame)).pack(side="left", padx=6)
        makeButton(row, "Quit", self.root.destroy, primary=False).pack(side="left", padx=6)

    def start_quiz(self):
        self.score = 0
        self.questionNumber = 0
        self.scoreLabel.config(text="Score: 0")
        self.feedbackLabel.config(text="")
        self.show_frame(self.quizFrame)
        self.next_question()

    def next_question(self):
        self.questionNumber += 1
        if self.questionNumber > TOTAL_QUESTIONS:
            displayResults(self.score, self.finalScoreLabel, self.gradeLabel)
            self.show_frame(self.resultsFrame)
            return

        self.attempt = 1
        level = self.level.get()
        num1 = randomInt(level)
        num2 = randomInt(level)
        op = decideOperation()
        self.progressLabel.config(text=f"Question {self.questionNumber} of {TOTAL_QUESTIONS}")
        self.answer = displayProblem(self.questionLabel, self.answerEntry, num1, op, num2)
   
    def submit_answer(self):
        text = self.answerEntry.get().strip()
        try:
            userAnswer = int(text)
        except ValueError:
            # not a number so don't use up their attempt
            self.feedbackLabel.config(text="Please type a whole number (negatives are fine).", fg="#9E2A2B")
            return

        if isCorrect(userAnswer, self.answer, self.attempt, self.feedbackLabel):
            self.score += 10 if self.attempt == 1 else 5
            self.scoreLabel.config(text=f"Score: {self.score}")
            self.next_question()
        elif self.attempt == 1:
            self.attempt = 2
            self.answerEntry.delete(0, tk.END)
        else:
            # second wrong answer, 0 points and move on
            self.next_question()


if __name__ == "__main__":
    root = tk.Tk()
    QuizApp(root)
    root.mainloop()