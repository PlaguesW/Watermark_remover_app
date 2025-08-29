#!/usr/bin/env python3
"""
Универсальный установщик WatermarkRemover
Поддерживает Windows, macOS, Linux
"""

import subprocess
import sys
import os
import platform
import shutil
from pathlib import Path

class Installer:
    def __init__(self):
        self.system = platform.system().lower()
        self.python_exe = sys.executable
        
    def check_python_version(self):
        """Проверка версии Python"""
        version = sys.version_info
        print(f"🐍 Python версия: {version.major}.{version.minor}.{version.micro}")
        
        if version.major < 3 or (version.major == 3 and version.minor < 7):
            print("❌ Требуется Python 3.7 или выше!")
            return False
        return True
    
    def install_dependencies(self):
        """Установка зависимостей"""
        print("📦 Устанавливаю зависимости...")
        
        try:
            # Обновляем pip
            subprocess.check_call([self.python_exe, "-m", "pip", "install", "--upgrade", "pip"])
            
            # Устанавливаем зависимости
            subprocess.check_call([self.python_exe, "-m", "pip", "install", "-r", "requirements.txt"])
            
            print("✅ Зависимости установлены успешно!")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Ошибка установки зависимостей: {e}")
            return False
    
    def test_imports(self):
        """Тестирование импортов"""
        print("🔍 Проверяю импорты...")
        
        imports_to_test = [
            ('tkinter', 'GUI библиотека'),
            ('PIL', 'Pillow для работы с изображениями'),
            ('cv2', 'OpenCV для обработки изображений'), 
            ('numpy', 'NumPy для работы с массивами')
        ]
        
        failed = []
        for module, description in imports_to_test:
            try:
                __import__(module)
                print(f"  ✅ {module} - {description}")
            except ImportError:
                print(f"  ❌ {module} - {description}")
                failed.append(module)
        
        if failed:
            print(f"\n❌ Не удалось импортировать: {', '.join(failed)}")
            return False
        
        print("✅ Все модули импортируются успешно!")
        return True
    
    def create_desktop_shortcut(self):
        """Создание ярлыка на рабочем столе"""
        try:
            app_path = os.path.abspath("main_app.py")
            
            if self.system == "windows":
                self._create_windows_shortcut(app_path)
            elif self.system == "darwin":
                self._create_macos_shortcut(app_path)
            elif self.system == "linux":
                self._create_linux_shortcut(app_path)
            
        except Exception as e:
            print(f"⚠️ Не удалось создать ярлык: {e}")
    
    def _create_windows_shortcut(self, app_path):
        """Создание ярлыка Windows"""
        try:
            import winshell
            desktop = winshell.desktop()
            shortcut_path = os.path.join(desktop, "WatermarkRemover.lnk")
            
            with winshell.shortcut(shortcut_path) as shortcut:
                shortcut.path = self.python_exe
                shortcut.arguments = f'"{app_path}"'
                shortcut.description = "Удаление водяных знаков"
                shortcut.working_directory = os.path.dirname(app_path)
            
            print(f"✅ Ярлык создан: {shortcut_path}")
        except ImportError:
            print("⚠️ Для создания ярлыка установите: pip install winshell")
    
    def _create_linux_shortcut(self, app_path):
        """Создание .desktop файла Linux"""
        desktop_dir = Path.home() / "Desktop"
        if not desktop_dir.exists():
            desktop_dir = Path.home() / "Рабочий стол"
        
        if desktop_dir.exists():
            shortcut_content = f"""[Desktop Entry]
Name=WatermarkRemover
Comment=Удаление водяных знаков с изображений
Exec={self.python_exe} "{app_path}"
Icon={os.path.dirname(app_path)}/icon.png
Terminal=false
Type=Application
Categories=Graphics;Photography;
"""
            
            shortcut_path = desktop_dir / "WatermarkRemover.desktop"
            shortcut_path.write_text(shortcut_content)
            shortcut_path.chmod(0o755)
            
            print(f"✅ Ярлык создан: {shortcut_path}")
    
    def _create_macos_shortcut(self, app_path):
        """Создание приложения macOS"""
        # Для macOS лучше использовать py2app или создать через Automator
        print("ℹ️ Для macOS рекомендуется использовать py2app или создать через Automator")
    
    def build_executable(self):
        """Сборка исполняемого файла"""
        print("\n🔨 Создание исполняемого файла...")
        
        try:
            # Проверяем PyInstaller
            subprocess.check_call([self.python_exe, "-m", "pip", "install", "pyinstaller"])
            
            # Собираем
            cmd = [
                'pyinstaller',
                '--onefile',
                '--windowed',
                '--name=WatermarkRemover',
                '--clean'
            ]
            
            if os.path.exists('icon.ico'):
                cmd.extend(['--icon=icon.ico'])
            
            cmd.extend([
                '--hidden-import=PIL._tkinter_finder',
                '--hidden-import=cv2', 
                '--hidden-import=numpy',
                'main_app.py'
            ])
            
            subprocess.check_call(cmd)
            print("✅ Исполняемый файл создан в папке dist/")
            
        except Exception as e:
            print(f"❌ Ошибка создания исполняемого файла: {e}")

def main():
    print("🎯 Установщик WatermarkRemover Desktop")
    print("=" * 50)
    
    installer = Installer()
    
    # Проверяем Python
    if not installer.check_python_version():
        return
    
    # Устанавливаем зависимости
    if not installer.install_dependencies():
        return
    
    # Тестируем импорты
    if not installer.test_imports():
        print("❌ Установка не завершена из-за проблем с зависимостями")
        return
    
    print("\n🎉 Установка базовых компонентов завершена!")
    
    # Предлагаем дополнительные опции
    while True:
        print("\nДополнительные опции:")
        print("1. 🔨 Создать исполняемый файл (.exe/.app)")
        print("2. 🔗 Создать ярлык на рабочем столе") 
        print("3. 📋 Установить в систему (pip install)")
        print("4. 🚀 Запустить программу")
        print("5. ❌ Выйти")
        
        choice = input("\nВыберите опцию (1-5): ").strip()
        
        if choice == "1":
            installer.build_executable()
        elif choice == "2":
            installer.create_desktop_shortcut()
        elif choice == "3":
            try:
                subprocess.check_call([installer.python_exe, "-m", "pip", "install", "-e", "."])
                print("✅ Программа установлена в систему!")
            except Exception as e:
                print(f"❌ Ошибка установки: {e}")
        elif choice == "4":
            try:
                subprocess.Popen([installer.python_exe, "main_app.py"])
                print("🚀 Программа запущена!")
            except Exception as e:
                print(f"❌ Ошибка запуска: {e}")
        elif choice == "5":
            break
        else:
            print("❌ Неверный выбор, попробуйте снова")

if __name__ == "__main__":
    main()