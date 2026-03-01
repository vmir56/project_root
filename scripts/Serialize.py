from myLibs.common import *
from myLibs import *
#
"""Основная функция"""
print("="*60)
print("🚀 СЕРИАЛИЗАЦИЯ ИНФОРМАЦИИ О ФАЙЛАХ")
print("="*60)

# Пути
processed_dir = "/Users/v.ant/project_root/data/processed"
json_file = "/Users/v.ant/project_root/file_info.json"

try:
    # Создаём коллектор
    collector = FileInfoCollector(processed_dir)
    
    # Шаг 1: Собираем информацию о файлах
    print(f"\n📂 Сканирование {processed_dir}...")
    files_info = collector.collect_files_info()
    
    if not files_info:
        print("⚠️ Файлы не найдены")
        pass
  
    print(f"\n📊 Найдено файлов: {len(files_info)}")
    print(f"   Общий размер: {sum(f.size_bytes for f in files_info)} байт")
    
    # Шаг 2: Сохраняем в JSON
    collector.save_to_json(files_info, json_file)
    
    # Шаг 3: Загружаем из JSON
    print("\n🔄 Проверка десериализации...")
    restored_files = collector.load_from_json(json_file)
    
    # Шаг 4: Проверяем соответствие
    collector.verify_restored_files(files_info, restored_files)
    
    # Шаг 5: Выводим примеры
    print("\n📋 Пример первых 3 файлов:")
    for i, file_info in enumerate(files_info[:3], 1):
        print(f"\n   {i}. {file_info.filename}")
        print(f"      Путь: {file_info.full_path}")
        print(f"      Размер: {file_info.size_bytes} байт")
        print(f"      Создан: {file_info.created}")
        print(f"      Изменён: {file_info.modified}")
    
except Exception as e:
    print(f"❌ Ошибка: {e}")

print("\n" + "="*60)
print("✅ РАБОТА ЗАВЕРШЕНА")
print("="*60)

