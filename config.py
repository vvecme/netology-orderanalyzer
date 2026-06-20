from pathlib import Path

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
LOGS_DIR = BASE_DIR / "logs"

OUTPUT_FILENAME = "summary_report.csv"
LOG_FILENAME = "errors.log"

STATUS_COLUMN = "status"
DELIVERED_VALUE = "Delivered"

# Ожидаемые колонки
EXPECTED_COLUMNS = [
	"order_id",
	"person_id",
	"order_date",
	"status",
	"total_amount",
	"currency",
	"payment_method",
	"shipping_method",
	"notes"
]
