# myLibs/__init__.py
"""Библиотека для ДЗ_12"""

import os
import sys
from pathlib import Path

# ЯВНО импортируем модули (не их содержимое)
from . import DirsAndFiles
from . import Serialization
from . import bckUping
from . import common

# Теперь можно использовать модули
__all__ = []

# Собираем все функции из модулей
modules_list = [common, bckUping, DirsAndFiles, Serialization]

for module in modules_list:
    # Получаем имя модуля для информации
    module_name = module.__name__.split('.')[-1]
    
    # Проходим по всем атрибутам модуля
    for attr_name in dir(module):
        # Пропускаем служебные атрибуты
        if attr_name.startswith('_'):
            continue
            
        # Получаем атрибут
        attr = getattr(module, attr_name)
        
        # Добавляем в глобальную область видимости пакета
        globals()[attr_name] = attr
        
        # Добавляем в __all__
        if attr_name not in __all__:
            __all__.append(attr_name)

# Добавляем версию пакета
__version__ = '1.0.0'

print(f"📦 Пакет myLibs загружен. Доступно функций: {len(__all__)}")
print(f"📋 Функции: {__all__}")