#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Скрипт для валидации JSON-файла с информацией о файлах
используя JSON Schema
"""
from myLibs.common import *
#
class JSONValidator:
    """Класс для валидации JSON с использованием JSON Schema"""
    
    # JSON Schema для проверки структуры FileInfo
    FILE_INFO_SCHEMA = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "type": "object",
        "required": ["generated", "source_directory", "total_files", "files"],
        "properties": {
            "generated": {
                "type": "string",
                "format": "date-time",
                "description": "Дата и время генерации отчёта"
            },
            "source_directory": {
                "type": "string",
                "description": "Исходная директория"
            },
            "total_files": {
                "type": "integer",
                "minimum": 0,
                "description": "Общее количество файлов"
            },
            "files": {
                "type": "array",
                "minItems": 0,
                "items": {
                    "type": "object",
                    "required": ["filename", "full_path", "size_bytes", "created", "modified"],
                    "properties": {
                        "filename": {
                            "type": "string",
                            "minLength": 1,
                            "description": "Имя файла"
                        },
                        "full_path": {
                            "type": "string",
                            "minLength": 1,
                            "description": "Полный путь к файлу"
                        },
                        "size_bytes": {
                            "type": "integer",
                            "minimum": 0,
                            "description": "Размер файла в байтах"
                        },
                        "created": {
                            "type": "string",
                            "format": "date-time",
                            "description": "Дата создания файла"
                        },
                        "modified": {
                            "type": "string",
                            "format": "date-time",
                            "description": "Дата последнего изменения файла"
                        }
                    },
                    "additionalProperties": False
                }
            }
        },
        "additionalProperties": False
    }
    
    def __init__(self):
        self.schema = self.FILE_INFO_SCHEMA
    
    def validate_json(self, json_data: Dict[str, Any]) -> List[str]:
        """
        Проверяет JSON-данные на соответствие схеме
        
        Returns:
            List[str]: Список ошибок валидации (пустой, если ошибок нет)
        """
        errors = []
        
        try:
            # Проверяем соответствие схеме
            validate(instance=json_data, schema=self.schema)
            
        except ValidationError as e:
            # Ошибка валидации - данные не соответствуют схеме
            error_msg = f"Ошибка валидации в {'.'.join(str(p) for p in e.path)}: {e.message}"
            errors.append(error_msg)
            
            # Добавляем информацию о том, что ожидалось и что получено
            if e.instance:
                errors.append(f"  Получено: {json.dumps(e.instance, ensure_ascii=False)[:200]}")
            if e.schema:
                errors.append(f"  Ожидалось: {json.dumps(e.schema.get('type', 'unknown'), ensure_ascii=False)}")
                
        except SchemaError as e:
            # Ошибка в самой схеме (маловероятно, но на всякий случай)
            errors.append(f"Ошибка в схеме JSON: {e}")
            
        except Exception as e:
            errors.append(f"Неизвестная ошибка: {e}")
        
        return errors
    
    def validate_file(self, json_file_path: str) -> Dict[str, Any]:
        """
        Проверяет JSON-файл и возвращает отчёт о валидации
        
        Returns:
            Dict: Отчёт с результатами валидации
        """
        report = {
            'file': json_file_path,
            'valid': False,
            'errors': [],
            'warnings': [],
            'stats': {}
        }
        
        try:
            # Читаем JSON-файл
            with open(json_file_path, 'r', encoding='utf-8') as f:
                json_data = json.load(f)
            
            # Проверяем базовую структуру (наличие ключей)
            required_root_keys = ['generated', 'source_directory', 'total_files', 'files']
            for key in required_root_keys:
                if key not in json_data:
                    report['errors'].append(f"Отсутствует обязательное поле: {key}")
            
            if report['errors']:
                return report
            
            # Проверяем соответствие total_files и количества файлов
            if len(json_data['files']) != json_data['total_files']:
                report['warnings'].append(
                    f"total_files ({json_data['total_files']}) не соответствует "
                    f"реальному количеству файлов ({len(json_data['files'])})"
                )
            
            # Валидация по схеме
            errors = self.validate_json(json_data)
            report['errors'].extend(errors)
            
            # Собираем статистику
            report['stats'] = {
                'total_files_claimed': json_data.get('total_files', 0),
                'total_files_actual': len(json_data.get('files', [])),
                'file_sizes': [f['size_bytes'] for f in json_data.get('files', [])],
                'total_size_bytes': sum(f['size_bytes'] for f in json_data.get('files', []))
            }
            
            report['valid'] = len(report['errors']) == 0
            
        except json.JSONDecodeError as e:
            report['errors'].append(f"Ошибка парсинга JSON: {e}")
        except FileNotFoundError:
            report['errors'].append(f"Файл не найден: {json_file_path}")
        except Exception as e:
            report['errors'].append(f"Неожиданная ошибка: {e}")
        
        return report
    
    def print_validation_report(self, report: Dict[str, Any]):
        """Красиво выводит отчёт о валидации"""
        print("\n" + "="*60)
        print("📋 ОТЧЁТ О ВАЛИДАЦИИ JSON")
        print("="*60)
        
        print(f"\n📄 Файл: {report['file']}")
        print(f"✅ Валидность: {'ДА' if report['valid'] else 'НЕТ'}")
        
        if report['stats']:
            print(f"\n📊 Статистика:")
            print(f"   • Заявлено файлов: {report['stats']['total_files_claimed']}")
            print(f"   • Фактически файлов: {report['stats']['total_files_actual']}")
            print(f"   • Общий размер: {report['stats']['total_size_bytes']} байт")
            
            if report['stats']['file_sizes']:
                avg_size = sum(report['stats']['file_sizes']) / len(report['stats']['file_sizes'])
                print(f"   • Средний размер: {avg_size:.0f} байт")
                print(f"   • Минимальный размер: {min(report['stats']['file_sizes'])} байт")
                print(f"   • Максимальный размер: {max(report['stats']['file_sizes'])} байт")
        
        if report['warnings']:
            print(f"\n⚠️ ПРЕДУПРЕЖДЕНИЯ ({len(report['warnings'])}):")
            for warning in report['warnings']:
                print(f"   • {warning}")
        
        if report['errors']:
            print(f"\n❌ ОШИБКИ ({len(report['errors'])}):")
            for i, error in enumerate(report['errors'], 1):
                print(f"   {i}. {error}")
        elif report['valid']:
            print("\n✅ JSON полностью соответствует схеме!")
        
        print("\n" + "="*60)



def serialize_to_json(processed_files: List[Dict], output_dir: Path):
    """
    Сериализует информацию об обработанных файлах в JSON
    """
    print("\n📦 СЕРИАЛИЗАЦИЯ В JSON:")
    
    output_file = output_dir / 'processed_data.json'
    
    # Формируем структуру данных
    data = {
        'generated': datetime.datetime.now().isoformat(),
        'total_files': len(processed_files),
        'files': []
    }
    raw_dir = Path("/Users/v.ant/project_root/data/raw")
    processed_dir = Path("/Users/v.ant/project_root/data/processed")
    output_dir = Path("/Users/v.ant/project_root/data/output")
 
    # Добавляем информацию о каждом файле
    #print(os.path.expanduser('~'),"\n\n\n&&&&&", f"\"{os.getcwd()}\"")

    for file_info in processed_files:
        # Полный путь к обработанному файлу
        processed_path = processed_dir / file_info['processed_name']

        #print(f"&&&{processed_path}\n\n")
        # Читаем полное содержимое обработанного файла
        try:
            with open(processed_path, 'r', encoding='utf-8') as f:
                full_content = f.read()
        except Exception as e:
            full_content = f"Ошибка чтения содержимого: {e}"
        
        # Читаем исходный файл для полного текста
        original_path = Path(raw_dir) / file_info['original_name']
        try:
            with open(original_path, 'r', encoding=file_info['original_encoding']) as f:
                original_full = f.read()
        except Exception as e:
            original_full = f"Ошибка чтения исходного файла: {e}"
        
        file_entry = {
            'file_name': file_info['processed_name'],
            'original_name': file_info['original_name'],
            'original_encoding': file_info['original_encoding'],
            'original_text': original_full,
            'transformed_text': full_content,
            'original_size_bytes': file_info['original_size'],
            'processed_size_bytes': file_info['processed_size'],
            'last_modified': file_info['modified_time']
        }
        
        data['files'].append(file_entry)
    
    # Сохраняем JSON
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    file_size = output_file.stat().st_size
    print(f"  ✅ JSON-файл создан: {output_file}")
    print(f"     Размер: {file_size} байт")
    print(f"     Содержит информацию о {len(processed_files)} файлах")
    
    return output_file


def print_summary(processed_files: List[Dict], json_file: Path):
    """Выводит краткую сводку о выполненной работе"""
    
    print("\n" + "="*60)
    print("📊 ИТОГОВАЯ СВОДКА")
    print("="*60)
    
    print(f"\n✅ Обработано файлов: {len(processed_files)}")
    
    if processed_files:
        print("\n📄 Обработанные файлы:")
        for i, file_info in enumerate(processed_files, 1):
            print(f"  {i}. {file_info['original_name']} → {file_info['processed_name']}")
            print(f"     Размер: {file_info['original_size']} → {file_info['processed_size']} байт")
            print(f"     Кодировка: {file_info['original_encoding']}")
    
    print(f"\n📦 JSON-файл: {json_file}")
    
    # Пример содержимого JSON
    if processed_files:
        print("\n🔍 Пример первого файла в JSON:")
        first = processed_files[0]
        print(f"  Имя: {first['processed_name']}")
        print(f"  Исходный текст (начало): {first['original_content_preview']}")
        print(f"  Преобразованный текст (начало): {first['transformed_content_preview']}")

@dataclass
class FileInfo:
    """Класс для хранения информации о файле"""
    filename: str
    full_path: str
    size_bytes: int
    created: str
    modified: str
    
    @classmethod
    def from_file(cls, file_path: Path) -> 'FileInfo':
        """Создаёт объект FileInfo из файла"""
        stat = file_path.stat()
        
        return cls(
            filename=file_path.name,
            full_path=str(file_path.absolute()),
            size_bytes=stat.st_size,
            created=datetime.datetime.fromtimestamp(stat.st_ctime).isoformat(),
            modified=datetime.datetime.fromtimestamp(stat.st_mtime).isoformat()
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразует объект в словарь (для JSON)"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'FileInfo':
        """Создаёт объект из словаря (после десериализации)"""
        return cls(**data)
    
    def __str__(self) -> str:
        return f"FileInfo({self.filename}, {self.size_bytes} bytes)"


class FileInfoCollector:
    """Сборщик информации о файлах"""
    
    def __init__(self, target_dir: str):
        self.target_dir = Path(target_dir).expanduser().resolve()
    
    def collect_files_info(self) -> List[FileInfo]:
        """Собирает информацию обо всех файлах в директории"""
        if not self.target_dir.exists():
            raise FileNotFoundError(f"Директория {self.target_dir} не существует")
        
        files_info = []
        for file_path in self.target_dir.glob('*'):
            if file_path.is_file():
                try:
                    file_info = FileInfo.from_file(file_path)
                    files_info.append(file_info)
                    print(f"   📄 {file_info.filename} - {file_info.size_bytes} байт")
                except Exception as e:
                    print(f"   ⚠️ Ошибка при обработке {file_path.name}: {e}")
        
        return files_info
    
    def save_to_json(self, files_info: List[FileInfo], output_file: str):
        """Сохраняет информацию в JSON-файл"""
        data = {
            'generated': datetime.datetime.now().isoformat(),
            'source_directory': str(self.target_dir),
            'total_files': len(files_info),
            'files': [f.to_dict() for f in files_info]
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ Данные сохранены в {output_file}")
        return output_file
    
    def load_from_json(self, json_file: str) -> List[FileInfo]:
        """Загружает информацию из JSON-файла"""
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        files_info = [FileInfo.from_dict(f) for f in data['files']]
        
        print(f"\n📋 Загружено {len(files_info)} файлов из {json_file}")
        print(f"   📁 Исходная директория: {data['source_directory']}")
        print(f"   🕐 Создано: {data['generated']}")
        
        return files_info
    
    def verify_restored_files(self, original_files: List[FileInfo], restored_files: List[FileInfo]) -> bool:
        """Проверяет соответствие оригинальных и восстановленных данных"""
        if len(original_files) != len(restored_files):
            print(f"❌ Количество файлов не совпадает: {len(original_files)} vs {len(restored_files)}")
            return False
        
        # Создаём словари для быстрого сравнения
        original_dict = {f.filename: f for f in original_files}
        restored_dict = {f.filename: f for f in restored_files}
        
        all_good = True
        for filename, original in original_dict.items():
            if filename not in restored_dict:
                print(f"❌ Отсутствует в восстановленных: {filename}")
                all_good = False
                continue
            
            restored = restored_dict[filename]
            
            if original.size_bytes != restored.size_bytes:
                print(f"❌ Размер не совпадает для {filename}: {original.size_bytes} vs {restored.size_bytes}")
                all_good = False
        
        if all_good:
            print("✅ Все файлы успешно восстановлены и соответствуют оригиналу")
        
        return all_good

