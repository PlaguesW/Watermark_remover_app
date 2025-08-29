"""
Скрипт для создания исполняемого файла программы удаления водяных знаков
Использует PyInstaller для упаковки Python приложения в .exe/.app/.deb
"""

import subprocess
import sys
import os
import platform

def install_pyinstaller():
    """Установка PyInstaller если не установлен"""
    try:
        import PyInstaller
        print("✅ PyInstaller уже установлен")
    except ImportError:
        print("📦 Устанавливаю PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

def create_spec_file():
    """Создание spec файла для PyInstaller"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['main_app.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=['PIL._tkinter_finder'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='WatermarkRemover',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico' if os.path.exists('icon.ico') else None,
)
'''
    
    with open('watermark_remover.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("✅ Создан spec файл: watermark_remover.spec")

def build_executable():
    """Сборка исполняемого файла"""
    system = platform.system().lower()
    
    print(f"🔨 Сборка для {platform.system()}...")
    
    # Основные параметры
    cmd = [
        'pyinstaller',
        '--onefile',
        '--windowed',  # Без консоли
        '--name=WatermarkRemover',
        '--clean'
    ]
    
    # Добавляем иконку если есть
    if os.path.exists('icon.ico'):
        cmd.extend(['--icon=icon.ico'])
    
    # Добавляем скрытые импорты
    cmd.extend([
        '--hidden-import=PIL._tkinter_finder',
        '--hidden-import=cv2',
        '--hidden-import=numpy'
    ])
    
    # Основной файл
    cmd.append('main_app.py')
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Сборка завершена успешно!")
        
        # Информация о результате
        if system == 'windows':
            exe_path = './dist/WatermarkRemover.exe'
        else:
            exe_path = './dist/WatermarkRemover'
            
        if os.path.exists(exe_path):
            size = os.path.getsize(exe_path) / (1024 * 1024)  # MB
            print(f"📁 Исполняемый файл: {exe_path}")
            print(f"📏 Размер: {size:.1f} MB")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка сборки: {e}")
        print(f"Вывод: {e.stdout}")
        print(f"Ошибки: {e.stderr}")

def create_icon():
    """Создание простой иконки если её нет"""
    if not os.path.exists('icon.ico'):
        try:
            from PIL import Image, ImageDraw
            
            # Создаем простую иконку 64x64
            img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # Рисуем простой дизайн
            draw.rectangle([8, 8, 56, 56], fill='#2196F3', outline='#1976D2', width=2)
            draw.ellipse([20, 20, 44, 44], fill='white')
            draw.text((26, 26), "WR", fill='#2196F3', anchor="mm")
            
            # Сохраняем как ICO
            img.save('icon.ico', format='ICO', sizes=[(64, 64), (32, 32), (16, 16)])
            print("✅ Создана иконка: icon.ico")
            
        except Exception as e:
            print(f"⚠️ Не удалось создать иконку: {e}")

def main():
    print("🚀 Сборка WatermarkRemover в исполняемый файл")
    print("=" * 50)
    
    # Проверяем наличие main_app.py
    if not os.path.exists('main_app.py'):
        print("❌ Файл main_app.py не найден!")
        return
    
    # Устанавливаем PyInstaller
    install_pyinstaller()
    
    # Создаем иконку
    create_icon()
    
    # Собираем исполняемый файл
    build_executable()
    
    print("\n🎉 Готово!")
    print("\nИнструкции:")
    print("1. Исполняемый файл находится в папке dist/")
    print("2. Скопируйте его куда нужно и запускайте")
    print("3. Для установки в систему используйте: pip install -e .")

if __name__ == "__main__":
    main()