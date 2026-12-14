"""本地智能客服服务。运行后打开 http://127.0.0.1:8000"""
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from app.rag import answer

app = FastAPI(title="本地智能客服")


class Ask(BaseModel):
    question: str


@app.post("/ask")
def ask(req: Ask):
    result = answer(req.question)
    return {"answer": result["answer"], "sources": result["sources"]}


@app.get("/", response_class=HTMLResponse)
def home():
    return """<!doctype html><html lang="zh"><meta charset="utf-8">
<title>本地智能客服</title>
<body style="font-family:sans-serif;max-width:640px;margin:40px auto;padding:0 16px">
<h2>本地智能客服</h2>
<div id="log"></div>
<input id="q" style="width:80%;padding:10px" placeholder="输入客户问题，回车发送">
<button onclick="send()" style="padding:10px 16px">发送</button>
<script>
const log=document.getElementById('log'),q=document.getElementById('q');
q.addEventListener('keydown',e=>{if(e.key==='Enter')send()});
async function send(){
  const text=q.value.trim(); if(!text)return; q.value='';
  log.innerHTML+=`<p><b>客户：</b>${text}</p>`;
  const r=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({question:text})});
  const d=await r.json();
  log.innerHTML+=`<p><b>客服：</b>${d.answer.replaceAll('\\n','<br>')}</p>`;
}
</script></body></html>"""


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
