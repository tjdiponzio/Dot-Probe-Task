import tkinter as tk
import time
import random

# --- Configuration ---
# (Left Word, Right Word, Probe Location, Condition)
stimuli_pool = [
    ("Painful", "Neutral", "left", "Negative Prime"),
    ("Painful", "Neutral", "right", "Neutral Prime"),
    ("Agony", "Normal", "right", "Neutral Prime"),
    ("Agony", "Normal", "left", "Negative Prime"),
    ("Hurt", "Stable", "left", "Negative Prime"),
    ("Hurt", "Stable", "right", "Neutral Prime"),
    ("Sting", "Steady", "right", "Neutral Prime"),
    ("Sting", "Steady", "left", "Negative Prime"),
    ("Depressed", "Average", "left", "Negative Prime"),
    ("Depressed", "Average", "right", "Neutral Prime"),
    ("Gloomy", "Regular", "right", "Neutral Prime"),
    ("Gloomy", "Regular", "left", "Negative Prime"),

    ("Neutral", "Painful", "left", "Negative Prime"),
    ("Neutral", "Painful", "right", "Neutral Prime"),
    ("Normal", "Agony", "right", "Neutral Prime"),
    ("Normal", "Agony", "left", "Negative Prime"),
    ("Stable", "Hurt", "left", "Negative Prime"),
    ("Stable", "Hurt", "right", "Neutral Prime"),
    ("Steady", "Sting", "right", "Neutral Prime"),
    ("Steady", "Sting", "left", "Negative Prime"),
    ("Average", "Depressed", "left", "Negative Prime"),
    ("Average", "Depressed", "right", "Neutral Prime"),
    ("Regular", "Gloomy", "right", "Neutral Prime"),
    ("Regular", "Gloomy", "left", "Negative Prime"),
]

KEY_MAP = {
    'a': 'left', '4': 'left', 'kp_4': 'left',
    'l': 'right', '6': 'right', 'kp_6': 'right'
}

# Shuffle trials
trials = stimuli_pool[:]
random.shuffle(trials)


class DotProbeTask:
    def __init__(self, root):
        self.root = root
        self.root.title("Dot Probe Task")
        self.root.geometry("1000x800")
        self.root.configure(bg="white")

        self.results = []
        self.trial_index = 0
        self.start_time = 0
        self.experiment_started = False
        self.is_accepting_input = False
        self.can_respond = False
        self.showing_results = False

        # Warning Label
        self.warning_label = tk.Label(
            root, text="WAIT FOR THE DOT (*)\nDO NOT PRESS DURING WORDS",
            fg="red", bg="white", font=("Arial", 14, "bold")
        )
        self.warning_label.pack(side="top", pady=20)
        self.warning_label.pack_forget()

        # Instructions
        self.status_text = tk.Label(
            root, text="DOT PROBE TASK\n\n1. Focus on the cross (+)\n"
                       "2. Words will appear (DO NOT PRESS YET)\n"
                       "3. When the dot (*) appears, identify its side.\n\n"
                       "LEFT: [A] or [4] | RIGHT: [L] or [6]\n\n"
                       "Press [Q] or [0] to End and see Results\n\n"
                       "Press SPACE to Begin",
            fg="black", bg="white", font=("Arial", 18), justify="center"
        )
        self.status_text.pack(side="top", pady=(100, 20))

        self.canvas = tk.Canvas(root, width=800, height=400, bg="white", highlightthickness=0)
        self.canvas.pack(expand=True)

        self.root.bind("<Key>", self.process_keypress)

    def process_keypress(self, event):
        key = event.char.lower()
        keysym = event.keysym.lower()

        if key in ['q', '0'] or keysym in ['kp_0']:
            self.show_results()
            return

        if not self.experiment_started:
            if keysym == 'space' or key == ' ':
                self.experiment_started = True
                self.status_text.pack_forget()
                self.warning_label.pack(side="top", pady=20)
                self.run_next_trial()
            return

        if self.is_accepting_input and self.can_respond:
            user_choice = KEY_MAP.get(key) or KEY_MAP.get(keysym)
            if user_choice:
                rt = (time.time() - self.start_time) * 1000
                _, _, correct_loc, condition = trials[self.trial_index]

                accuracy = 1 if user_choice == correct_loc else 0
                self.results.append((condition, rt, accuracy))

                self.is_accepting_input = False
                self.can_respond = False
                self.canvas.delete("all")
                self.trial_index += 1
                self.root.after(500, self.run_next_trial)

    def run_next_trial(self):
        if self.trial_index >= len(trials) or self.showing_results:
            self.show_results()
            return

        self.can_respond = False
        self.canvas.delete("all")
        # Fixation Cross
        self.canvas.create_text(400, 200, text="+", font=("Arial", 40), fill="black")
        self.root.after(500, self.show_stimuli)

    def show_stimuli(self):
        if self.showing_results or not self.canvas.winfo_exists(): return

        # Pulls Left Word and Right Word from your tuples
        left_w, right_w, _, _ = trials[self.trial_index]
        self.canvas.delete("all")

        # Draw both words
        self.canvas.create_text(200, 200, text=left_w, font=("Arial", 30), fill="black")
        self.canvas.create_text(600, 200, text=right_w, font=("Arial", 30), fill="black")

        self.can_respond = False
        self.root.after(500, self.show_probe)

    def show_probe(self):
        if self.showing_results or not self.canvas.winfo_exists(): return

        _, _, loc, _ = trials[self.trial_index]
        self.canvas.delete("all")

        # Position dot based on 'left' or 'right' in your tuple
        x_pos = 200 if loc == 'left' else 600
        self.canvas.create_text(x_pos, 200, text="*", font=("Arial", 60, "bold"), fill="blue")

        self.start_time = time.time()
        self.is_accepting_input = True
        self.can_respond = True

    def show_results(self):
        if self.showing_results: return
        self.showing_results = True

        # Clean up UI
        try:
            self.warning_label.destroy()
            self.canvas.destroy()
            self.status_text.destroy()
        except:
            pass

        res_frame = tk.Frame(self.root, bg="white")
        res_frame.pack(expand=True, fill="both")

        tk.Label(res_frame, text="TASK SUMMARY", font=("Arial", 24, "bold"), bg="white").pack(pady=20)

        for cond in ["Negative Prime", "Neutral Prime"]:
            data = [r for r in self.results if r[0] == cond]
            correct_rts = [r[1] for r in data if r[2] == 1]
            avg_rt = sum(correct_rts) / len(correct_rts) if correct_rts else 0
            acc = (sum(r[2] for r in data) / len(data) * 100) if data else 0

            row = f"{cond}: Avg RT = {avg_rt:.2f}ms | Acc = {acc:.1f}% ({len(data)} trials)"
            tk.Label(res_frame, text=row, font=("Courier", 14), bg="white").pack(pady=5)

        tk.Label(res_frame, text=f"Total Progress: {self.trial_index}/{len(trials)} trials completed",
                 font=("Arial", 10), bg="white", fg="gray").pack(pady=10)

        tk.Button(res_frame, text="EXIT PROGRAM", command=self.root.destroy,
                  bg="black", fg="white", padx=20).pack(pady=20)


if __name__ == "__main__":
    root = tk.Tk()
    app = DotProbeTask(root)
    root.mainloop()