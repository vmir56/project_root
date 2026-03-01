from myLibs.common import *
from myLibs import *
#
processed_dir = output_dir = raw_dir = (Path)
home = Path.home()
hmDir = str(home)
log_dir = f"{hmDir}/project_root/logs"
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format=u'[LINE:%(lineno)d]# %(levelname)-8s [%(asctime)s]  %(message)s',
    handlers=[
        logging.FileHandler(str(f'{log_dir}/script.log'), encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def insLogger(func):
    def wrapper(*args, **kwargs):
        logger.info(f"Выполняется: {func.__name__}")
        Ret = func(*args, **kwargs)
        logger.info(f"Завершилось исполнение: {func.__name__}")
        return Ret
    return wrapper # @insLogger

@insLogger
def create_directories(hmDir)->dict:
    """
    Создаёт директории
    """
    rawDir = f"{hmDir}/project_root/data/raw"
    os.makedirs(rawDir, exist_ok=True)
    if os.path.isdir(rawDir):
        logger.info(f"Директория создана: {rawDir}")
        
    procDir = f"{hmDir}/project_root/data/processed"
    os.makedirs(procDir, exist_ok=True)
    if os.path.isdir(procDir):
        logger.info(f"Директория создана: {procDir}")

    outDir = f"{hmDir}/project_root/outputs"
    os.makedirs(outDir, exist_ok=True)
    if os.path.isdir(outDir):
        logger.info(f"Директория создана: {outDir}")

    bkupDir = f"{hmDir}/project_root/backups"
    os.makedirs(bkupDir, exist_ok=True)
    if os.path.isdir(bkupDir):
        logger.info(f"Директория создана: {bkupDir}")

    return {'rawDir': rawDir, 'procDir': procDir, 'outDir': outDir, 'bkupDir': bkupDir}

def create_text_files(raw_dir):
    """Создаёт текстовые файлы с разным содержимым и кодировками"""
    
    files_data = [
        {
            'name': 'russian_utf8.txt',
            'encoding': 'utf-8',
            'content': """Привет, мир!
Это файл на русском языке в кодировке UTF-8.
Здесь есть разные символы: ё, й, ы, э, ю, я.
Строка с числами: 1234567890
Строка со спецсимволами: !@#$%^&*()_+
Сегодня отличный день для программирования!"""
        },
        {
            'name': 'english_utf8.txt',
            'encoding': 'utf-8',
            'content': """Hello, world!
This is an English text file in UTF-8 encoding.
Python is awesome for automation tasks.
Line with numbers: 1234567890
Line with special chars: !@#$%^&*()_+
Have a nice day!"""
        },
        {
            'name': 'german_utf8.txt',
            'encoding': 'utf-8',
            'content': """Hallo, Welt!
Diese Datei ist auf Deutsch in UTF-8-Kodierung.
Hier gibt es Umlaute: ä, ö, ü, ß.
Zeile mit Zahlen: 1234567890
Zeile mit Sonderzeichen: !@#$%^&*()_+
Schönen Tag noch!"""
        },
        {
            'name': 'french_utf8.txt',
            'encoding': 'utf-8',
            'content': """Bonjour, le monde!
Ce fichier est en français avec l'encodage UTF-8.
Accents: é, è, ê, ë, ç, à, ù.
Ligne avec des chiffres: 1234567890
Ligne avec des caractères spéciaux: !@#$%^&*()_+
Bonne journée!"""
        },
        {
            'name': 'mixed_utf8.txt',
            'encoding': 'utf-8',
            'content': """Привет, world!
Это смешанный файл в кодировке UTF-8.
Here are both English and Russian words: программирование, automation.
Numbers: 1234567890
Special: !@#$%^&*()_+
Кодировки - это интересно!"""
        },
        {
            'name': 'spanish_utf8.txt',
            'encoding': 'utf-8',
            'content': """¡Hola, mundo!
Este archivo está en español con codificación UTF-8.
Aquí hay letras especiales: ñ, á, é, í, ó, ú, ü.
Línea con números: 1234567890
Línea con caracteres especiales: !@#$%^&*()_+
¡Que tengas un buen día!"""
        },
        {
            'name': 'chinese_utf8.txt',
            'encoding': 'utf-8',
            'content': """你好，世界！
这是一个中文文件，使用UTF-8编码。
这里有一些汉字：我，你，他，她，它。
数字行：1234567890
特殊字符行：！@＃¥％……＆*（）——+
祝你今天愉快！"""
        },
        {
            'name': 'japanese_utf8.txt',
            'encoding': 'utf-8',
            'content': """こんにちは、世界！
これは日本語のファイルで、UTF-8エンコーディングを使用しています。
ここにいくつかの漢字があります：私、あなた、彼、彼女、それ。
数字の行：1234567890
特殊文字の行：！@＃¥％……＆*（）——+
良い一日を！"""
        }
    ]
    
    created_files = []
    
    for file_info in files_data:
        file_path = raw_dir / file_info['name']
        
        try:
            with open(file_path, 'w', encoding=file_info['encoding']) as f:
                f.write(file_info['content'])
            
            # Получаем информацию о файле
            stat = file_path.stat()
            created_files.append({
                'name': file_info['name'],
                'path': str(file_path),
                'encoding': file_info['encoding'],
                'size': stat.st_size,
                'created': datetime.datetime.fromtimestamp(stat.st_ctime)
            })
            
            logger.info(f"Файл создан: {file_info['name']} (кодировка: {file_info['encoding']}, размер: {stat.st_size} байт)")
            
        except Exception as e:
            logger.error(f"Ошибка при создании файла {file_info['name']}: {e}")
    
    return created_files

def create_random_files(raw_dir, count=5):
    """Создаёт дополнительные случайные файлы"""
    
    languages = [
        ('русский', 'utf-8', 'Это случайный файл на русском языке.'),
        ('english', 'utf-8', 'This is a random English file.'),
        ('deutsch', 'utf-8', 'Dies ist eine zufällige Datei auf Deutsch.'),
        ('français', 'utf-8', 'Ceci est un fichier aléatoire en français.'),
        ('español', 'utf-8', 'Este es un archivo aleatorio en español.'),
        ('中文', 'utf-8', '这是一个随机的中文文件。'),
        ('日本語', 'utf-8', 'これはランダムな日本語ファイルです。')
    ]
    
    for i in range(count):
        lang, encoding, text = random.choice(languages)
        filename = f"random_{i+1}_{lang}.txt"
        file_path = raw_dir / filename
        
        content = f"""{text}
Этот файл создан автоматически.
Дата создания: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Случайное число: {random.randint(1, 1000)}
Кодировка: {encoding}
Язык: {lang}

Специальные символы для теста:
• Французский: é è ê ë ç à ù
• Немецкий: ä ö ü ß
• Испанский: ñ á é í ó ú ü
• Русский: й ц у к е н г ш щ з х ъ
• Китайский: 你 好 世 界
• Японский: こ ん に ち は
"""
        
        try:
            with open(file_path, 'w', encoding=encoding) as f:
                f.write(content)
            
            logger.info(f"Случайный файл создан: {filename} (кодировка: {encoding})")
            
        except Exception as e:
            logger.error(f"Ошибка при создании случайного файла {filename}: {e}")

def log_directory_contents(raw_dir, log_dir):
    """Логирует содержимое директории raw"""
    
    log_file = Path(log_dir) / 'directory_contents.log'
    
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(f"СОДЕРЖИМОЕ ДИРЕКТОРИИ {raw_dir}\n")
        f.write(f"Дата и время проверки: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 60 + "\n\n")
        
        for file_path in sorted(raw_dir.iterdir()):
            if file_path.is_file():
                stat = file_path.stat()
                created = datetime.datetime.fromtimestamp(stat.st_ctime)
                modified = datetime.datetime.fromtimestamp(stat.st_mtime)
                
                # Пробуем определить кодировку
                encoding = "utf-8 (предположительно)"
                
                f.write(f"Файл: {file_path.name}\n")
                f.write(f"  Размер: {stat.st_size} байт\n")
                f.write(f"  Создан: {created.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"  Изменён: {modified.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"  Права доступа: {oct(stat.st_mode)[-3:]}\n")
                f.write(f"  Кодировка: {encoding}\n")
                f.write("-" * 40 + "\n")
    
    logger.info(f"Содержимое директории записано в {log_file}")

def create_summary_log(raw_dir, log_dir, created_files):
    """Создаёт итоговый лог-файл"""
    
    summary_file = log_dir / 'summary.log'
    
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write("ИТОГОВЫЙ ОТЧЁТ О ВЫПОЛНЕНИИ\n")
        f.write("=" * 60 + "\n")
        f.write(f"Дата и время запуска: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        f.write("СОЗДАННЫЕ ДИРЕКТОРИИ:\n")
        f.write(f"  • {raw_dir}\n")
        f.write(f"  • {log_dir}\n\n")
        
        f.write("СОЗДАННЫЕ ФАЙЛЫ:\n")
        for file_info in created_files:
            f.write(f"  • {file_info['name']}\n")
            f.write(f"    - Кодировка: {file_info['encoding']}\n")
            f.write(f"    - Размер: {file_info['size']} байт\n")
            f.write(f"    - Время создания: {file_info['created'].strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        f.write("\nСТАТИСТИКА:\n")
        f.write(f"  Всего файлов: {len(created_files)}\n")
        f.write(f"  Общий размер: {sum(f['size'] for f in created_files)} байт\n")
        f.write(f"  Использованные кодировки: {', '.join(set(f['encoding'] for f in created_files))}\n")
    
    logger.info(f"Итоговый отчёт сохранён в {summary_file}")

# Next

def swap_case(text: str) -> str:
    """Заменяет заглавные буквы на строчные и наоборот"""
    return text.swapcase()

def detect_encoding(file_path: Path) -> str:
    """
    Определяет кодировку файла.
    Сначала пробует chardet, если не получается - возвращает utf-8 по умолчанию.
    """
    try:
        with open(file_path, 'rb') as f:
            raw_data = f.read()
            
        # Пробуем определить кодировку
        result = chardet.detect(raw_data)
        encoding = result['encoding'] if result['encoding'] else 'utf-8'
        confidence = result['confidence']
        
        print(f"    Определена кодировка: {encoding} (уверенность: {confidence:.2f})")
        return encoding
        
    except Exception as e:
        print(f"    ⚠️ Не удалось определить кодировку, используется utf-8: {e}")
        return 'utf-8'

def read_file_safe(file_path: Path) -> tuple[str, str]:
    """
    Безопасно читает файл с определением кодировки.
    Возвращает (содержимое, использованная_кодировка)
    """
    encoding = detect_encoding(file_path)
    
    # Пробуем прочитать с определённой кодировкой
    try:
        with open(file_path, 'r', encoding=encoding) as f:
            content = f.read()
        return content, encoding
    except UnicodeDecodeError:
        # Если не получилось, пробуем другие популярные кодировки
        fallback_encodings = ['utf-8', 'cp1251', 'iso-8859-1', 'cp1252']
        
        for enc in fallback_encodings:
            if enc == encoding:
                continue
            try:
                with open(file_path, 'r', encoding=enc) as f:
                    content = f.read()
                print(f"    ✅ Удалось прочитать с кодировкой: {enc}")
                return content, enc
            except UnicodeDecodeError:
                continue
        
        # Если ничего не помогло
        raise ValueError(f"Не удалось прочитать файл {file_path} ни с одной кодировкой")


def process_files(raw_dir: Path, processed_dir: Path) -> List[Dict[str, Any]]:
    """
    Обрабатывает все файлы из raw_dir:
    - читает с определением кодировки
    - преобразует регистр
    - сохраняет в processed_dir
    """
    print("\n🔄 ОБРАБОТКА ФАЙЛОВ:")
    
    # Получаем все файлы в raw_dir
    files = [f for f in raw_dir.iterdir() if f.is_file()]
    
    if not files:
        print("  ⚠️ В директории raw нет файлов")
        return []
    
    processed_files = []
    
    for i, file_path in enumerate(files, 1):
        print(f"\n  [{i}] Обработка: {file_path.name}")
        
        try:
            # Читаем исходный файл
            content, encoding_used = read_file_safe(file_path)
            original_size = file_path.stat().st_size
            modified_time = datetime.datetime.fromtimestamp(file_path.stat().st_mtime)
            
            print(f"    Исходный размер: {original_size} байт")
            print(f"    Последнее изменение: {modified_time.strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Преобразуем регистр
            transformed_content = swap_case(content)
            
            # Формируем имя для обработанного файла
            stem = file_path.stem
            suffix = file_path.suffix
            new_filename = f"{stem}_processed{suffix}"
            new_file_path = processed_dir / new_filename
            
            # Сохраняем обработанный файл
            with open(new_file_path, 'w', encoding='utf-8') as f:
                f.write(transformed_content)
            
            new_size = new_file_path.stat().st_size
            
            # Сохраняем информацию о файле
            file_info = {
                'original_name': file_path.name,
                'processed_name': new_filename,
                'original_encoding': encoding_used,
                'original_size': original_size,
                'processed_size': new_size,
                'modified_time': modified_time.isoformat(),
                'original_content_preview': content[:200] + ('...' if len(content) > 200 else ''),
                'transformed_content_preview': transformed_content[:200] + ('...' if len(transformed_content) > 200 else '')
            }
            
            processed_files.append(file_info)
            print(f"    ✅ Сохранён: {new_filename} (размер: {new_size} байт)")
            
        except Exception as e:
            print(f"    ❌ Ошибка при обработке {file_path.name}: {e}")
    
    return processed_files

