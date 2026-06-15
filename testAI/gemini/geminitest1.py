import tkinter as tk
import time

class CustomStopwatch:
    def __init__(self, main_window):
        # Ініціалізація вікна
        self.window = main_window
        self.window.title("Мій Секундомір")
        self.window.geometry("350x220")
        self.window.configure(bg="#1a1a2e") # Темний кастомний фон
        
        # Логічні змінні
        self.start_time = 0.0
        self.elapsed_time = 0.0
        self.is_running = False
        
        # Елемент інтерфейсу для виведенню часу
        self.display = tk.Label(
            main_window, 
            text="00:00:00.00", 
            font=("Courier New", 32, "bold"), 
            bg="#1a1a2e", 
            fg="#e94560" # Яскравий неон-рожевий колір
        )
        self.display.pack(pady=35)
        
        # Створення унікального блоку кнопок
        self.setup_buttons()

    def setup_buttons(self):
        btn_frame = tk.Frame(self.window, bg="#1a1a2e")
        btn_frame.pack(fill="x", padx=20)
        
        # Конфігурація колонок, щоб кнопки були симетричними
        btn_frame.columnconfigure((0, 1, 2), weight=1)

        # Стилі для кнопок
        btn_style = {"font": ("Arial", 11, "bold"), "fg": "#ffffff", "bd": 0, "pady": 8}

        self.btn_start = tk.Button(btn_frame, text="ПУСК", bg="#0f3460", command=self.press_start, **btn_style)
        self.btn_start.grid(row=0, column=0, padx=5, sticky="ew")

        self.btn_stop = tk.Button(btn_frame, text="ПАУЗА", bg="#533483", command=self.press_pause, **btn_style)
        self.btn_stop.grid(row=0, column=1, padx=5, sticky="ew")

        self.btn_reset = tk.Button(btn_frame, text="СКИД", bg="#e94560", command=self.press_reset, **btn_style)
        self.btn_reset.grid(row=0, column=2, padx=5, sticky="ew")

    def refresh_display(self):
        if self.is_running:
            # Рахуємо точний час як різницю між "зараз" та "моментом старту"
            self.elapsed_time = time.time() - self.start_time
            
            # Форматуємо отримані секунди у звичний вигляд
            mins, secs = divmod(self.elapsed_time, 60)
            hours, mins = divmod(mins, 60)
            hundredths = int((self.elapsed_time - int(self.elapsed_time)) * 100)
            
            time_string = f"{int(hours):02d}:{int(mins):02d}:{int(secs):02d}.{hundredths:02d}"
            self.display.config(text=time_string)
            
            # Оновлюємо інтерфейс кожні 10 мілісекунд для плавності сотих часток
            self.window.after(10, self.refresh_display)

    def press_start(self):
        if not self.is_running:
            # Фіксуємо точний час запуску з урахуванням того, скільки вже набігло до паузи
            self.start_time = time.time() - self.elapsed_time
            self.is_running = True
            self.refresh_display()

    def press_pause(self):
        if self.is_running:
            self.is_running = False

    def press_reset(self):
        self.is_running = False
        self.elapsed_time = 0.0
        self.display.config(text="00:00:00.00")

# Точка входу в програму
if __name__ == "__main__":
    root = tk.Tk()
    app = CustomStopwatch(root)
    root.mainloop()