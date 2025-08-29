from setuptools import setup, find_packages
import os

# Читаем README для длинного описания
def read_readme():
    try:
        with open("README.md", "r", encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        return "Программа для удаления водяных знаков с изображений"

# Читаем requirements
def read_requirements():
    requirements = []
    try:
        with open("requirements.txt", "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line and not line.startswith("#"):
                    requirements.append(line)
    except FileNotFoundError:
        requirements = [
            "Pillow>=9.0.0",
            "opencv-python>=4.5.0", 
            "numpy>=1.21.0"
        ]
    return requirements

setup(
    name="watermark-remover-desktop",
    version="1.0.0",
    author="Watermark Remover Team",
    author_email="your.email@example.com",
    description="Десктопная программа для удаления водяных знаков",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/watermark-remover-desktop",
    packages=find_packages(),
    py_modules=['main_app'],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Topic :: Multimedia :: Graphics :: Graphics Conversion",
        "Topic :: Scientific/Engineering :: Image Processing",
    ],
    python_requires=">=3.7",
    install_requires=read_requirements(),
    entry_points={
        'console_scripts': [
            'watermark-remover=main_app:main',
        ],
        'gui_scripts': [
            'watermark-remover-gui=main_app:main',
        ],
    },
    include_package_data=True,
    package_data={
        '': ['*.md', '*.txt', '*.ico'],
    },
    keywords='watermark removal image processing desktop gui inpainting',
    project_urls={
        'Bug Reports': 'https://github.com/yourusername/watermark-remover-desktop/issues',
        'Source': 'https://github.com/yourusername/watermark-remover-desktop/',
    },
)