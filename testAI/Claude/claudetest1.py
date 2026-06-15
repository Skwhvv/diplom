import tkinter as tk
import time


class Stopwatch:
    def __init__(self, root):
        self.root = root
        self.root.title("⏱ Секундомір")
        self.root.geometry("420x580")
        self.root.resizable(False, False)
        self.root.configure(bg="#0d0d0d")

        self.running = False
        self.start_time = 0
        self.elapsed = 0
        self.laps = []

        self._build_ui()
        self._update()

    def _build_ui(self):
        # ── Заголовок ─────────────────────────────────────────────────
        tk.Label(
            self.root, text="С Е К У Н Д О М І Р",
            bg="#0d0d0d", fg="#444444",
            font=("Courier New", 10, "bold"),
        ).pack(pady=(28, 0))

        # ── Основний дисплей ──────────────────────────────────────────
        self.display_var = tk.StringVar(value="00:00.000")
        tk.Label(
            self.root,
            textvariable=self.display_var,
            bg="#0d0d0d", fg="#e8ff00",
            font=("Courier New", 52, "bold"),
            pady=10,
        ).pack(pady=(10, 0))

        # ── Поточний круг ─────────────────────────────────────────────
        self.lap_var = tk.StringVar(value="")
        tk.Label(
            self.root,
            textvariable=self.lap_var,
            bg="#0d0d0d", fg="#888888",
            font=("Courier New", 13),
        ).pack(pady=(0, 10))

        # ── Розділювач ────────────────────────────────────────────────
        tk.Frame(self.root, bg="#1e1e1e", height=1).pack(fill="x", padx=30, pady=5)

        # ── Кнопки ────────────────────────────────────────────────────
        btn_frame = tk.Frame(self.root, bg="#0d0d0d")
        btn_frame.pack(pady=18)

        btn_cfg = dict(
            width=7, height=2,
            font=("Courier New", 12, "bold"),
            relief="flat", cursor="hand2",
        )

        self.start_btn = tk.Button(
            btn_frame, text="СТАРТ",
            bg="#e8ff00", fg="#0d0d0d",
            activebackground="#c8df00", activeforeground="#0d0d0d",
            command=self.toggle, **btn_cfg,
        )
        self.start_btn.grid(row=0, column=0, padx=8)

        self.lap_btn = tk.Button(
            btn_frame, text="КРУГ",
            bg="#1e1e1e", fg="#555555",
            activebackground="#2e2e2e", activeforeground="#cccccc",
            command=self.add_lap, state="disabled", **btn_cfg,
        )
        self.lap_btn.grid(row=0, column=1, padx=8)

        self.reset_btn = tk.Button(
            btn_frame, text="СКИД",
            bg="#1e1e1e", fg="#555555",
            activebackground="#2e2e2e", activeforeground="#cccccc",
            command=self.reset, state="disabled", **btn_cfg,
        )
        self.reset_btn.grid(row=0, column=2, padx=8)

        # Hover effects
        for btn in (self.lap_btn, self.reset_btn):
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#222222") if str(b["state"]) == "normal" else None)
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#1e1e1e"))

        # ── Розділювач ────────────────────────────────────────────────
        tk.Frame(self.root, bg="#1e1e1e", height=1).pack(fill="x", padx=30, pady=5)

        # ── Заголовок кругів ──────────────────────────────────────────
        tk.Label(
            self.root, text="К Р У Г И",
            bg="#0d0d0d", fg="#444444",
            font=("Courier New", 10, "bold"),
        ).pack(anchor="w", padx=32, pady=(8, 4))

        # ── Список кругів ─────────────────────────────────────────────
        list_frame = tk.Frame(self.root, bg="#0d0d0d")
        list_frame.pack(fill="both", expand=True, padx=30, pady=(0, 20))

        scrollbar = tk.Scrollbar(list_frame, bg="#1e1e1e", troughcolor="#0d0d0d",
                                  highlightthickness=0, relief="flat")
        scrollbar.pack(side="right", fill="y")

        self.lap_list = tk.Listbox(
            list_frame,
            bg="#111111", fg="#cccccc",
            font=("Courier New", 12),
            selectbackground="#e8ff00", selectforeground="#0d0d0d",
            relief="flat", bd=0, highlightthickness=0,
            yscrollcommand=scrollbar.set,
        )
        self.lap_list.pack(fill="both", expand=True)
        scrollbar.config(command=self.lap_list.yview)

    # ── Логіка ────────────────────────────────────────────────────────

    def _format(self, seconds: float) -> str:
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        ms   = int((seconds - int(seconds)) * 1000)
        return f"{mins:02d}:{secs:02d}.{ms:03d}"

    def _update(self):
        if self.running:
            self.elapsed = time.perf_counter() - self.start_time
            self.display_var.set(self._format(self.elapsed))
            if self.laps:
                lap_elapsed = self.elapsed - self.laps[-1][1]
                self.lap_var.set(f"Поточний круг  {self._format(lap_elapsed)}")
        self.root.after(30, self._update)

    def toggle(self):
        if not self.running:
            self.running = True
            self.start_time = time.perf_counter() - self.elapsed
            self.start_btn.config(text="СТОП", bg="#ff4455",
                                   activebackground="#dd2233", fg="#ffffff",
                                   activeforeground="#ffffff")
            self.lap_btn.config(state="normal", fg="#cccccc")
            self.reset_btn.config(state="disabled", fg="#555555")
        else:
            self.running = False
            self.start_btn.config(text="СТАРТ", bg="#e8ff00",
                                   activebackground="#c8df00", fg="#0d0d0d",
                                   activeforeground="#0d0d0d")
            self.lap_btn.config(state="disabled", fg="#555555")
            self.reset_btn.config(state="normal", fg="#cccccc")
            self.lap_var.set("")

    def add_lap(self):
        n = len(self.laps) + 1
        prev_time = self.laps[-1][1] if self.laps else 0
        lap_elapsed = self.elapsed - prev_time
        self.laps.append((n, self.elapsed))

        entry = f"  Круг {n:>2}   {self._format(lap_elapsed)}   ({self._format(self.elapsed)})"
        self.lap_list.insert(0, entry)

        # Highlight fastest (green) / slowest (red)
        if len(self.laps) >= 2:
            durations = []
            for i in range(len(self.laps)):
                prev = self.laps[i-1][1] if i > 0 else 0
                durations.append(self.laps[i][1] - prev)
            best  = min(range(len(durations)), key=lambda i: durations[i])
            worst = max(range(len(durations)), key=lambda i: durations[i])
            count = len(self.laps)
            for idx in range(count):
                list_idx = count - 1 - idx
                if idx == best:
                    self.lap_list.itemconfig(list_idx, fg="#00e676")
                elif idx == worst:
                    self.lap_list.itemconfig(list_idx, fg="#ff4455")
                else:
                    self.lap_list.itemconfig(list_idx, fg="#cccccc")

    def reset(self):
        self.running = False
        self.elapsed = 0
        self.laps = []
        self.display_var.set("00:00.000")
        self.lap_var.set("")
        self.lap_list.delete(0, "end")
        self.start_btn.config(text="СТАРТ", bg="#e8ff00",
                               activebackground="#c8df00", fg="#0d0d0d",
                               activeforeground="#0d0d0d")
        self.lap_btn.config(state="disabled", fg="#555555")
        self.reset_btn.config(state="disabled", fg="#555555")


if __name__ == "__main__":
    root = tk.Tk()
    app = Stopwatch(root)
    root.mainloop()
