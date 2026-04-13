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
IMAGES1 = ("w1.png", "w2.png", "w3.png", "w4.png", "w5.png", "w6.png")
IMAGES2 = ("m1.png", "m2.png", "m3.png", "m4.png", "m5.png", "m6.png")

# Added support for Space and numbers as requested in previous iterations
KEY_MAP = {
    'a': 'left', '4': 'left', 'kp_4': 'left',
    'l': 'right', '6': 'right', 'kp_6': 'right',
    'space': 'left', ' ': 'left', '5': 'right', 'kp_5': 'right'
}
QUIT_KEYS = {'q', '0', 'kp_0'}
IMAGE_SIZE = (250, 250)
TIMEOUT_MS = 1250
TOTAL_TRIALS_LIMIT = 30


def generate_trials(limit):
    temp_trials = []
    t_list = list(IMAGES1)
    n_list = list(IMAGES2)
    random.shuffle(t_list)
    random.shuffle(n_list)

    for i in range(min(len(t_list), len(n_list))):
        t_img, n_img = t_list[i], n_list[i]
        temp_trials.append((t_img, n_img, "left", "Prime1"))
        temp_trials.append((t_img, n_img, "right", "Prime2"))
        temp_trials.append((n_img, t_img, "right", "Prime1"))
        temp_trials.append((n_img, t_img, "left", "Prime2"))

    random.shuffle(temp_trials)
    return temp_trials[:limit]


trials = generate_trials(TOTAL_TRIALS_LIMIT)


class DotProbeTask:
    def __init__(self, root):
        self.root = root
        self.root.title("Dot Probe Task")
        self.root.geometry("1000x800")
        self.root.configure(bg="white")

        self.results = []
        self.trial_index = 0
        self.experiment_started = False
        self.is_accepting_input = False
        self.showing_results = False
        self.timer_id = None
        self.sequence_id = None  # Track the transition timers

        self.image_cache = {}

        self.warning_label = tk.Label(root, text="WAIT FOR THE DOT (●)\nDO NOT PRESS DURING IMAGES",
                                      fg="red", bg="white", font=("Arial", 14, "bold"))
        self.warning_label.pack(side="top", pady=20)
        self.warning_label.pack_forget()

        self.status_text = tk.Label(root, text=f"DOT PROBE TASK\n\nTotal Trials: {len(trials)}\n"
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
            try:
                path = resource_path(filename)
                img = Image.open(path)
                img = img.resize(IMAGE_SIZE, Image.Resampling.LANCZOS)
                self.image_cache[filename] = ImageTk.PhotoImage(img)
            except Exception as e:
                # Create a placeholder if image is missing to prevent crash
                placeholder = Image.new('RGB', IMAGE_SIZE, color='gray')
                self.image_cache[filename] = ImageTk.PhotoImage(placeholder)
                print(f"Error loading {filename}: {e}")
        return self.image_cache[filename]

    def process_keypress(self, event):
        key = event.char.lower()
        keysym = event.keysym.lower()

        if key in ['q', '0'] or keysym in ['kp_0']:
            self.show_results()
            return

        if not self.experiment_started:
            if keysym == 'space' or key == ' ' or key =='5' or key =='kp_5':
                self.experiment_started = True
                self.status_text.pack_forget()
                self.warning_label.pack(side="top", pady=20)
                self.run_next_trial()
            return

        if self.is_accepting_input:
            # Check char first, then keysym
            choice = KEY_MAP.get(key) or KEY_MAP.get(keysym)
            if choice:
                self.handle_response(choice)

    def handle_response(self, user_choice):
        self.is_accepting_input = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        rt = (time.time() - self.start_time) * 1000
        _, _, correct_loc, condition = trials[self.trial_index]
        accuracy = 1 if user_choice == correct_loc else 0

        self.results.append((condition, rt, accuracy))
        self.trial_index += 1

        # Clear screen and wait for next trial
        self.canvas.delete("all")
        self.root.after(500, self.run_next_trial)

    def handle_timeout(self):
        self.timer_id = None
        self.is_accepting_input = False
        _, _, _, condition = trials[self.trial_index]
        self.results.append((condition, TIMEOUT_MS, 0))
        self.trial_index += 1
        self.canvas.delete("all")
        self.root.after(500, self.run_next_trial)

    def run_next_trial(self):
        if self.trial_index >= len(trials) or self.showing_results:
            self.show_results()
            return

        self.is_accepting_input = False
        self.canvas.delete("all")
        # Fixation Cross
        self.canvas.create_text(400, 250, text="+", font=("Arial", 40), fill="black")
        # Step 1: Wait 500ms then show images
        self.sequence_id = self.root.after(500, self.show_stimuli)

    def show_stimuli(self):
        if self.showing_results: return
        left_img_file, right_img_file, _, _ = trials[self.trial_index]
        self.canvas.delete("all")

        # Keep references to prevent garbage collection
        self.left_photo = self.get_image(left_img_file)
        self.right_photo = self.get_image(right_img_file)

        self.canvas.create_image(200, 250, image=self.left_photo)
        self.canvas.create_image(600, 250, image=self.right_photo)

        # Step 2: Wait 500ms then show probe
        self.sequence_id = self.root.after(500, self.show_probe)

    def show_probe(self):
        if self.showing_results: return
        _, _, loc, _ = trials[self.trial_index]
        self.canvas.delete("all")

        x_pos = 200 if loc == 'left' else 600
        self.canvas.create_text(x_pos, 250, text="●", font=("Arial", 60, "bold"), fill="blue")

        self.start_time = time.time()
        self.is_accepting_input = True
        self.timer_id = self.root.after(TIMEOUT_MS, self.handle_timeout)

    def show_results(self):
        if self.showing_results: return
        self.showing_results = True

        # Cancel all pending timers to prevent "Ghost" trials
        if self.timer_id: self.root.after_cancel(self.timer_id)
        if self.sequence_id: self.root.after_cancel(self.sequence_id)

        self.warning_label.pack_forget()
        self.canvas.delete("all")

        res_frame = tk.Frame(self.root, bg="white")
        res_frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(res_frame, text="TASK SUMMARY", font=("Arial", 24, "bold"), bg="white").pack(pady=20)

        for cond in ["Prime1", "Prime2"]:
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