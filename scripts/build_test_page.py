#!/usr/bin/env python3
import json, base64, os
HERE=os.path.dirname(__file__)
ROOT=os.path.abspath(os.path.join(HERE,".."))
man=json.load(open(os.path.join(ROOT,"reference","sound-library.json")))
sounds=man["sounds"]
# group by category
groups={}
for s in sounds:
    groups.setdefault(s["category"],[]).append(s)
# base64 map
def b64(s):
    return base64.b64encode(open(os.path.join(ROOT,s["file"]),"rb").read()).decode()
smap={s["id"]:"data:audio/wav;base64,"+b64(s) for s in sounds}
vmap={s["id"]:s["recommendedVolume"] for s in sounds}

cards=[]
for cat in sorted(groups):
    items=""
    for s in groups[cat]:
        items+=f'''<button class="snd" data-id="{s['id']}" title="{s['feeling']} | {s['tone']}/{s['character']} | {s['durationMs']}ms">
          <span class="id">{s['id']}</span>
          <span class="meta">{s['tone']} &middot; {s['character']} &middot; {s['intensity']}</span>
          <span class="feel">{s['feeling']}</span>
        </button>'''
    cards.append(f'<section><h2>{cat} <span class="count">{len(groups[cat])}</span></h2><div class="grid">{items}</div></section>')

html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SoundWeaver -- Sound Test Board ({len(sounds)} sounds)</title>
<style>
  :root{{--bg:#0e1116;--card:#171b22;--card2:#1e232c;--fg:#e6e9ee;--mut:#93a0b4;--acc:#5b9dff;--line:#262c36}}
  *{{box-sizing:border-box}}
  body{{margin:0;font:14px/1.4 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--fg)}}
  header{{position:sticky;top:0;background:rgba(14,17,22,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--line);padding:16px 20px;z-index:5}}
  h1{{margin:0 0 4px;font-size:18px}} .sub{{color:var(--mut);font-size:13px}}
  .controls{{display:flex;gap:16px;align-items:center;margin-top:12px;flex-wrap:wrap}}
  .controls label{{color:var(--mut);display:flex;gap:8px;align-items:center}}
  input[type=range]{{accent-color:var(--acc)}}
  button.mute{{background:var(--card2);color:var(--fg);border:1px solid var(--line);border-radius:8px;padding:8px 14px;cursor:pointer}}
  button.mute[aria-pressed=true]{{background:#3a2020;border-color:#6b2b2b}}
  main{{padding:20px;max-width:1100px;margin:0 auto}}
  section{{margin:0 0 26px}} h2{{font-size:14px;text-transform:uppercase;letter-spacing:.05em;color:var(--mut);margin:0 0 10px;border-bottom:1px solid var(--line);padding-bottom:6px}}
  .count{{background:var(--card2);color:var(--mut);border-radius:20px;padding:1px 8px;font-size:11px;margin-left:6px}}
  .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}}
  .snd{{text-align:left;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;color:var(--fg);cursor:pointer;display:flex;flex-direction:column;gap:4px;transition:.08s}}
  .snd:hover{{border-color:var(--acc);background:var(--card2)}}
  .snd:active{{transform:scale(.98)}}
  .snd.play{{border-color:var(--acc);box-shadow:0 0 0 2px rgba(91,157,255,.25)}}
  .id{{font-weight:600;font-size:13px}} .meta{{color:var(--mut);font-size:11px}} .feel{{color:#c3ccda;font-size:12px}}
  footer{{color:var(--mut);text-align:center;padding:24px;font-size:12px}}
</style></head><body>
<header>
  <h1>SoundWeaver &mdash; Sound Test Board</h1>
  <div class="sub">{len(sounds)} built-in, self-contained sounds. Click any tile to play. (Click once anywhere first if your browser blocks autoplay.)</div>
  <div class="controls">
    <label>Master volume <input id="vol" type="range" min="0" max="1" step="0.05" value="0.6"></label>
    <button class="mute" id="mute" aria-pressed="false">Mute</button>
    <label><input type="checkbox" id="usereco" checked> use each sound&rsquo;s recommended volume</label>
  </div>
</header>
<main>{''.join(cards)}</main>
<footer>Pre-rendered WAV assets &middot; plays via HTMLAudioElement &middot; no runtime synthesis.</footer>
<script>
const SOUND_MAP = {json.dumps(smap)};
const VOLUME_MAP = {json.dumps(vmap)};
let master=0.6, muted=false, useReco=true;
const pool={{}};
for(const [id,src] of Object.entries(SOUND_MAP)){{const a=new Audio();a.preload="auto";a.src=src;pool[id]=a;}}
function play(id){{
  if(muted) return;
  const base=pool[id]; const n=base?base.cloneNode(true):new Audio(SOUND_MAP[id]);
  const per=useReco?(VOLUME_MAP[id]??0.5):0.8;
  n.volume=Math.min(1,Math.max(0,per*master));
  n.play().catch(()=>{{}});
}}
document.querySelectorAll(".snd").forEach(b=>{{
  b.addEventListener("click",()=>{{play(b.dataset.id);b.classList.add("play");setTimeout(()=>b.classList.remove("play"),220);}});
}});
document.getElementById("vol").addEventListener("input",e=>master=+e.target.value);
document.getElementById("usereco").addEventListener("change",e=>useReco=e.target.checked);
const mb=document.getElementById("mute");
mb.addEventListener("click",()=>{{muted=!muted;mb.setAttribute("aria-pressed",muted);mb.textContent=muted?"Unmute":"Mute";}});
</script></body></html>'''
open(os.path.join(ROOT,"test.html"),"w").write(html)
print(f"test.html written ({os.path.getsize(os.path.join(ROOT,'test.html'))//1024} KB) with {len(sounds)} sounds, {len(groups)} categories")
