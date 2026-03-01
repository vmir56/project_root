"""
Скрипт для создания резервной копии директории data/
Архив сохраняется в /Users/v.ant/project_root/backups/backup_YYYYMMDD.zip
"""
from myLibs.common import *
#
class BackupCreator:
    """Класс для создания резервных копий"""
    
    def __init__(self, source_dir: str, backup_dir: str):
        """
        Args:
            source_dir: Директория для бэкапа (/Users/v.ant/project_root/data)
            backup_dir: Директория для сохранения архивов
        """
        self.source_dir = Path(source_dir).expanduser().resolve()
        self.backup_dir = Path(backup_dir).expanduser().resolve()
        
        # Создаём директорию для бэкапов, если её нет
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"📁 Источник: {self.source_dir}")
        print(f"📁 Бэкапы: {self.backup_dir}")
    
    def get_backup_filename(self) -> str:
        """Генерирует имя файла бэкапа: backup_20250227.zip"""
        today = datetime.datetime.now().strftime("%Y%m%d")
        return f"backup_{today}.zip"
    
    def get_all_files(self) -> List[Path]:
        """Рекурсивно собирает все файлы в source_dir"""
        if not self.source_dir.exists():
            raise FileNotFoundError(f"Директория {self.source_dir} не существует")
        
        files = []
        for item in self.source_dir.rglob('*'):
            if item.is_file():
                files.append(item)
        
        return files
    
    def create_backup(self) -> Path:
        """
        Создаёт zip-архив со всеми файлами из source_dir
        
        Returns:
            Path: Путь к созданному архиву
        """
        backup_file = self.backup_dir / self.get_backup_filename()
        
        # Собираем все файлы
        files_to_backup = self.get_all_files()
        
        if not files_to_backup:
            print("⚠️ Нет файлов для бэкапа")
            return None
        
        print(f"\n📦 Создание архива: {backup_file}")
        print(f"   Найдено файлов: {len(files_to_backup)}")
        
        total_size = 0
        with zipfile.ZipFile(backup_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in files_to_backup:
                # Вычисляем относительный путь для сохранения структуры
                arcname = file_path.relative_to(self.source_dir.parent)
                zipf.write(file_path, arcname)
                
                file_size = file_path.stat().st_size
                total_size += file_size
                print(f"   ➕ Добавлен: {arcname} ({file_size} байт)")
        
        archive_size = backup_file.stat().st_size
        print(f"\n✅ Архив создан успешно!")
        print(f"   📍 Путь: {backup_file}")
        print(f"   📊 Размер архива: {archive_size} байт ({archive_size/1024/1024:.2f} MB)")
        print(f"   📦 Сжато {len(files_to_backup)} файлов, общий размер: {total_size} байт ({total_size/1024/1024:.2f} MB)")
        
        return backup_file
    
    def list_backups(self) -> List[Path]:
        """Возвращает список всех бэкапов в директории"""
        backups = sorted(self.backup_dir.glob("backup_*.zip"), reverse=True)
        return backups
    
    def get_latest_backup(self) -> Path:
        """Возвращает самый свежий бэкап"""
        backups = self.list_backups()
        return backups[0] if backups else None


"""
Скрипт для восстановления данных из резервной копии
Использует штатную утилиту zip на macOS (или встроенный zipfile)
"""


class BackupRestore:
    """Класс для восстановления данных из бэкапа"""
    
    def __init__(self, backup_dir: str, restore_root: str):
        """
        Args:
            backup_dir: Директория с бэкапами
            restore_root: Корневая директория для восстановления (project_root)
        """
        self.backup_dir = Path(backup_dir).expanduser().resolve()
        self.restore_root = Path(restore_root).expanduser().resolve()
        
        print(f"📁 Бэкапы: {self.backup_dir}")
        print(f"📁 Восстановление в: {self.restore_root}")
    
    def list_backups(self) -> list:
        """Возвращает список всех бэкапов с информацией"""
        backups = []
        for backup_file in sorted(self.backup_dir.glob("backup_*.zip"), reverse=True):
            stat = backup_file.stat()
            backups.append({
                'path': backup_file,
                'name': backup_file.name,
                'size': stat.st_size,
                'modified': datetime.datetime.fromtimestamp(stat.st_mtime),
                'date': backup_file.stem.replace('backup_', '')
            })
        return backups
    
    def get_backup_by_date(self, date_str: str) -> Optional[Path]:
        """Возвращает бэкап по дате (формат YYYYMMDD)"""
        backup_file = self.backup_dir / f"backup_{date_str}.zip"
        return backup_file if backup_file.exists() else None
    
    def get_latest_backup(self) -> Optional[Path]:
        """Возвращает самый свежий бэкап"""
        backups = list(self.backup_dir.glob("backup_*.zip"))
        return max(backups, key=lambda p: p.stat().st_mtime) if backups else None
    
    def restore_with_zipfile(self, backup_path: Path, target_dir: Path) -> bool:
        """
        Восстановление с использованием встроенного zipfile
        """
        try:
            print(f"\n🔄 Распаковка {backup_path.name}...")
            
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                # Проверяем целостность архива
                test_result = zipf.testzip()
                if test_result:
                    print(f"❌ Архив повреждён: {test_result}")
                    return False
                
                # Извлекаем все файлы
                zipf.extractall(target_dir)
                
                # Проверяем количество извлечённых файлов
                extracted = len(zipf.namelist())
                print(f"✅ Извлечено {extracted} файлов/директорий")
                
            return True
            
        except Exception as e:
            print(f"❌ Ошибка при распаковке: {e}")
            return False
    
    def restore_with_system_zip(self, backup_path: Path, target_dir: str) -> bool:
        """
        Восстановление с использованием системной утилиты unzip (macOS/Linux)
        """
        try:
            # Создаём целевую директорию, если её нет
            os.makedirs(target_dir, exist_ok=True)
            print(backup_path)
            # Команда для распаковки с сохранением структуры
            cmd = ['unzip', '-o', str(backup_path), '-d', target_dir]
            print(f"\n🔄 Выполнение: {' '.join(cmd)}")
            ###
            result = subprocess.run(cmd, text=True)
            #result = subprocess.run(cmd, capture_output=True, text=True)
            ###
            if result.returncode == 0:
                print(f"✅ Распаковка выполнена успешно")
                # Парсим вывод для статистики
                lines = result.stdout.split('\n')
                file_count = len([l for l in lines if 'inflating:' in l or 'extracting:' in l])
                print(f"   Извлечено файлов: {file_count}")
                return True
            else:
                print(f"❌ Ошибка распаковки: {result.stderr}")
                return False
                
        except FileNotFoundError:
            print("⚠️ Системная утилита unzip не найдена, использую встроенную...")
            return self.restore_with_zipfile(backup_path, Path(target_dir))
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            print("&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&3")
            return False
    
    def restore(self, backup_date: str = None, use_system_zip: bool = True) -> bool:
        """
        Восстанавливает данные из бэкапа
        
        Args:
            backup_date: Дата бэкапа в формате YYYYMMDD (если None - последний)
            use_system_zip: Использовать системный unzip (True) или zipfile (False)
        """
        # Определяем какой бэкап восстанавливать
        if backup_date:
            backup_path = self.get_backup_by_date(backup_date)
            if not backup_path:
                print(f"❌ Бэкап за {backup_date} не найден")
                return False
        else:
            backup_path = self.get_latest_backup()
            if not backup_path:
                print("❌ Бэкапы не найдены")
                return False
        
        print(f"\n📦 Выбран бэкап: {backup_path.name}")
        print(f"   Размер: {backup_path.stat().st_size / 1024 / 1024:.2f} MB")
        
        # Восстанавливаем
        if use_system_zip:
            return self.restore_with_system_zip(backup_path, str(self.restore_root))
        else:
            return self.restore_with_zipfile(backup_path, self.restore_root)
    
    def verify_restore(self, backup_date: str = None) -> bool:
        """
        Проверяет целостность восстановленных данных,
        сравнивая с содержимым архива
        """
        if backup_date:
            backup_path = self.get_backup_by_date(backup_date)
        else:
            backup_path = self.get_latest_backup()
        
        if not backup_path:
            print("❌ Бэкап не найден")
            return False
        
        print(f"\n🔍 Проверка целостности {backup_path.name}...")
        
        try:
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                # Проверяем архив
                bad_file = zipf.testzip()
                if bad_file:
                    print(f"❌ Архив повреждён: {bad_file}")
                    return False
                
                # Проверяем каждый файл
                all_good = True
                for file_info in zipf.infolist():
                    restored_path = self.restore_root / file_info.filename
                    
                    if not restored_path.exists():
                        print(f"❌ Отсутствует: {file_info.filename}")
                        all_good = False
                        continue
                    
                    # Сравниваем размеры
                    if restored_path.stat().st_size != file_info.file_size:
                        print(f"❌ Размер не совпадает: {file_info.filename}")
                        all_good = False
                
                if all_good:
                    print(f"✅ Все файлы успешно восстановлены и соответствуют архиву")
                
                return all_good
                
        except Exception as e:
            print(f"❌ Ошибка проверки: {e}")
            return False

