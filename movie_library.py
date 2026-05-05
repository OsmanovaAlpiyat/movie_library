import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

# Файл для хранения данных
DATA_FILE = "movies.json"

class MovieLibrary:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library - Личная кинотека")
        self.root.geometry("800x500")

        # Данные о фильмах
        self.movies = []
        self.load_data()

        # Создание интерфейса
        self.create_input_frame()
        self.create_table()
        self.create_filter_frame()

        # Отображение всех фильмов
        self.refresh_table()

    def create_input_frame(self):
        """Панель ввода нового фильма"""
        frame = ttk.LabelFrame(self.root, text="Добавить фильм", padding=10)
        frame.pack(fill="x", padx=10, pady=5)

        # Поля ввода
        ttk.Label(frame, text="Название:").grid(row=0, column=0, sticky="w")
        self.title_entry = ttk.Entry(frame, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(frame, text="Жанр:").grid(row=0, column=2, sticky="w")
        self.genre_entry = ttk.Entry(frame, width=20)
        self.genre_entry.grid(row=0, column=3, padx=5, pady=2)

        ttk.Label(frame, text="Год выпуска:").grid(row=1, column=0, sticky="w")
        self.year_entry = ttk.Entry(frame, width=10)
        self.year_entry.grid(row=1, column=1, padx=5, pady=2, sticky="w")

        ttk.Label(frame, text="Рейтинг (0-10):").grid(row=1, column=2, sticky="w")
        self.rating_entry = ttk.Entry(frame, width=10)
        self.rating_entry.grid(row=1, column=3, padx=5, pady=2, sticky="w")

        # Кнопка добавления
        self.add_btn = ttk.Button(frame, text="Добавить фильм", command=self.add_movie)
        self.add_btn.grid(row=1, column=4, padx=10)

    def create_table(self):
        """Таблица для отображения фильмов"""
        self.tree_frame = ttk.Frame(self.root)
        self.tree_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Создание таблицы с колонками
        columns = ("Название", "Жанр", "Год", "Рейтинг")
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show="headings")
        
        # Настройка заголовков
        self.tree.heading("Название", text="Название")
        self.tree.heading("Жанр", text="Жанр")
        self.tree.heading("Год", text="Год")
        self.tree.heading("Рейтинг", text="Рейтинг")
        
        # Настройка ширины колонок
        self.tree.column("Название", width=250)
        self.tree.column("Жанр", width=150)
        self.tree.column("Год", width=80)
        self.tree.column("Рейтинг", width=80)
        
        # Добавление скролла
        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def create_filter_frame(self):
        """Панель фильтрации"""
        frame = ttk.LabelFrame(self.root, text="Фильтрация", padding=10)
        frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(frame, text="Фильтр по жанру:").pack(side="left", padx=5)
        self.filter_genre_entry = ttk.Entry(frame, width=15)
        self.filter_genre_entry.pack(side="left", padx=5)
        
        ttk.Label(frame, text="Фильтр по году:").pack(side="left", padx=5)
        self.filter_year_entry = ttk.Entry(frame, width=8)
        self.filter_year_entry.pack(side="left", padx=5)
        
        self.filter_btn = ttk.Button(frame, text="Применить фильтр", command=self.apply_filter)
        self.filter_btn.pack(side="left", padx=10)
        
        self.reset_btn = ttk.Button(frame, text="Сбросить фильтр", command=self.refresh_table)
        self.reset_btn.pack(side="left", padx=5)

    def add_movie(self):
        """Добавление нового фильма с проверкой данных"""
        title = self.title_entry.get().strip()
        genre = self.genre_entry.get().strip()
        year_str = self.year_entry.get().strip()
        rating_str = self.rating_entry.get().strip()

        # Проверка заполнения
        if not title or not genre or not year_str or not rating_str:
            messagebox.showerror("Ошибка", "Заполните все поля!")
            return

        # Проверка года
        try:
            year = int(year_str)
            if year < 1888 or year > 2026:  # Первый фильм появился в 1888 году
                messagebox.showerror("Ошибка", "Год должен быть от 1888 до 2026!")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Год должен быть числом!")
            return

        # Проверка рейтинга
        try:
            rating = float(rating_str)
            if rating < 0 or rating > 10:
                messagebox.showerror("Ошибка", "Рейтинг должен быть от 0 до 10!")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Рейтинг должен быть числом!")
            return

        # Добавление фильма
        movie = {
            "title": title,
            "genre": genre,
            "year": year,
            "rating": rating
        }
        self.movies.append(movie)
        self.save_data()
        self.refresh_table()
        
        # Очистка полей
        self.title_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)
        self.rating_entry.delete(0, tk.END)
        
        messagebox.showinfo("Успех", f"Фильм '{title}' добавлен!")

    def apply_filter(self):
        """Применение фильтров"""
        filter_genre = self.filter_genre_entry.get().strip().lower()
        filter_year = self.filter_year_entry.get().strip()
        
        filtered_movies = self.movies.copy()
        
        # Фильтр по жанру
        if filter_genre:
            filtered_movies = [m for m in filtered_movies if filter_genre in m["genre"].lower()]
        
        # Фильтр по году
        if filter_year:
            try:
                year_int = int(filter_year)
                filtered_movies = [m for m in filtered_movies if m["year"] == year_int]
            except ValueError:
                messagebox.showerror("Ошибка", "Год для фильтрации должен быть числом!")
                return
        
        self.display_movies(filtered_movies)

    def refresh_table(self):
        """Обновление таблицы (сброс фильтров)"""
        self.filter_genre_entry.delete(0, tk.END)
        self.filter_year_entry.delete(0, tk.END)
        self.display_movies(self.movies)

    def display_movies(self, movies_list):
        """Отображение списка фильмов в таблице"""
        # Очистка таблицы
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        # Заполнение таблицы
        for movie in movies_list:
            self.tree.insert("", "end", values=(
                movie["title"],
                movie["genre"],
                movie["year"],
                movie["rating"]
            ))

    def save_data(self):
        """Сохранение данных в JSON файл"""
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.movies, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {e}")

    def load_data(self):
        """Загрузка данных из JSON файла"""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.movies = json.load(f)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")
                self.movies = []
        else:
            # Пример данных для демонстрации
            self.movies = [
                {"title": "Побег из Шоушенка", "genre": "Драма", "year": 1994, "rating": 9.3},
                {"title": "Крёстный отец", "genre": "Криминал", "year": 1972, "rating": 9.2},
                {"title": "Тёмный рыцарь", "genre": "Боевик", "year": 2008, "rating": 9.0},
                {"title": "Криминальное чтиво", "genre": "Криминал", "year": 1994, "rating": 8.9}
            ]
            self.save_data()

if __name__ == "__main__":
    root = tk.Tk()
    app = MovieLibrary(root)
    root.mainloop()