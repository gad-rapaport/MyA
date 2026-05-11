FROM python:3.10-slim

WORKDIR /app

# העתקת קבצי הדרישות והתקנתם
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# לא מעתיקים את שאר הקוד לכאן כרגע, כי ה-volume ב-compose יעשה את זה!