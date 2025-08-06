import os
import shutil
import time
from pathlib import Path


def clean_temp_files(
        temp_dirs=None,
        extensions=None,
        min_age_days=7,
        dry_run=False,
):
    if temp_dirs is None:
        temp_dirs = [
            os.getenv("TEMP", "/tmp"),
            os.getenv("TMP", ""),

            #winda
            os.path.expanduser("~\\AppData\\Local\\Temp"),
            os.path.expanduser("~\\AppData\\Local\\Microsoft\\Windows\\INetCache"),
            os.path.expanduser("~\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\Cache"),
            os.path.expanduser("~\\AppData\\Local\\CrashDumps"),
            "C:\\Windows\\Temp",

            #linux/macos
            "/var/tmp",
            "/var/cache",
            os.path.expanduser("~/.cache"),
            os.path.expanduser("~/.thumbnails"),

            #браузери
            os.path.expanduser("~/.mozilla/firefox/*.default-release/cache/"),
            os.path.expanduser("~/.config/google-chrome/Default/Cache/"),
            os.path.expanduser("~/Library/Caches/Google/Chrome/"),  #macos

            os.path.expanduser("~/Downloads"),
            os.path.expanduser("~/.local/share/Trash"), #linux корзина
        ]

    if extensions is None:
        extensions = [".tmp", ".log", ".bak", ".dmp", ".cache", ".temp", ".old"]

    deleted_files = 0
    total_freed = 0  #в байтах

    for temp_dir in temp_dirs:
        try:
            temp_dir = os.path.expanduser(temp_dir)
            if not temp_dir or not os.path.exists(temp_dir):
                continue

            print(f"\n🔍 Сканування {temp_dir}...")

            for root, _, files in os.walk(temp_dir):
                for file in files:
                    file_path = Path(root) / file
                    try:
                        if (file_path.suffix.lower() in extensions
                                or file_path.stat().st_mtime < (time.time() - min_age_days * 86400)):
                            file_size = file_path.stat().st_size
                            if dry_run:
                                print(f"🚧 (тест): {file_path}")
                            else:
                                if file_path.is_file():
                                    file_path.unlink()
                                else:
                                    shutil.rmtree(file_path)
                                print(f"🗑️ Видалено: {file_path}")
                                deleted_files += 1
                                total_freed += file_size
                    except Exception as e:
                        print(f"❌ Помилка при обробці {file_path}: {e}")

        except Exception as e:
            print(f"⚠️ Помилка доступу до {temp_dir}: {e}")

    print("\n📊 Результат:")
    print(f"- Видалено файлів: {deleted_files}")
    print(f"- Звільнено місця: {total_freed / (1024 ** 2):.2f} MB")


if __name__ == "__main__":
    clean_temp_files(dry_run=True)