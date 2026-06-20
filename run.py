from config import DATA_DIR
from src.analyzer import OrderAnalyzer

def main():
    analyzer = OrderAnalyzer()
    stats = analyzer.process_all(DATA_DIR)
    print(f"Обработано файлов: {stats['processed']}, "
        f"ошибок: {stats['errors']}, "
        f"найдено файлов: {stats['files_found']}")

if __name__ == "__main__":
    main()
