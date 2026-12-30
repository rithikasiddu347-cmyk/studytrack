import sqlite3
from fastapi import FastAPI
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
