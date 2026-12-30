import json
import os
import sqlite3
import urllib.request
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","https://studytrack-q1ml.onrender.com"],
                   allow_methods=["*"], allow_headers=["*"])

def run(sql, args=()):
    con = sqlite3.connect("studytrack.db")
    con.row_factory = sqlite3.Row
    rows = [dict(r) for r in con.execute(sql, args)]
    con.commit()
    con.close()
    return rows

run("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, name TEXT, date TEXT)")

class Item(BaseModel):
    name: str
    date: str

class Notice(BaseModel):
    text: str

@app.post("/extract")
def extract(notice: Notice):
    prompt = (
        "Read this college notice. Reply only with JSON having two keys: "
        "name (short task title) and date (deadline as YYYY-MM-DD, or empty string if none). "
        "Indian notices write dates as day/month/year.\n\n" + notice.text[:4000]
    )
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    try:
        request = urllib.request.Request(
          "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json",
                     "x-goog-api-key": os.environ["GEMINI_API_KEY"]},
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            reply = json.load(response)
        result = json.loads(reply["candidates"][0]["content"]["parts"][0]["text"])
        return {"name": result["name"], "date": result["date"]}
    except Exception as error:
        print("AI error:", error)
        raise HTTPException(status_code=502, detail="AI extraction failed")

@app.get("/items")
def get_items():
    return run("SELECT * FROM items ORDER BY date")

@app.post("/items")
def add_item(item: Item):
    run("INSERT INTO items (name, date) VALUES (?, ?)", (item.name, item.date))
    return {"ok": True}

@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    run("DELETE FROM items WHERE id = ?", (item_id,))
    return {"ok": True}
