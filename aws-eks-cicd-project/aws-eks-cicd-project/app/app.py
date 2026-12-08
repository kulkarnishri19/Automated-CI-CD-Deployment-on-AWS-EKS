from flask import Flask, jsonify, request

app = Flask(__name__)
tasks = []

PAGE = """<!doctype html><title>Task Tracker</title>
<body style="font-family:sans-serif;max-width:520px;margin:40px auto">
<h2>Task Tracker</h2>
<input id=t placeholder="New task"><button onclick=add()>Add</button>
<ul id=l></ul>
<script>
async function load(){const r=await fetch('/api/tasks');const d=await r.json();
document.getElementById('l').innerHTML=d.map(x=>'<li>'+x.title+'</li>').join('')}
async function add(){const v=document.getElementById('t').value;if(!v)return;
await fetch('/api/tasks',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:v})});
document.getElementById('t').value='';load()}
load()
</script></body>"""

@app.get("/")
def home():
    return PAGE

@app.get("/health")
def health():
    return jsonify(status="ok")

@app.get("/api/tasks")
def list_tasks():
    return jsonify(tasks)

@app.post("/api/tasks")
def add_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify(error="title is required"), 400
    task = {"id": len(tasks) + 1, "title": title}
    tasks.append(task)
    return jsonify(task), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
