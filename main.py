import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os

DATA_FILE = "trainings.json"

class TrainingPlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("Training Planner")
        self.root.geometry("800x500")

        # Данные тренировок
        self.trainings = []

        # --- Форма ввода ---
        input_frame = ttk.LabelFrame(root, text="Добавить тренировку", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky="w")
        self.date_entry = ttk.Entry(input_frame, width=12)
        self.date_entry.grid(row=0, column=1, padx=5)

        ttk.Label(input_frame, text="Тип тренировки:").grid(row=0, column=2, sticky="w")
        self.type_combobox = ttk.Combobox(input_frame, values=["Бег", "Велосипед", "Плавание", "Силовая", "Йога", "Другое"],
                                          width=12)
        self.type_combobox.grid(row=0, column=3, padx=5)
        self.type_combobox.current(0)

        ttk.Label(input_frame, text="Длительность (мин):").grid(row=0, column=4, sticky="w")
        self.duration_entry = ttk.Entry(input_frame, width=8)
        self.duration_entry.grid(row=0, column=5, padx=5)

        add_btn = ttk.Button(input_frame, text="Добавить тренировку", command=self.add_training)
        add_btn.grid(row=0, column=6, padx=10)

        # --- Фильтры ---
        filter_frame = ttk.LabelFrame(root, text="Фильтрация", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="Тип:").grid(row=0, column=0, sticky="w")
        self.filter_type = ttk.Combobox(filter_frame, width=12)
        self.filter_type.grid(row=0, column=1, padx=5)
        self.filter_type['values'] = ["Все"] + list(self.type_combobox['values'])
        self.filter_type.current(0)

        ttk.Label(filter_frame, text="Дата с:").grid(row=0, column=2, sticky="w")
        self.filter_date_from = ttk.Entry(filter_frame, width=12)
        self.filter_date_from.grid(row=0, column=3, padx=5)

        ttk.Label(filter_frame, text="по:").grid(row=0, column=4, sticky="w")
        self.filter_date_to = ttk.Entry(filter_frame, width=12)
        self.filter_date_to.grid(row=0, column=5, padx=5)

        filter_btn = ttk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter)
        filter_btn.grid(row=0, column=6, padx=10)

        reset_btn = ttk.Button(filter_frame, text="Сбросить", command=self.reset_filter)
        reset_btn.grid(row=0, column=7, padx=5)

        # --- Таблица ---
        table_frame = ttk.Frame(root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.tree = ttk.Treeview(table_frame, columns=("date", "type", "duration"), show="headings")
        self.tree.heading("date", text="Дата")
        self.tree.heading("type", text="Тип тренировки")
        self.tree.heading("duration", text="Длительность (мин)")

        self.tree.column("date", width=100)
        self.tree.column("type", width=150)
        self.tree.column("duration", width=120)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Загрузка данных
        self.load_data()
        self.refresh_table()

    def validate_input(self, date_str, type_str, duration_str):
        # Проверка даты
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Ошибка", "Дата должна быть в формате ГГГГ-ММ-ДД")
            return False

        # Проверка длительности
        try:
            duration = int(duration_str)
            if duration <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Длительность должна быть положительным целым числом")
            return False

        if not type_str.strip():
            messagebox.showerror("Ошибка", "Тип тренировки не может быть пустым")
            return False

        return True

    def add_training(self):
        date = self.date_entry.get().strip()
        type_ = self.type_combobox.get().strip()
        duration = self.duration_entry.get().strip()

        if not self.validate_input(date, type_, duration):
            return

        training = {
            "date": date,
            "type": type_,
            "duration": int(duration)
        }

        self.trainings.append(training)
        self.save_data()
        self.refresh_table()
        self.clear_inputs()

    def clear_inputs(self):
        self.date_entry.delete(0, tk.END)
        self.duration_entry.delete(0, tk.END)

    def refresh_table(self, data=None):
        # Очистка таблицы
        for row in self.tree.get_children():
            self.tree.delete(row)

        if data is None:
            data = self.trainings

        # Сортировка по дате (по убыванию)
        data_sorted = sorted(data, key=lambda x: x["date"], reverse=True)

        for t in data_sorted:
            self.tree.insert("", tk.END, values=(t["date"], t["type"], t["duration"]))

    def apply_filter(self):
        filter_type = self.filter_type.get().strip()
        date_from = self.filter_date_from.get().strip()
        date_to = self.filter_date_to.get().strip()

        filtered = self.trainings

        # Фильтр по типу
        if filter_type and filter_type != "Все":
            filtered = [t for t in filtered if t["type"] == filter_type]

        # Фильтр по дате "с"
        if date_from:
            try:
                from_dt = datetime.strptime(date_from, "%Y-%m-%d")
                filtered = [t for t in filtered if datetime.strptime(t["date"], "%Y-%m-%d") >= from_dt]
            except ValueError:
                messagebox.showerror("Ошибка", "Неверный формат даты в поле 'Дата с'")
                return

        # Фильтр по дате "по"
        if date_to:
            try:
                to_dt = datetime.strptime(date_to, "%Y-%m-%d")
                filtered = [t for t in filtered if datetime.strptime(t["date"], "%Y-%m-%d") <= to_dt]
            except ValueError:
                messagebox.showerror("Ошибка", "Неверный формат даты в поле 'Дата по'")
                return

        self.refresh_table(filtered)

    def reset_filter(self):
        self.filter_type.current(0)
        self.filter_date_from.delete(0, tk.END)
        self.filter_date_to.delete(0, tk.END)
        self.refresh_table(self.trainings)

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.trainings, f, indent=2, ensure_ascii=False)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.trainings = json.load(f)
            except (json.JSONDecodeError, IOError):
                messagebox.showwarning("Внимание", "Ошибка чтения файла данных, будет создан новый.")
                self.trainings = []
        else:
            self.trainings = []

if __name__ == "__main__":
    root = tk.Tk()
    app = TrainingPlanner(root)
    root.mainloop()
