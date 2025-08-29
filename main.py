import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk, ImageDraw
import cv2
import numpy as np
import os
import threading
from pathlib import Path

class WatermarkRemover:
    def __init__(self, root):
        self.root = root
        self.root.title("Удаление водяных знаков")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Переменные
        self.original_image = None
        self.processed_image = None
        self.mask_image = None
        self.photo_original = None
        self.photo_processed = None
        self.drawing = False
        self.brush_size = 20
        self.canvas_scale = 1.0
        
        self.setup_ui()
        
    def setup_ui(self):
        # Главное меню
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Открыть изображение", command=self.load_image)
        file_menu.add_command(label="Сохранить результат", command=self.save_image)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.root.quit)
        
        # Верхняя панель с кнопками
        top_frame = tk.Frame(self.root, bg='#f0f0f0', pady=10)
        top_frame.pack(fill=tk.X, padx=10)
        
        # Стиль кнопок для лучшей видимости
        button_style = {
            'font': ('Arial', 11, 'bold'),
            'relief': tk.RAISED,
            'bd': 2,
            'padx': 15,
            'pady': 5,
            'cursor': 'hand2'
        }
        
        load_btn = tk.Button(top_frame, text="📁 Загрузить фото", command=self.load_image, 
                            bg='#4CAF50', fg='white', **button_style)
        load_btn.pack(side=tk.LEFT, padx=5)
        
        process_btn = tk.Button(top_frame, text="⚡ Обработать", command=self.process_image, 
                               bg='#2196F3', fg='white', **button_style)
        process_btn.pack(side=tk.LEFT, padx=5)
        
        save_btn = tk.Button(top_frame, text="💾 Сохранить", command=self.save_image, 
                            bg='#FF9800', fg='white', **button_style)
        save_btn.pack(side=tk.LEFT, padx=5)
        
        clear_btn = tk.Button(top_frame, text="🗑️ Очистить маску", command=self.clear_mask, 
                             bg='#f44336', fg='white', **button_style)
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        # Настройки кисти
        brush_frame = tk.Frame(top_frame, bg='#f0f0f0')
        brush_frame.pack(side=tk.RIGHT, padx=20)
        
        tk.Label(brush_frame, text="Размер кисти:", bg='#f0f0f0').pack(side=tk.LEFT)
        self.brush_scale = tk.Scale(brush_frame, from_=5, to=50, orient=tk.HORIZONTAL, 
                                   variable=tk.IntVar(value=self.brush_size), 
                                   command=self.update_brush_size)
        self.brush_scale.pack(side=tk.LEFT, padx=5)
        
        # Основная область с изображениями
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Левая панель - оригинальное изображение
        left_panel = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(left_panel, text="Оригинальное изображение", 
                font=('Arial', 14, 'bold'), bg='white').pack(pady=5)
        
        self.canvas_original = tk.Canvas(left_panel, bg='white', cursor='crosshair')
        self.canvas_original.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Привязка событий мыши для рисования маски
        self.canvas_original.bind("<Button-1>", self.start_drawing)
        self.canvas_original.bind("<B1-Motion>", self.draw_mask)
        self.canvas_original.bind("<ButtonRelease-1>", self.stop_drawing)
        
        # Правая панель - обработанное изображение
        right_panel = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(right_panel, text="Результат", 
                font=('Arial', 14, 'bold'), bg='white').pack(pady=5)
        
        self.canvas_processed = tk.Canvas(right_panel, bg='white')
        self.canvas_processed.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Нижняя панель статуса
        status_frame = tk.Frame(self.root, bg='#e0e0e0', relief=tk.SUNKEN, bd=1)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = tk.Label(status_frame, text="Готов к работе", 
                                   bg='#e0e0e0', anchor=tk.W)
        self.status_label.pack(fill=tk.X, padx=10, pady=2)
        
        # Прогресс-бар
        self.progress = ttk.Progressbar(self.root, mode='indeterminate')
        
    def update_brush_size(self, value):
        self.brush_size = int(value)
        
    def load_image(self):
        file_path = filedialog.askopenfilename(
            title="Выберите изображение",
            filetypes=[
                ("Изображения", "*.jpg *.jpeg *.png *.bmp *.tiff *.tga"),
                ("Все файлы", "*.*")
            ]
        )
        
        if file_path:
            try:
                # Загрузка изображения
                self.original_image = cv2.imread(file_path)
                self.original_image = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2RGB)
                
                # Создание маски того же размера
                h, w = self.original_image.shape[:2]
                self.mask_image = np.zeros((h, w), dtype=np.uint8)
                
                self.display_image(self.original_image, self.canvas_original, is_original=True)
                self.status_label.config(text=f"Изображение загружено: {os.path.basename(file_path)}")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить изображение: {str(e)}")
    
    def display_image(self, image_array, canvas, is_original=False):
        # Получаем размеры canvas
        canvas.update()
        canvas_width = canvas.winfo_width()
        canvas_height = canvas.winfo_height()
        
        if canvas_width <= 1 or canvas_height <= 1:
            canvas_width, canvas_height = 500, 400
        
        # Масштабируем изображение
        pil_image = Image.fromarray(image_array)
        original_width, original_height = pil_image.size
        
        # Вычисляем масштаб
        scale_x = canvas_width / original_width
        scale_y = canvas_height / original_height
        self.canvas_scale = min(scale_x, scale_y)
        
        new_width = int(original_width * self.canvas_scale)
        new_height = int(original_height * self.canvas_scale)
        
        resized_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Конвертируем для отображения
        if is_original:
            self.photo_original = ImageTk.PhotoImage(resized_image)
            canvas.delete("all")
            canvas.create_image(canvas_width//2, canvas_height//2, 
                              image=self.photo_original, anchor=tk.CENTER)
        else:
            self.photo_processed = ImageTk.PhotoImage(resized_image)
            canvas.delete("all")
            canvas.create_image(canvas_width//2, canvas_height//2, 
                              image=self.photo_processed, anchor=tk.CENTER)
    
    def canvas_to_image_coords(self, canvas_x, canvas_y):
        """Конвертация координат canvas в координаты изображения"""
        if self.original_image is None:
            return None, None
            
        canvas_width = self.canvas_original.winfo_width()
        canvas_height = self.canvas_original.winfo_height()
        
        # Находим центр изображения на canvas
        img_center_x = canvas_width // 2
        img_center_y = canvas_height // 2
        
        # Размеры масштабированного изображения
        scaled_width = int(self.original_image.shape[1] * self.canvas_scale)
        scaled_height = int(self.original_image.shape[0] * self.canvas_scale)
        
        # Координаты относительно левого верхнего угла изображения
        rel_x = canvas_x - (img_center_x - scaled_width // 2)
        rel_y = canvas_y - (img_center_y - scaled_height // 2)
        
        # Конвертация в координаты оригинального изображения
        img_x = int(rel_x / self.canvas_scale)
        img_y = int(rel_y / self.canvas_scale)
        
        # Проверка границ
        if 0 <= img_x < self.original_image.shape[1] and 0 <= img_y < self.original_image.shape[0]:
            return img_x, img_y
        return None, None
    
    def start_drawing(self, event):
        self.drawing = True
        self.draw_mask(event)
    
    def draw_mask(self, event):
        if self.drawing and self.original_image is not None:
            # Конвертируем координаты
            img_x, img_y = self.canvas_to_image_coords(event.x, event.y)
            if img_x is not None and img_y is not None:
                # Рисуем на маске
                cv2.circle(self.mask_image, (img_x, img_y), 
                          int(self.brush_size / self.canvas_scale), 255, -1)
                
                # Рисуем на canvas для визуального отображения
                canvas_brush_size = int(self.brush_size)
                self.canvas_original.create_oval(
                    event.x - canvas_brush_size//2, event.y - canvas_brush_size//2,
                    event.x + canvas_brush_size//2, event.y + canvas_brush_size//2,
                    fill='red', outline='red', stipple='gray50', tags='mask'
                )
    
    def stop_drawing(self, event):
        self.drawing = False
    
    def clear_mask(self):
        if self.original_image is not None:
            # Очищаем маску
            h, w = self.original_image.shape[:2]
            self.mask_image = np.zeros((h, w), dtype=np.uint8)
            
            # Удаляем визуальные элементы маски с canvas
            self.canvas_original.delete('mask')
            
            self.status_label.config(text="Маска очищена")
    
    def process_image(self):
        if self.original_image is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите изображение")
            return
            
        if np.sum(self.mask_image) == 0:
            messagebox.showwarning("Предупреждение", "Выделите области для удаления водяных знаков")
            return
        
        # Показать прогресс-бар
        self.progress.pack(fill=tk.X, padx=10, pady=5)
        self.progress.start()
        self.status_label.config(text="Обработка изображения...")
        
        # Запуск обработки в отдельном потоке
        thread = threading.Thread(target=self.process_image_thread)
        thread.daemon = True
        thread.start()
    
    def process_image_thread(self):
        try:
            # Используем OpenCV inpainting (упрощенная версия)
            # В реальной реализации здесь был бы ML pipeline
            result = self.simple_inpainting()
            
            # Обновляем UI в главном потоке
            self.root.after(0, self.update_processed_image, result)
            
        except Exception as e:
            self.root.after(0, self.show_error, f"Ошибка обработки: {str(e)}")
    
    def simple_inpainting(self):
        """
        Упрощенная версия inpainting.
        В полной версии здесь будет ML модель.
        """
        # Конвертируем в BGR для OpenCV
        img_bgr = cv2.cvtColor(self.original_image, cv2.COLOR_RGB2BGR)
        
        # Применяем inpainting
        result = cv2.inpaint(img_bgr, self.mask_image, 3, cv2.INPAINT_TELEA)
        
        # Конвертируем обратно в RGB
        result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
        
        return result_rgb
    
    def update_processed_image(self, processed_img):
        self.processed_image = processed_img
        self.display_image(self.processed_image, self.canvas_processed)
        
        # Скрыть прогресс-бар
        self.progress.stop()
        self.progress.pack_forget()
        self.status_label.config(text="Обработка завершена")
    
    def show_error(self, message):
        self.progress.stop()
        self.progress.pack_forget()
        self.status_label.config(text="Готов к работе")
        messagebox.showerror("Ошибка", message)
    
    def save_image(self):
        if self.processed_image is None:
            messagebox.showwarning("Предупреждение", "Нет обработанного изображения для сохранения")
            return
            
        file_path = filedialog.asksaveasfilename(
            title="Сохранить изображение",
            defaultextension=".png",
            filetypes=[
                ("PNG файлы", "*.png"),
                ("JPEG файлы", "*.jpg"),
                ("Все файлы", "*.*")
            ]
        )
        
        if file_path:
            try:
                pil_image = Image.fromarray(self.processed_image)
                pil_image.save(file_path)
                self.status_label.config(text=f"Изображение сохранено: {os.path.basename(file_path)}")
                messagebox.showinfo("Успех", "Изображение успешно сохранено!")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить изображение: {str(e)}")

class AdvancedWatermarkRemover(WatermarkRemover):
    """
    Расширенная версия с поддержкой ML модели
    Требует установки TensorFlow и загрузки предтренированной модели
    """
    
    def __init__(self, root):
        super().__init__(root)
        self.model = None
        self.model_loaded = False
        
    def load_ml_model(self):
        """Загрузка ML модели (требует адаптации под конкретную модель)"""
        try:
            # Здесь будет загрузка предтренированной модели
            # import tensorflow as tf
            # self.model = tf.keras.models.load_model('path/to/model')
            self.model_loaded = True
            self.status_label.config(text="ML модель загружена")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить ML модель: {str(e)}")
    
    def ml_inpainting(self):
        """
        ML-based inpainting (требует адаптации)
        """
        if not self.model_loaded:
            return self.simple_inpainting()
            
        # Здесь будет код для ML инференса
        # Преобразование изображения и маски в нужный формат
        # Запуск модели
        # Возврат результата
        
        return self.simple_inpainting()  # Fallback


def main():
    root = tk.Tk()
    app = WatermarkRemover(root)
    
    # Центрирование окна
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()

if __name__ == "__main__":
    main()