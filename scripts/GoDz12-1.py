from myLibs.common import *
#
"""Инициализация окружения"""
hmDir = Path(__file__).resolve().parent
LibsPath = f"{hmDir}/myLibs"
if LibsPath not in sys.path:
        sys.path.insert(0, LibsPath)
from myLibs import *

"""Основная функция"""
print(f"\n" + "="*60)
print("🚀 ЗАПУСК СКРИПТА СОЗДАНИЯ ФАЙЛОВ И ДИРЕКТОРИЙ")
print("="*60 + "\n")

# Создаём директории
wrkDirs = create_directories(hmDir)

# Cоздаём текстовые файлы
print(wrkDirs)
raw_dir = Path(wrkDirs['rawDir'])
created_files = create_text_files(raw_dir)

# Создаём файл в кодировке iso-8859-1
data = "Hello world, hello Python!"
fName = f"{wrkDirs['rawDir']}/iso8859-1.txt"
try:
    with open(fName, "w", encoding="iso-8859-1") as f:
        f.write(data)
        logger.info(f"Файл создан: {fName} (кодировка: iso-8859-1)")
except Exception as e:
    logger.error(f"Ошибка при создании файла {fName}: {e}")

# Создаём случайные файлы
create_random_files(raw_dir, count=5)

logsDir = Path(log_dir)
# Логируем содержимое
log_directory_contents(raw_dir, logsDir)

# Создаём итоговый отчёт
create_summary_log(raw_dir, logsDir, created_files)

print("="*60)
print("🚀 ПРОЦЕССОР ФАЙЛОВ: ЧТЕНИЕ, ПРЕОБРАЗОВАНИЕ, СЕРИАЛИЗАЦИЯ")
print("="*60)

    
processed_dir = Path("/Users/v.ant/project_root/data/processed")
output_dir = Path("/Users/v.ant/project_root/outputs")

# Обрабатываем файлы @@@@@@@
processed_files = process_files(raw_dir, processed_dir)

# Сериализуем в JSON
if processed_files:
    json_file = serialize_to_json(processed_files, output_dir)
    # Выводим сводку
    print_summary(processed_files, json_file)
else:
    print("\n⚠️ Нет файлов для обработки")

print("\n" + "="*60)
print("✅ СКРИПТ УСПЕШНО ВЫПОЛНЕН")
print("="*60)
print(f"\n📄 Лог-файлы находятся в {log_dir}")
print(f"   • script.log - основной лог выполнения")
print(f"   • directory_contents.log - детальное содержимое raw/")
print(f"   • summary.log - итоговый отчёт")
