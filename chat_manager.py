import docker
import json
import requests

client = docker.from_env()

# כאן נגדיר איזה טוקן שייך לאיזה קונטיינר כדי שנדע ממי לשלוח את התגובה
# בעתיד אפשר לשמור את זה גם ב-DB, אבל כרגע נשתמש במילון פשוט
BOT_TOKENS = {
    "sfarim_bot": "8652778844:AAGJ3-U3a6mUKaaaFVYPNGjwuEwftAbCZdw",
    "auth_bot": "TOKEN_2_HERE"
}

def get_chat_history(container_name: str, limit: int = 50):
    """
    מריץ שאילתה בתוך הקונטיינר כדי למשוך את היסטוריית השיחות מה-SQLite.
    הנחה: יש בבוט שלך טבלה בשם chat_logs עם העמודות: user_id, is_bot, message, timestamp
    """
    try:
        container = client.containers.get(container_name)
        
        # מוצא את קובץ ה-DB
        exit_code, output = container.exec_run('sh -c "find $(pwd) -name \'*.db\' -o -name \'*.sqlite\' | head -n 1"')
        db_path = output.decode('utf-8').strip()
        
        if not db_path:
            return {"error": "לא נמצא מסד נתונים בקונטיינר"}

        # מריץ שאילתה על ה-DB בתוך הקונטיינר ומוציא כ-JSON
        query = f"SELECT user_id, is_bot, message FROM chat_logs ORDER BY id DESC LIMIT {limit};"
        cmd = f'sqlite3 -json {db_path} "{query}"'
        
        exit_code, db_output = container.exec_run(cmd)
        
        if exit_code != 0:
             return {"error": "טבלת chat_logs לא קיימת בבוט או שיש שגיאת SQL."}
             
        # טוען את הפלט (ההודעות) כמילון פייתון
        messages = json.loads(db_output.decode('utf-8'))
        return {"status": "success", "messages": messages}
        
    except Exception as e:
        return {"error": str(e)}

def send_reply_as_bot(container_name: str, user_id: str, text: str):
    """שולח הודעה דרך ה-API של טלגרם בשם הבוט הספציפי"""
    token = BOT_TOKENS.get(container_name)
    if not token:
        return {"error": "לא הוגדר טוקן לבוט הזה ב-chat_manager.py"}
        
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": user_id, "text": text}
    
    res = requests.post(url, json=payload)
    if res.status_code == 200:
        return {"status": "success"}
    else:
        return {"error": f"שגיאה מטלגרם: {res.text}"}