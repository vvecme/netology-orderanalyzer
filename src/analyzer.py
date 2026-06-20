import pandas as pd
import logging
from pathlib import Path
from typing import Optional, Dict
from config import (
	DATA_DIR, REPORTS_DIR, LOGS_DIR, OUTPUT_FILENAME,
	LOG_FILENAME, STATUS_COLUMN, DELIVERED_VALUE, EXPECTED_COLUMNS
)

class OrderAnalyzer:
	def __init__(self):
		LOGS_DIR.mkdir(parents=True, exist_ok=True)
		REPORTS_DIR.mkdir(parents=True, exist_ok=True)
		self.report_path = REPORTS_DIR / OUTPUT_FILENAME
		self._setup_logger()
		
	def _setup_logger(self):
		self.logger = logging.getLogger("OrderAnalyzer")
		self.logger.setLevel(logging.INFO)
		if not self.logger.handlers:
			fh = logging.FileHandler(LOGS_DIR / LOG_FILENAME,
									encoding="utf-8")
			fh.setLevel(logging.ERROR)
			formatter = logging.Formatter(
				"%(asctime)s - %(levelname)s - %(message)s"
			)
			fh.setFormatter(formatter)
			self.logger.addHandler(fh)
	
	def load_file(self, path: Path) -> Optional[pd.DataFrame]:
		try:
			df = pd.read_csv(path)
		except Exception as e:
			self.logger.error(
				f"Не удалось прочесть файл {path.name} : {e}"
			)
			return None
		
		missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
		if missing:
			self.logger.error(
				f"В файле {path.name} не хватает колонок: {missing}"
			)
			return None
		
		df["total_amount"] = pd.to_numeric(df["total_amount"],
											errors="coerce")
		return df
		
	def filter_delivered(self, df: pd.Dataframe) -> pd.DataFrame:
		return df[df[STATUS_COLUMN] == DELIVERED_VALUE]
	
	def calculate_metrics(self, df: pd.DataFrame) -> Dict:
		count = int(len(df))
		if count > 0:
			total_revenue = float(df["total_amount"].sum(skipna=True))
			avg = round(float(df["total_amount"].mean(skipna=True)), 2)
		else:
			total_revenue = 0.0
			avg = 0.0
		
		return {
			"total_revenue": total_revenue,
			"average_order": avg,
			"delivered_orders_count": count
		}
	
	def process_file(self, path: Path) -> Optional[Dict]:
		df = self.load_file(path)
		if df is None:
			return None
		if df.shape[0] == 0:
			self.logger.error(f"Файл {path.name} пустой.")
			return None
		try:
			delivered = self.filter_delivered(df)
			metrics = self.calculate_metrics(delivered)
			result = {
			 "filename": path.name,
			 "total_revenue": metrics["total_revenue"],
			 "average_order": metrics["average_order"],
			 "delivered_orders_count": metrics["delivered_orders_count"]
			}
			return result
		except Exception as e:
			self.logger.error(
				f"Не удалось обработать файл {path.name}: {e}"
			)
			return None
	
	def process_all(self, data_dir: Path = DATA_DIR) -> Dict:
		data_dir.mkdir(parents=True, exist_ok=True)
		files = sorted(
			[p for p in data_dir.iterdir() if p.suffix.lower() == ".csv"]
		)
		results = []
		processed = 0
		errors = 0
		for f in files:
			res = self.process_file(f)
			if res is None:
				errors += 1
			else:
				results.append(res)
				processed += 1
		
		if results:
			df_out = pd.DataFrame(results)
			df_out = df_out[[
				"filename", "delivered_orders_count",
				"total_revenue", "average_order"
			]]
			df_out.to_csv(self.report_path, index=False)
		else:
			# Если нет результатов, убедимся, что файл не остаётся
			# от старых запусков
			if self.report_path.exists():
				self.report_path.unlink()
		
		return {
			"processed": processed,
			"errors": errors,
			"files_found": len(files)
		}
