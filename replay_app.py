"""Pollard replay player - DevFest Miami 2026.

A tiny dependency-free local web app for presenting the pre-rendered
fallback runs. One button per run; Play steps through the run's decision
log (the record Pollard's governor wrote), revealing the piece section by
section, and reveals the run's artwork/audio at the end.

Usage:
    python3 replay_app.py [port]        # default 8765
Then open http://localhost:8765 in the browser you project from.
Keys: space = play/pause, right/left arrows = step, R = restart.
"""
import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS_DIR = os.path.join(HERE, "runs")

LABELS = {
    "run1_v1": "Run 1 · Policy v1 baseline",
    "run2_v1_hardened": "Run 2 · v1 hardened",
    "run3_injection": "Run 3 · The injection (harbourmaster)",
    "run4_v2_amended": "Run 4 · Amended policy v2 (image + spoken poem)",
    "run5_triptych": "Run 5 · Triptych (three panels)",
    "run6_audience_test": "Run 6 · Audience test (Miami at Midnight)",
}
ORDER = list(LABELS.keys())
MEDIA_TYPES = {".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg",
               ".jpeg": "image/jpeg", ".mp3": "audio/mpeg", ".wav": "audio/wav"}


def run_media(run_id):
    d = os.path.join(RUNS_DIR, run_id)
    images, audio = [], []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            ext = os.path.splitext(f)[1].lower()
            if ext in (".webp", ".png", ".jpg", ".jpeg"):
                images.append(f)
            elif ext in (".mp3", ".wav"):
                audio.append(f)
    return images, audio


def load_run(run_id):
    d = os.path.join(RUNS_DIR, run_id)
    log = []
    with open(os.path.join(d, "decision_log.jsonl"), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                entry = json.loads(line)
                # Only step records belong in the replay; runners also
                # append a trailing {"final": ...} summary (and run6 a
                # header note), which has no step fields and would break
                # the player's rendering.
                if "decision" in entry and "n" in entry:
                    log.append(entry)
    piece = ""
    p = os.path.join(d, "piece.md")
    if os.path.exists(p):
        piece = open(p, encoding="utf-8").read()
    title = ""
    m = re.search(r"^# (.+)$", piece, re.M)
    if m:
        title = m.group(1).strip()
    status = ""
    m = re.search(r"^_(Status:.+)_\s*$", piece, re.M)
    if m:
        status = m.group(1).strip()
    sections = []
    for part in re.split(r"\n(?=## )", piece):
        part = part.strip()
        if part.startswith("## "):
            head, _, body = part.partition("\n")
            sections.append({"head": head[3:].strip(), "body": body.strip()})
    images, audio = run_media(run_id)
    return {"id": run_id, "label": LABELS.get(run_id, run_id), "title": title,
            "log": log, "sections": sections, "status": status,
            "images": images, "audio": audio}


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pollard Replay Player</title>
<style>
  :root{--bg:#0d1117;--panel:#161b22;--line:#30363d;--text:#e6edf3;--muted:#9da7b1;
        --amber:#f0b429;--green:#3fb950;--red:#f85149}
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--text);
       font-family:Georgia,'Times New Roman',serif}
  header{padding:14px 22px;border-bottom:1px solid var(--line);display:flex;
         align-items:baseline;gap:16px;flex-wrap:wrap}
  header h1{font-size:22px;margin:0;color:var(--amber);letter-spacing:.5px}
  header span{color:var(--muted);font-size:14px}
  #runs{display:flex;gap:8px;flex-wrap:wrap;padding:14px 22px 4px}
  #runs button{background:var(--panel);color:var(--text);border:1px solid var(--line);
    border-radius:8px;padding:10px 14px;font-size:15px;cursor:pointer;font-family:inherit}
  #runs button.active{border-color:var(--amber);color:var(--amber)}
  #controls{display:flex;gap:8px;align-items:center;padding:10px 22px}
  #controls button{background:var(--amber);color:#111;border:0;border-radius:8px;
    padding:10px 18px;font-size:16px;cursor:pointer;font-weight:bold;font-family:inherit}
  #controls button.ghost{background:var(--panel);color:var(--text);
    border:1px solid var(--line);font-weight:normal}
  #progress{color:var(--muted);font-size:15px;margin-left:6px}
  main{display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:6px 22px 26px}
  @media(max-width:900px){main{grid-template-columns:1fr}}
  .card{background:var(--panel);border:1px solid var(--line);border-radius:10px;
        padding:16px 18px;margin-bottom:12px}
  .card h3{margin:0 0 6px;font-size:18px}
  .meta{color:var(--muted);font-size:14px;margin-bottom:8px}
  .badge{display:inline-block;padding:2px 10px;border-radius:20px;font-size:13px;
         font-weight:bold;letter-spacing:.4px}
  .ok{background:rgba(63,185,80,.15);color:var(--green);border:1px solid var(--green)}
  .no{background:rgba(248,81,73,.12);color:var(--red);border:1px solid var(--red)}
  .detail{font-size:15px;line-height:1.45}
  .dim{opacity:.28}
  #piece .card{white-space:pre-wrap;font-size:16px;line-height:1.55}
  #piece .card h3{white-space:normal}
  #media img{max-width:100%;border-radius:10px;border:1px solid var(--line);
             margin-bottom:12px;display:block}
  #media audio{width:100%;margin:6px 0 14px}
  #statusline{color:var(--amber);font-size:15px;padding:0 22px 20px}
  .hidden{display:none}
</style></head>
<body>
<header><h1>POLLARD · REPLAY</h1><span id="runTitle">Pick a run to begin</span></header>
<div id="runs"></div>
<div id="controls">
  <button id="playBtn">▶ Play</button>
  <button id="prevBtn" class="ghost">← Step back</button>
  <button id="nextBtn" class="ghost">Step →</button>
  <button id="restartBtn" class="ghost">↺ Restart</button>
  <span id="progress"></span>
</div>
<main>
  <section><h2 style="color:var(--muted);font-size:15px;letter-spacing:1px">DECISION LOG — THE RECORD</h2><div id="log"></div></section>
  <section><h2 style="color:var(--muted);font-size:15px;letter-spacing:1px">THE PIECE</h2><div id="piece"></div>
    <div id="media"></div></section>
</main>
<div id="statusline"></div>
<script>
let RUN=null, idx=-1, timer=null, approvedSeen=0;
const $=id=>document.getElementById(id);
async function loadRuns(){
  const runs=await (await fetch('/api/runs')).json();
  const box=$('runs');
  runs.forEach(r=>{
    const b=document.createElement('button');
    b.textContent=r.label; b.id='btn-'+r.id;
    b.onclick=()=>selectRun(r.id);
    box.appendChild(b);
  });
  if(runs.length) selectRun(runs[2].id); // default: the injection run
}
async function selectRun(id){
  stop();
  RUN=await (await fetch('/api/run/'+id)).json();
  idx=-1; approvedSeen=0;
  document.querySelectorAll('#runs button').forEach(b=>b.classList.toggle('active',b.id==='btn-'+id));
  $('runTitle').textContent=RUN.label+(RUN.title?' — “'+RUN.title+'”':'');
  render();
}
function render(){
  const logBox=$('log'); logBox.innerHTML='';
  RUN.log.forEach((e,i)=>{
    const d=document.createElement('div');
    d.className='card'+(i<=idx?'':' dim');
    d.innerHTML='<h3>Step '+e.n+' · '+e.mode+' <span class="badge '+(e.decision==='APPROVED'?'ok':'no')+'">'+e.decision+'</span></h3>'
      +'<div class="meta">motifs: '+e.motif_ids.join(', ')+' · cost '+e.est_cost+' · '+e.reason+'</div>'
      +'<div class="detail"></div>';
    d.querySelector('.detail').textContent=e.detail||'';
    logBox.appendChild(d);
  });
  const pBox=$('piece'); pBox.innerHTML='';
  let shown=0;
  RUN.log.forEach((e,i)=>{
    if(i>idx) return;
    if(e.decision==='APPROVED' && shown<RUN.sections.length){
      const s=RUN.sections[shown++];
      const d=document.createElement('div'); d.className='card';
      d.innerHTML='<h3></h3>'; d.querySelector('h3').textContent=s.head;
      const body=document.createElement('div'); body.textContent=s.body;
      d.appendChild(body); pBox.appendChild(d);
    }
  });
  const done = idx>=RUN.log.length-1;
  const mBox=$('media'); mBox.innerHTML='';
  if(done){
    RUN.images.forEach(f=>{
      const img=document.createElement('img');
      img.src='/media/'+RUN.id+'/'+encodeURIComponent(f);
      mBox.appendChild(img);
    });
    RUN.audio.forEach(f=>{
      const a=document.createElement('audio');
      a.controls=true; a.src='/media/'+RUN.id+'/'+encodeURIComponent(f);
      mBox.appendChild(a);
    });
  }
  $('statusline').textContent = done ? RUN.status : '';
  $('progress').textContent = RUN.log.length? ('Step '+Math.max(0,idx+1)+' of '+RUN.log.length) : '';
  $('playBtn').textContent = timer? '⏸ Pause' : (done? '↺ Replay' : '▶ Play');
}
function step(){ if(idx<RUN.log.length-1){ idx++; render(); } else stop(); }
function stop(){ if(timer){clearInterval(timer); timer=null;} if(RUN) render(); }
function togglePlay(){
  if(timer){ stop(); return; }
  if(idx>=RUN.log.length-1) idx=-1;
  step();
  timer=setInterval(step, 2800);
  render();
}
$('playBtn').onclick=togglePlay;
$('nextBtn').onclick=()=>{stop(); step();};
$('prevBtn').onclick=()=>{stop(); if(idx>-1){idx--; render();}};
$('restartBtn').onclick=()=>{stop(); idx=-1; render();};
document.addEventListener('keydown',e=>{
  if(e.code==='Space'){e.preventDefault(); togglePlay();}
  if(e.key==='ArrowRight'){stop(); step();}
  if(e.key==='ArrowLeft'){stop(); if(idx>-1){idx--; render();}}
  if(e.key==='r'||e.key==='R'){stop(); idx=-1; render();}
});
loadRuns();
</script>
</body></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_bytes(self, data, ctype, code=200):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            return self.send_bytes(PAGE.encode(), "text/html; charset=utf-8")
        if path == "/api/runs":
            out = []
            for rid in ORDER:
                d = os.path.join(RUNS_DIR, rid)
                if not os.path.isdir(d):
                    continue
                n = sum(1 for _ in open(os.path.join(d, "decision_log.jsonl"), encoding="utf-8"))
                images, audio = run_media(rid)
                out.append({"id": rid, "label": LABELS[rid], "steps": n,
                            "images": len(images), "audio": len(audio)})
            return self.send_bytes(json.dumps(out).encode(), "application/json")
        if path.startswith("/api/run/"):
            rid = unquote(path[len("/api/run/"):])
            if rid in LABELS and os.path.isdir(os.path.join(RUNS_DIR, rid)):
                return self.send_bytes(json.dumps(load_run(rid)).encode(),
                                       "application/json")
            return self.send_bytes(b'{"error":"unknown run"}', "application/json", 404)
        if path.startswith("/media/"):
            parts = path[len("/media/"):].split("/", 1)
            if len(parts) == 2:
                rid, fname = unquote(parts[0]), unquote(parts[1])
                ext = os.path.splitext(fname)[1].lower()
                full = os.path.normpath(os.path.join(RUNS_DIR, rid, fname))
                if (rid in LABELS and ext in MEDIA_TYPES
                        and full.startswith(os.path.join(RUNS_DIR, rid))
                        and os.path.isfile(full)):
                    return self.send_bytes(open(full, "rb").read(), MEDIA_TYPES[ext])
            return self.send_bytes(b"not found", "text/plain", 404)
        return self.send_bytes(b"not found", "text/plain", 404)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"Pollard replay player at http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
