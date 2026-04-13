import tkinter as tk
import time
import random
import os
import sys
from PIL import Image, ImageTk


# --- EXE Path Helper ---
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


# --- Configuration ---
# Define your pools here. The script will pair these randomly.
THREAT_IMAGES = ("t1.png", "t2.png", "t3.png", "t4.png", "t5.png", "t6.png")
NEUTRAL_IMAGES = ("n1.png", "n2.png", "n3.png", "n4.png", "n5.png", "n6.png")

KEY_MAP = {'a': 'left', '4': 'left', 'kp_4': 'left', 'l': 'right', '6': 'right', 'kp_6': 'right'}
IMAGE_SIZE = (250, 250)
TIMEOUT_MS = 2000


def generate_trials():
    """Dynamically creates trials by pairing images from the two pools."""
    temp_trials = []

    # Convert to lists to shuffle
    t_list = list(THREAT_IMAGES)
    n_list = list(NEUTRAL_IMAGES)

    # We want to show all images. Let's ensure we have equal lengths or loop the shorter one.
    random.shuffle(t_list)
    random.shuffle(n_list)

    for i in range(len(t_list)):
        t_img = t_list[i]
        n_img = n_list[i]

        # To maintain research validity, we need to balance:
        # 1. Threat on Left vs Right
        # 2. Probe on Threat (Congruent) vs Neutral (Incongruent)

        # Variant A: Threat Left, Probe Left (Threat Prime/Congruent)
        temp_trials.append((t_img, n_img, "left", "Threat Prime"))
        # Variant B: Threat Left, Probe Right (Neutral Prime/Incongruent)
        temp_trials.append((t_img, n_img, "right", "Neutral Prime"))
        # Variant C: Neutral Left, Threat Right, Probe Right (Threat Prime/Congruent)
        temp_trials.append((n_img, t_img, "right", "Threat Prime"))
        # Variant D: Neutral Left, Threat Right, Probe Left (Neutral Prime/Incongruent)
        temp_trials.append((n_img, t_img, "left", "Neutral Prime"))

    random.shuffle(temp_trials)
    return temp_trials


# Generate the randomized trial list
trials = generate_trials()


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
        self.timer_id = None

        self.image_cache = {}

        self.warning_label = tk.Label(root, text="WAIT FOR THE DOT (●)\n"
                                                 "DO NOT PRESS DURING IMAGES",
                                      fg="red", bg="white", font=("Arial", 14, "bold"))
        self.warning_label.pack(side="top", pady=20)
        self.warning_label.pack_forget()

        self.status_text = tk.Label(root, text="DOT PROBE TASK\n\nRespond within 2 seconds of the dot appearing.\n\n"
                                               "Respond to the dot (●) location.\n"
                                               "You will see 2 stimuli the dot will appear\n"
                                               "where one of the stimuli was.\n\n"
                                               "LEFT: [A] or [4] or [RED] | RIGHT: [L] or [6] or [GREEN]\n\n"
                                               "Press SPACE to Begin",
                                    fg="black", bg="white", font=("Arial", 18), justify="center")
        self.status_text.pack(side="top", pady=(100, 20))

        self.canvas = tk.Canvas(root, width=800, height=500, bg="white", highlightthickness=0)
        self.canvas.pack(expand=True)

        self.root.bind("<Key>", self.process_keypress)

    def get_image(self, filename):
        if filename not in self.image_cache:
            path = resource_path(filename)
            img = Image.open(path)
            img = img.resize(IMAGE_SIZE, Image.Resampling.LANCZOS)
            self.image_cache[filename] = ImageTk.PhotoImage(img)
        return self.image_cache[filename]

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
            choice = KEY_MAP.get(key) or KEY_MAP.get(keysym)
            if choice:
                self.handle_response(choice)

    def handle_response(self, user_choice):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        rt = (time.time() - self.start_time) * 1000
        _, _, correct_loc, condition = trials[self.trial_index]
        accuracy = 1 if user_choice == correct_loc else 0

        self.results.append((condition, rt, accuracy))
        self.next_step()

    def handle_timeout(self):
        self.timer_id = None
        _, _, _, condition = trials[self.trial_index]
        self.results.append((condition, TIMEOUT_MS, 0))
        self.next_step()

    def next_step(self):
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
        self.canvas.create_text(400, 250, text="+", font=("Arial", 40), fill="black")
        self.root.after(500, self.show_stimuli)

    def show_stimuli(self):
        if self.showing_results: return
        left_img_file, right_img_file, _, _ = trials[self.trial_index]
        self.canvas.delete("all")

        try:
            self.canvas.create_image(200, 250, image=self.get_image(left_img_file))
            self.canvas.create_image(600, 250, image=self.get_image(right_img_file))
        except Exception as e:
            print(f"Error loading {left_img_file} or {right_img_file}: {e}")

        self.root.after(500, self.show_probe)

    def show_probe(self):
        if self.showing_results: return
        _, _, loc, _ = trials[self.trial_index]
        self.canvas.delete("all")
        x_pos = 200 if loc == 'left' else 600
        self.canvas.create_text(x_pos, 250, text="●", font=("Arial", 60, "bold"), fill="blue")

        self.start_time = time.time()
        self.is_accepting_input = True
        self.can_respond = True
        self.timer_id = self.root.after(TIMEOUT_MS, self.handle_timeout)

    def show_results(self):
        if self.showing_results: return
        self.showing_results = True
        if self.timer_id: self.root.after_cancel(self.timer_id)

        self.warning_label.destroy()
        self.canvas.destroy()
        self.status_text.destroy()

        res_frame = tk.Frame(self.root, bg="white")
        res_frame.pack(expand=True, fill="both")
        tk.Label(res_frame, text="TASK SUMMARY", font=("Arial", 24, "bold"), bg="white").pack(pady=20)

        for cond in ["Threat Prime", "Neutral Prime"]:
            data = [r for r in self.results if r[0] == cond]
            correct_data = [r for r in data if r[2] == 1]
            avg_rt = sum(r[1] for r in correct_data) / len(correct_data) if correct_data else 0
            acc = (sum(r[2] for r in data) / len(data) * 100) if data else 0
            tk.Label(res_frame, text=f"{cond}: Avg RT = {avg_rt:.2f}ms | Acc = {acc:.1f}%",
                     font=("Courier", 14), bg="white").pack(pady=5)

        tk.Button(res_frame, text="EXIT", command=self.root.destroy, bg="black", fg="white", padx=20).pack(pady=20)


if __name__ == "__main__":
    root = tk.Tk()
    app = DotProbeTask(root)
    root.mainloop()