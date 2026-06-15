import tkinter as tk
from tkinter import messagebox
import time

class Stopwatch:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Stopwatch")
        self.root.geometry("350x220")
        self.root.resizable(False, False)

        self.running = False
        self.start_time = 0
        self.elapsed_time = 0

        # Заголовок
        self.title_label = tk.Label(
            root,
            text="Секундомір",
            font=("Arial", 20, "bold")
        )
        self.title_label.pack(pady=10)

        # Таймер
        self.time_label = tk.Label(
            root,
            text="00:00:00",
            font=("Consolas", 32)
        )
        self.time_label.pack(pady=10)

        # Кнопки
        button_frame = tk.Frame(root)
        button_frame.pack(pady=10)

        self.start_button = tk.Button(
            button_frame,
            text="Старт",
            width=10,
            command=self.start
        )
        self.start_button.grid(row=0, column=0, padx=5)

        self.stop_button = tk.Button(
            button_frame,
            text="Стоп",
            width=10,
            command=self.stop
        )
        self.stop_button.grid(row=0, column=1, padx=5)

        self.reset_button = tk.Button(
            button_frame,
            text="Скинути",
            width=10,
            command=self.reset
        )
        self.reset_button.grid(row=0, column=2, padx=5)

    def update_timer(self):
        if self.running:
            self.elapsed_time = time.time() - self.start_time

            hours = int(self.elapsed_time // 3600)
            minutes = int((self.elapsed_time % 3600) // 60)
            seconds = int(self.elapsed_time % 60)

            self.time_label.config(
                text=f"{hours:02}:{minutes:02}:{seconds:02}"
            )

            self.root.after(100, self.update_timer)

    def start(self):
        if not self.running:
            self.running = True
            self.start_time = time.time() - self.elapsed_time
            self.update_timer()

    def stop(self):
        if self.running:
            self.running = False

            # Виведення затраченого часу
            hours = int(self.elapsed_time // 3600)
            minutes = int((self.elapsed_time % 3600) // 60)
            seconds = int(self.elapsed_time % 60)

            spent_time = f"{hours:02}:{minutes:02}:{seconds:02}"

            # Умовні токени (1 секунда = 10 токенів)
            tokens = int(self.elapsed_time * 10)

            messagebox.showinfo(
                "Результат",
                f"Затрачений час: {spent_time}\nТокени: {tokens}"
            )

    def reset(self):
        self.running = False
        self.elapsed_time = 0
        self.time_label.config(text="00:00:00")


if __name__ == "__main__":
    root = tk.Tk()
    app = Stopwatch(root)
    root.mainloop()
