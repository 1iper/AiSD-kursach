import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
from itertools import product
import time
import random
from typing import List, Tuple, Optional

class LightsOutGame:
    def __init__(self, size: int = 5):
        self.size = size
        self.board = np.zeros((size, size), dtype=int)
        self.moves = 0
        self.solution = None
        self.solve_time = 0
        self.start_time = None
        self.game_active = False
        
    def toggle(self, r: int, c: int) -> None:
        # Переключает клетку и её соседей
        for dr, dc in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.size and 0 <= nc < self.size:
                self.board[nr, nc] ^= 1  # XOR переключение
                
    def click(self, r: int, c: int) -> None:
        # Обрабатывает клик по клетке
        if not self.game_active:
            self.game_active = True
            self.start_time = time.time()
            
        self.toggle(r, c)
        self.moves += 1
        
    def is_solved(self) -> bool:
        # Проверяет, решена ли головоломка
        return np.all(self.board == 0)
    
    def randomize(self) -> None:
        # Создает случайную конфигурацию
        self.reset()
        # Делаем случайные ходы для создания решаемой конфигурации
        for _ in range(self.size * self.size):
            r = random.randint(0, self.size - 1)
            c = random.randint(0, self.size - 1)
            self.toggle(r, c)
        self.moves = 0
        self.game_active = False
        self.start_time = None
        
    def reset(self) -> None:
        # Сбрасывает игру
        self.board = np.zeros((self.size, self.size), dtype=int)
        self.moves = 0
        self.solution = None
        self.solve_time = 0
        self.game_active = False
        self.start_time = None
        
    def change_size(self, size: int) -> None:
        # Изменяет размер поля
        self.size = size
        self.reset()
        
    def get_game_time(self) -> float:
        # Возвращает время игры в секундах
        if self.start_time and self.game_active:
            return time.time() - self.start_time
        return 0
        
    def solve(self) -> Optional[np.ndarray]:
        # Решает головоломку используя метод Гаусса над GF(2)
        # Возвращает матрицу нажатий для решения
       
        start_time = time.perf_counter()
        
        n = self.size
        total_cells = n * n
        
        # Создаем матрицу системы уравнений
        A = np.zeros((total_cells, total_cells + 1), dtype=int)
        
        # Заполняем матрицу
        for i in range(total_cells):
            r, c = divmod(i, n)
            
            # Клетка и её соседи влияют на уравнение
            for dr, dc in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n:
                    j = nr * n + nc
                    A[i, j] = 1
                    
            # Правая часть - текущее состояние клетки
            A[i, total_cells] = self.board[r, c]
            
        # Метод Гаусса над GF(2)
        row = 0
        col = 0
        
        while row < total_cells and col < total_cells:
            # Находим ненулевой элемент в столбце
            pivot = None
            for i in range(row, total_cells):
                if A[i, col] == 1:
                    pivot = i
                    break
                    
            if pivot is None:
                col += 1
                continue
                
            # Меняем строки местами
            if pivot != row:
                A[[row, pivot]] = A[[pivot, row]]
                
            # Обнуляем столбец в других строках
            for i in range(total_cells):
                if i != row and A[i, col] == 1:
                    A[i] ^= A[row]
                    
            row += 1
            col += 1
            
        # Проверяем разрешимость
        for i in range(total_cells):
            if np.all(A[i, :total_cells] == 0) and A[i, total_cells] == 1:
                self.solution = None
                self.solve_time = (time.perf_counter() - start_time) * 1000  # мс
                return None
                
        # Восстанавливаем решение
        solution = np.zeros((n, n), dtype=int)
        for i in range(total_cells):
            if np.any(A[i, :total_cells] == 1):  # Если строка не нулевая
                # Находим ведущую переменную
                for j in range(total_cells):
                    if A[i, j] == 1:
                        solution[j // n, j % n] = A[i, total_cells]
                        break
                        
        self.solution = solution
        self.solve_time = (time.perf_counter() - start_time) * 1000  # мс
        return solution
        
    def get_hint(self) -> Optional[Tuple[int, int]]:
        # Возвращает следующую клетку для нажатия из решения
        if self.solution is None:
            if not self.solve():
                return None
                
        # Ищем первую клетку, которую нужно нажать
        for r in range(self.size):
            for c in range(self.size):
                if self.solution[r, c] == 1:
                    return (r, c)
        return None
        
    def apply_solution(self) -> None:
        # Применяет полное решение
        if self.solution is None:
            if not self.solve():
                return
                
        # Применяем все нажатия из решения
        for r in range(self.size):
            for c in range(self.size):
                if self.solution[r, c] == 1:
                    self.toggle(r, c)
                    self.moves += 1
                    
        self.game_active = False


class LightsOutGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Lights Out")
        self.root.geometry("900x700")
        
        # Инициализация игры
        self.game = LightsOutGame(5)
        
        # Стили
        self.bg_color = "#F7F7FB"
        self.cell_on_color = "#F6D33B"
        self.cell_off_color = "#1C1C1C"
        self.hint_color = "#FF4444"
        self.solution_color = "#4444FF"
        self.button_color = "#111111"
        self.text_color = "#111111"
        
        # Создание интерфейса
        self.setup_ui()
        
    def setup_ui(self):
        # Основной фрейм
        main_frame = tk.Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Заголовок
        title_label = tk.Label(
            main_frame,
            text="LIGHTS OUT",
            font=("Arial", 28, "bold"),
            bg=self.bg_color,
            fg=self.text_color
        )
        title_label.pack(pady=(0, 20))
        
        # Фрейм для игрового поля и панели управления
        content_frame = tk.Frame(main_frame, bg=self.bg_color)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Левая панель - управление
        control_frame = tk.Frame(content_frame, bg=self.bg_color)
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 30))
        
        # Выбор размера
        size_frame = tk.Frame(control_frame, bg=self.bg_color)
        size_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(
            size_frame,
            text="Размер поля:",
            font=("Arial", 12),
            bg=self.bg_color,
            fg=self.text_color
        ).pack(anchor=tk.W)
        
        self.size_var = tk.StringVar(value="5")
        size_combo = ttk.Combobox(
            size_frame,
            textvariable=self.size_var,
            values=["4", "5", "6", "7", "8"],
            state="readonly",
            width=10
        )
        size_combo.pack(pady=(5, 0))
        size_combo.bind("<<ComboboxSelected>>", self.on_size_change)
        
        # Кнопки управления
        buttons = [
            ("Случайная игра", self.random_game),
            ("Сбросить", self.reset_game),
            ("Подсказка", self.show_hint),
            ("Решить", self.solve_game),
            ("Показать решение", self.toggle_solution),
            ("Тест (10 раз)", self.run_benchmark)
        ]
        
        for text, command in buttons:
            btn = tk.Button(
                control_frame,
                text=text,
                command=command,
                bg=self.button_color,
                fg="white",
                font=("Arial", 11),
                relief=tk.FLAT,
                padx=20,
                pady=10,
                cursor="hand2"
            )
            btn.pack(fill=tk.X, pady=5)
            
        # Информация о игре
        info_frame = tk.Frame(control_frame, bg=self.bg_color)
        info_frame.pack(fill=tk.X, pady=(20, 0))
        
        self.status_label = tk.Label(
            info_frame,
            text="Статус: Играем",
            font=("Arial", 12),
            bg=self.bg_color,
            fg="#FF8C00"
        )
        self.status_label.pack(anchor=tk.W)
        
        self.moves_label = tk.Label(
            info_frame,
            text="Ходы: 0",
            font=("Arial", 11),
            bg=self.bg_color,
            fg=self.text_color
        )
        self.moves_label.pack(anchor=tk.W, pady=(5, 0))
        
        self.time_label = tk.Label(
            info_frame,
            text="Время: 0:00",
            font=("Arial", 11),
            bg=self.bg_color,
            fg=self.text_color
        )
        self.time_label.pack(anchor=tk.W, pady=(5, 0))
        
        self.solve_time_label = tk.Label(
            info_frame,
            text="Время решения: --",
            font=("Arial", 11),
            bg=self.bg_color,
            fg=self.text_color
        )
        self.solve_time_label.pack(anchor=tk.W, pady=(5, 0))
        
        self.solution_info_label = tk.Label(
            info_frame,
            text="",
            font=("Arial", 11),
            bg=self.bg_color,
            fg="#0078FF"
        )
        self.solution_info_label.pack(anchor=tk.W, pady=(5, 0))
        
        # Правая панель - игровое поле
        game_frame = tk.Frame(content_frame, bg=self.bg_color)
        game_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Холст для отрисовки поля
        self.canvas = tk.Canvas(
            game_frame,
            bg="white",
            highlightthickness=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Инструкция
        instruction_label = tk.Label(
            main_frame,
            text="Нажмите на клетку, чтобы переключить её и соседние клетки",
            font=("Arial", 10),
            bg=self.bg_color,
            fg="#666666"
        )
        instruction_label.pack(pady=(10, 0))
        
        # Привязка событий
        self.canvas.bind("<Configure>", self.draw_board)
        self.canvas.bind("<Button-1>", self.on_cell_click)
        
        # Переменные для отображения
        self.show_solution = False
        self.hint_cell = None
        self.cells = {}
        
        # Запуск таймера обновления
        self.update_display()
        
    def on_size_change(self, event):
        # Обработчик изменения размера поля 
        new_size = int(self.size_var.get())
        self.game.change_size(new_size)
        self.hint_cell = None
        self.show_solution = False
        self.draw_board()
        
    def draw_board(self, event=None):
        # Отрисовывает игровое поле
        self.canvas.delete("all")
        
        # Получаем размеры холста
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width <= 1 or canvas_height <= 1:
            return
            
        # Рассчитываем размер клетки
        size = self.game.size
        cell_size = min(canvas_width, canvas_height) // (size + 2)
        
        # Центрируем поле
        offset_x = (canvas_width - size * cell_size) // 2
        offset_y = (canvas_height - size * cell_size) // 2
        
        self.cells.clear()
        
        # Рисуем клетки
        for r in range(size):
            for c in range(size):
                x1 = offset_x + c * cell_size
                y1 = offset_y + r * cell_size
                x2 = x1 + cell_size
                y2 = y1 + cell_size
                
                # Цвет клетки
                color = self.cell_on_color if self.game.board[r, c] == 1 else self.cell_off_color
                
                # Рисуем клетку
                cell_id = self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color,
                    outline="#DDDDDD",
                    width=2
                )
                
                # Сохраняем информацию о клетке
                self.cells[cell_id] = (r, c)
                
                # Подсветка подсказки
                if self.hint_cell == (r, c):
                    self.canvas.create_oval(
                        x1 + 5, y1 + 5, x2 - 5, y2 - 5,
                        outline=self.hint_color,
                        width=3
                    )
                    
                # Отображение решения
                if (self.show_solution and self.game.solution is not None and 
                    self.game.solution[r, c] == 1):
                    self.canvas.create_oval(
                        x1 + 10, y1 + 10, x2 - 10, y2 - 10,
                        outline=self.solution_color,
                        width=2
                    )
                    
    def on_cell_click(self, event):
        # Обработчик клика по клетке

        # Находим клетку, по которой кликнули
        item = self.canvas.find_closest(event.x, event.y)[0]
        
        if item in self.cells:
            r, c = self.cells[item]
            self.game.click(r, c)
            self.hint_cell = None
            self.update_display()
            
            if self.game.is_solved():
                self.status_label.config(text="Статус: РЕШЕНО!", fg="#00B400")
                
    def random_game(self):
        # Начинает случайную игру
        self.game.randomize()
        self.hint_cell = None
        self.show_solution = False
        self.update_display()
        
    def reset_game(self):
        # Сбрасывает игру
        self.game.reset()
        self.hint_cell = None
        self.show_solution = False
        self.update_display()
        
    def show_hint(self):
        # Показывает подсказку
        if self.game.is_solved():
            return
            
        hint = self.game.get_hint()
        if hint:
            self.hint_cell = hint
            self.draw_board()
        else:
            messagebox.showinfo("Информация", "Решение не найдено!")
            
    def solve_game(self):
        # Решает головоломку
        if self.game.is_solved():
            return
            
        if self.game.solve():
            self.game.apply_solution()
            self.update_display()
            self.status_label.config(text="Статус: РЕШЕНО!", fg="#00B400")
        else:
            messagebox.showinfo("Информация", "Решение не найдено!")
            
    def toggle_solution(self):
        #Показывает/скрывает решение
        if self.game.is_solved():
            return
            
        self.show_solution = not self.show_solution
        if self.show_solution:
            self.game.solve()  # Вычисляем решение если нужно
        self.draw_board()
        
    def run_benchmark(self):
        # Запускает тест производительности
        sizes = [4, 5, 6, 7, 8]
        results = {}
        
        for size in sizes:
            times = []
            temp_game = LightsOutGame(size)
            
            for _ in range(10):
                temp_game.randomize()
                start = time.perf_counter()
                temp_game.solve()
                end = time.perf_counter()
                times.append((end - start) * 1000)  # в мс
                
            results[size] = {
                'min': min(times),
                'max': max(times),
                'avg': sum(times) / len(times)
            }
            
        # Показываем результаты
        result_text = "Результаты теста (10 прогонов на размер):\n\n"
        for size in sizes:
            res = results[size]
            result_text += f"{size}x{size}:\n"
            result_text += f"  Среднее: {res['avg']:.2f} мс\n"
            result_text += f"  Минимум: {res['min']:.2f} мс\n"
            result_text += f"  Максимум: {res['max']:.2f} мс\n\n"
            
        messagebox.showinfo("Тест производительности", result_text)
        
        # Анализ сложности
        complexity_text = "\nАнализ временной сложности:\n"
        complexity_text += "Решатель использует Гауссово исключение над GF(2)\n"
        complexity_text += "Теоретическая сложность: O(n^3), где n = размер²\n"
        complexity_text += "На практике работает быстро даже для 8x8"
        
        messagebox.showinfo("Сложность алгоритма", complexity_text)
        
    def update_display(self):

        # Обновляет отображение информации 

        # Обновляем метки
        self.moves_label.config(text=f"Ходы: {self.game.moves}")
        
        # Время игры
        game_time = int(self.game.get_game_time())
        minutes = game_time // 60
        seconds = game_time % 60
        self.time_label.config(text=f"Время: {minutes}:{seconds:02d}")
        
        # Время решения
        if self.game.solve_time > 0:
            self.solve_time_label.config(text=f"Время решения: {self.game.solve_time:.2f} мс")
        else:
            self.solve_time_label.config(text="Время решения: --")
            
        # Информация о решении
        if self.game.solution is not None and not self.game.is_solved():
            presses = np.sum(self.game.solution)
            self.solution_info_label.config(text=f"Нужно нажатий: {presses}")
        else:
            self.solution_info_label.config(text="")
            
        # Перерисовываем поле
        self.draw_board()
        
        # Планируем следующее обновление
        if not self.game.is_solved() and self.game.game_active:
            self.root.after(100, self.update_display)
        else:
            self.root.after(1000, self.update_display)  # Обновляем раз в секунду
            
    def run(self):
        # Запускает приложение
        self.root.mainloop()


if __name__ == "__main__":
    app = LightsOutGUI()
    app.run()