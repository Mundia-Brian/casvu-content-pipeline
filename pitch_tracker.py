import tkinter as tk
from tkinter import ttk
from datetime import datetime

class PitchTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pitch Tracker")
        self.root.geometry("450x550")

        self.total_seconds = 3 * 60
        self.remaining_seconds = self.total_seconds
        self.timer_running = False
        self.after_id = None

        self.create_widgets()

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        self.timer_label_var = tk.StringVar()
        self.update_timer_display()
        timer_display = ttk.Label(main_frame, textvariable=self.timer_label_var, font=("Helvetica", 48, "bold"), anchor='center')
        timer_display.pack(pady=20, fill=tk.X)

        controls_frame = ttk.Frame(main_frame)
        controls_frame.pack(pady=10)

        start_button = ttk.Button(controls_frame, text="Start", command=self.start_timer)
        start_button.grid(row=0, column=0, padx=5)

        pause_button = ttk.Button(controls_frame, text="Pause", command=self.pause_timer)
        pause_button.grid(row=0, column=1, padx=5)

        reset_button = ttk.Button(controls_frame, text="Reset", command=self.reset_timer)
        reset_button.grid(row=0, column=2, padx=5)

        self.notes_text = tk.Text(main_frame, height=10, font=("Helvetica", 12), wrap=tk.WORD)
        self.notes_text.pack(fill=tk.BOTH, expand=True, pady=10)

        save_button = ttk.Button(main_frame, text="Save Feedback", command=self.save_feedback)
        save_button.pack(pady=10)

    def countdown(self):
        if self.timer_running and self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self.update_timer_display()
            self.after_id = self.root.after(1000, self.countdown)
        elif self.remaining_seconds == 0:
            self.timer_running = False
            self.update_timer_display()

    def start_timer(self):
        if not self.timer_running:
            self.timer_running = True
            self.countdown()

    def pause_timer(self):
        if self.timer_running:
            self.timer_running = False
            if self.after_id:
                self.root.after_cancel(self.after_id)
                self.after_id = None

    def reset_timer(self):
        self.pause_timer()
        self.remaining_seconds = self.total_seconds
        self.update_timer_display()

    def update_timer_display(self):
        mins, secs = divmod(self.remaining_seconds, 60)
        self.timer_label_var.set(f"{mins:02d}:{secs:02d}")

    def save_feedback(self):
        notes = self.notes_text.get("1.0", tk.END).strip()
        if notes:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open("pitch_notes.txt", "a", encoding="utf-8") as f:
                f.write(f"--- Feedback from {timestamp} ---\n")
                f.write(notes)
                f.write("\n\n")
            self.notes_text.delete("1.0", tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = PitchTrackerApp(root)
    root.mainloop()
