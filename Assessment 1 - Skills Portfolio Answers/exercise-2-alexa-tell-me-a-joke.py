import os
import random
import tkinter as tk
from tkinter import messagebox

BG = "#F3EFE6"
CARD = "#FFFDF9"
PRIMARY = "#2B4C7E"
PUNCHLINE = "#9E2A2B"
MAIN_TEXT = "#1F2421"


def findFile(name):
    # look next to this script first, then in the resources folder one level up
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


def loadJokes(path):
    jokes = []
    with open(path, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if "?" not in line:
                continue
            # split on the first ? only, then put it back on the setup
            setup, punchline = line.split("?", 1)
            jokes.append((setup + "?", punchline))
    return jokes


class JokeApp:
    def __init__(self, root, jokes):
        self.root = root
        self.jokes = jokes
        self.current = None

        root.title("Alexa Tell Me A Joke")
        root.configure(bg=BG)
        root.geometry("560x420")

        card = tk.Frame(root, bg=CARD, padx=25, pady=25,
                        highlightbackground="#D8D0BF", highlightthickness=1)
        card.pack(expand=True, fill="both", padx=25, pady=25)

        self.setupLabel = tk.Label(card, text="I'm Alexa, I will tell you a joke.",
                                   font=("Georgia", 15), bg=CARD, fg=MAIN_TEXT,
                                   wraplength=440, justify="center")
        self.setupLabel.pack(pady=(10, 10), expand=True)

        self.punchLabel = tk.Label(card, text="", font=("Georgia", 15, "italic"),
                                   bg=CARD, fg=PUNCHLINE, wraplength=440, justify="center")
        self.punchLabel.pack(pady=(0, 15), expand=True)

        self.tellButton = self.make_button(card, "Alexa tell me a Joke", self.tell_joke)
        self.tellButton.pack(fill="x", pady=3)

        self.punchButton = self.make_button(card, "Show Punchline", self.show_punchline)
        self.punchButton.pack(fill="x", pady=3)
        # nothing to reveal until a joke has been picked
        self.punchButton.config(state="disabled")

        self.nextButton = self.make_button(card, "Next Joke", self.tell_joke)
        self.nextButton.pack(fill="x", pady=3)

        self.quitButton = self.make_button(card, "Quit", root.destroy)
        self.quitButton.pack(fill="x", pady=3)

    def make_button(self, parent, text, command):
        return tk.Button(parent, text=text, command=command, bg=PRIMARY, fg="white",
                         activebackground=PRIMARY, activeforeground="white",
                         font=("Helvetica", 12, "bold"), relief="flat", pady=6,
                         cursor="hand2")

    def tell_joke(self):
        # avoid giving the same joke twice in a row where possible
        pool = [j for j in self.jokes if j is not self.current] or self.jokes
        self.current = random.choice(pool)
        self.setupLabel.config(text=self.current[0])
        self.punchLabel.config(text="")
        self.punchButton.config(state="normal")

    def show_punchline(self):
        if self.current is not None:
            self.punchLabel.config(text=self.current[1])
    
    def show_punchline(self):
        if self.current is None:
            return
        self.punchLabel.config(text=self.current[1])
        # grey the button out so it is clear the punchline is already showing
        self.punchButton.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    path = findFile("randomJokes.txt")

    if path is None:
        messagebox.showerror("File not found",
                             "Could not find randomJokes.txt.\n"
                             "Put it next to alexa_jokes.py or in the A1 - Resources folder.")
        root.destroy()
    else:
        jokes = loadJokes(path)
        if not jokes:
            messagebox.showerror("No jokes", "randomJokes.txt did not contain any jokes.")
            root.destroy()
        else:
            JokeApp(root, jokes)
            root.mainloop()