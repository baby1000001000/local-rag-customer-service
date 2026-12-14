"""
本地智能客服服务：FastAPI 接口 + 网页聊天框。

运行：python -m app.main，然后浏览器打开 http://127.0.0.1:8000

两个接口：
- GET  /     返回聊天页面（给人看的）
- POST /ask  收 {"question": "..."}，返回 {"answer": "...", "sources": [...]}
             以后接网站客服、微信等渠道，就是调这个接口。
"""
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from app.rag import answer   # 真正干活的是 rag.answer，这里只负责收发

app = FastAPI(title="本地智能客服")


class Ask(BaseModel):
    """请求体格式：必须带 question 字段，类型不对 FastAPI 会自动报错。"""
    question: str


@app.post("/ask")
def ask(req: Ask):
    """客户提问入口：转交 rag.answer，返回回答和出处。"""
    result = answer(req.question)
    # contexts（检索到的资料块）不返回给前端，只留给评估用
    return {"answer": result["answer"], "sources": result["sources"]}


@app.get("/", response_class=HTMLResponse)
def home():
    """最简聊天页面：输入框 + 发送按钮 + 对话记录，够试通流程。"""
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
    # host=127.0.0.1 表示只允许本机访问，外网进不来，安全；
    # 想让局域网其他设备访问改成 0.0.0.0，但要想清楚资料是否敏感。
    # port 被占用就换一个，如 8001，浏览器地址同步改。
    uvicorn.run(app, host="127.0.0.1", port=8000)
