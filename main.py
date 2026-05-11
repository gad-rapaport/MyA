import os
import tarfile
import io
import requests
import docker
import chat_manager
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI()

try:
    client = docker.from_env()
except Exception as e:
    print(f"Error connecting to Docker: {e}")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

class BroadcastMessage(BaseModel):
    message: str

class ChatReply(BaseModel):
    user_id: str
    message: str

@app.get("/", response_class=HTMLResponse)
def read_root():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.get("/api/bots")
def get_bots():
    try:
        containers = client.containers.list(all=True)
        bots = []
        for c in containers:
            if c.name != "bot_manager_web":
                bots.append({
                    "name": c.name,
                    "status": c.status,
                    "id": c.short_id,
                    "image": c.attrs['Config']['Image']
                })
        return bots
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/bots/{container_name}/logs")
def get_bot_logs(container_name: str):
    try:
        container = client.containers.get(container_name)
        logs = container.logs(tail=100).decode("utf-8", errors="ignore")
        return {"logs": logs}
    except Exception as e:
        return {"logs": f"שגיאה במשיכת לוגים: {str(e)}"}

@app.post("/api/bots/{container_name}/{action}")
def manage_bot(container_name: str, action: str):
    try:
        container = client.containers.get(container_name)
        if action == "start": container.start()
        elif action == "stop": container.stop()
        elif action == "restart": container.restart()
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/bots/{container_name}/broadcast")
def broadcast_message(container_name: str, payload: BroadcastMessage):
    try:
        container = client.containers.get(container_name)
        # מריץ את קובץ ה-broadcast.py בתוך הקונטיינר של הבוט
        cmd = f'python broadcast.py "{payload.message}"'
        exit_code, output = container.exec_run(cmd)
        return {"status": "success", "output": output.decode("utf-8", errors="ignore")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/bots/{container_name}/backup")
def backup_db(container_name: str):
    try:
        if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
            raise HTTPException(status_code=400, detail="Telegram credentials missing in server config.")

        container = client.containers.get(container_name)
        
        # מחפש קובץ db או sqlite בתוך תיקיית העבודה של הקונטיינר
        exit_code, output = container.exec_run('sh -c "find $(pwd) -name \'*.db\' -o -name \'*.sqlite\' | head -n 1"')
        db_path = output.decode('utf-8').strip()
        
        if not db_path:
            raise HTTPException(status_code=404, detail="No DB file found in container.")

        # שולף את הקובץ ישירות מהקונטיינר כזרם נתונים (Tar)
        strm, stat = container.get_archive(db_path)
        file_data = b"".join(strm)
        
        # פתיחת ה-Tar בזיכרון לחילוץ קובץ ה-DB
        with tarfile.open(fileobj=io.BytesIO(file_data)) as tar:
            member = tar.getmembers()[0]
            extracted_file = tar.extractfile(member)
            db_content = extracted_file.read()
            filename = member.name

        # שליחת הקובץ לטלגרם
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendDocument"
        files = {'document': (f"{container_name}_{filename}", db_content)}
        data = {'chat_id': TELEGRAM_CHAT_ID, 'caption': f"📦 גיבוי אוטומטי מבוט: {container_name}"}
        
        response = requests.post(url, files=files, data=data)
        if response.status_code == 200:
            return {"status": "success", "message": "DB backed up to Telegram!"}
        else:
            raise HTTPException(status_code=500, detail=f"Telegram API Error: {response.text}")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/bots/{container_name}/chat")
def get_bot_chats(container_name: str):
    result = chat_manager.get_chat_history(container_name)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

@app.post("/api/bots/{container_name}/chat/reply")
def reply_to_user(container_name: str, payload: ChatReply):
    result = chat_manager.send_reply_as_bot(container_name, payload.user_id, payload.message)
    if "error" in result:
         raise HTTPException(status_code=400, detail=result["error"])
    return result