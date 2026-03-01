from myLibs.common import *
#
hmDir = Path(__file__).resolve().parent
LibsPath = f"{hmDir}/myLibs"
if LibsPath not in sys.path:
    sys.path.insert(0, LibsPath)
from myLibs import *
"""Основная функция"""
print("="*60)
print("🚀 СОЗДАНИЕ РЕЗЕРВНОЙ КОПИИ")
print("="*60)

# Пути
source     = f"{str(hmDir)}/project_root/data"
backup_dir = f"{str(hmDir)}/project_root/backups"

try:
    creator = BackupCreator(source, backup_dir)
    backup_file = creator.create_backup()
    
    if backup_file:
        print(f"\n📋 Все бэкапы в директории:")
        for i, b in enumerate(creator.list_backups()[:5], 1):
            size = b.stat().st_size / 1024 / 1024
            print(f"   {i}. {b.name} ({size:.2f} MB)")
    
except Exception as e:
    print(f"❌ Ошибка: {e}")

print("\n" + "="*60)
print("✅ РАБОТА ЗАВЕРШЕНА")
print("="*60)
