import tkinter as tk
from tkinter import ttk

class StopwatchApp:
    """
    Класс, що керує логікою та інтерфейсом секундоміра.
    """
    def __init__(self, master):
        # Налаштування вікна
        self.master = master
        master.title("Секундомір")
        master.geometry("400x250")
        master.resizable(False, False)
        master.configure(padx=20, pady=20)

        # Ініціалізація стану часу
        self.time_elapsed = 0  # Час у мілісекундах
        self.running = False   # Прапор, що вказує, чи працює секундомір

        # --- Відображення часу ---
        self.time_label = ttk.Label(
            master, 
            text="00:00:00", 
            font=("Helvetica", 70)
        )
        self.time_label.pack(pady=20)

        # --- Кнопки управління ---
        self.start_button = ttk.Button(
            master, 
            text="▶ Start", 
            command=self.start
        )
        self.start_button.pack(side=tk.LEFT, padx=10)

        self.stop_button = ttk.Button(
            master, 
            text="❚❚ Stop", 
            command=self.stop, 
            state=tk.DISABLED
        )
        self.stop_button.pack(side=tk.LEFT, padx=10)

        self.reset_button = ttk.Button(
            master, 
            text="↺ Reset", 
            command=self.reset
        )
        self.reset_button.pack(side=tk.LEFT, padx=10)

        # --- Ініціалізація циклу оновлення ---
        # Починаємо виклик методу update кожні 50 мс (щоб уникнути "стрибків" часу)
        self.update_id = self.master.after(50, self.update)

    def format_time(self):
        """Форматує загальний час (у мс) у рядок 'ХХ:СС:мм'."""
        # Розрахунок мінут
        minutes = int(self.time_elapsed / 60000)
        
        # Залишок часу після виділення мінут
        remaining_ms = self.time_elapsed % 60000
        
        # Розрахунок секунд
        seconds = int(remaining_ms / 1000)
        
        # Залишок часу після виділення секунд (мілісекунди)
        milliseconds = int(remaining_ms % 1000)
        
        # Форматування з нульовими провідними (0)
        return f"{minutes:02d}:{seconds:02d}:{milliseconds:03d}"

    def update(self):
        """
        Функція, яка викликається циклично для оновлення часу.
        """
        if self.running:
            # Збільшуємо час на 50 мс
            self.time_elapsed += 50
            
            # Оновлюємо текст на екрані
            self.time_label.config(text=self.format_time())

        # Плануємо наступний виклик цього методу через 50 мс
        self.update_id = self.master.after(50, self.update)

    def start(self):
        """Запуск секундоміра."""
        if not self.running:
            self.running = True
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            self.reset_button.config(state=tk.DISABLED)

    def stop(self):
        """Зупинка секундоміра."""
        if self.running:
            self.running = False
            self.start_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
            self.reset_button.config(state=tk.NORMAL)

    def reset(self):
        """Скидання часу до нуля."""
        self.stop() # Спочатку зупиняємо
        self.time_elapsed = 0
        self.time_label.config(text="00:00:00")
        
        # Відновлення стану кнопок
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.reset_button.config(state=tk.NORMAL)


# --- Запуск програми ---
if __name__ == "__main__":
    root = tk.Tk()
    app = StopwatchApp(root)
    root.mainloop()
