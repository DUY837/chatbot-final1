import asyncio, json, time
from playwright.async_api import async_playwright
import os, pathlib
HERE=pathlib.Path(__file__).resolve().parent
APP=(HERE/'../prototype').resolve().as_uri()
CHROME={'executable_path':'/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
import sys
TEN=sys.argv[1] if len(sys.argv)>1 else 'index.html'   # index.html (v2) hoặc index_v1.html (v1)
URL=APP+'/'+TEN
SCREENS=['home','reminder','meds','add-med','health','add-measure','chat','family','display']
JS_AUDIT=r'''()=>{
const ph=document.querySelector('#phone');
const lum=c=>{const m=c.match(/[\d.]+/g).map(Number);const [r,g,b]=m.slice(0,3).map(v=>{v/=255;return v<=0.03928?v/12.92:((v+0.055)/1.055)**2.4});return 0.2126*r+0.7152*g+0.0722*b};
const alpha=c=>{const m=c.match(/[\d.]+/g);return m.length>3?+m[3]:1};
const bgOf=el=>{while(el){const c=getComputedStyle(el).backgroundColor;if(c&&alpha(c)>0.5)return c;el=el.parentElement}return 'rgb(255,255,255)'};
const vis=el=>{const r=el.getBoundingClientRect();const pr=ph.getBoundingClientRect();if(r.width<1||r.height<1)return false;if(r.bottom<pr.top||r.top>pr.bottom)return false;let e=el;while(e){const s=getComputedStyle(e);if(s.display==='none'||s.visibility==='hidden')return false;e=e.parentElement}return true};
const texts=[];const walker=document.createTreeWalker(ph,NodeFilter.SHOW_TEXT);let n;
while(n=walker.nextNode()){if(!n.textContent.trim())continue;const el=n.parentElement;if(el.closest('svg')||!vis(el))continue;const s=getComputedStyle(el);
 const l1=lum(s.color),l2=lum(bgOf(el));const cr=(Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05);texts.push({t:n.textContent.trim().slice(0,30),fs:parseFloat(s.fontSize),fw:+s.fontWeight,cr:Math.round(cr*100)/100})}
const tg=[...ph.querySelectorAll('button,input,a,[role=switch]')].filter(vis).filter(e=>!e.closest('.sheet:not(.on)')).map(e=>{const r=e.getBoundingClientRect();return{t:(e.getAttribute('aria-label')||e.textContent||e.placeholder||'').trim().slice(0,25),w:Math.round(r.width),h:Math.round(r.height)}});
return{texts,tg}}'''
async def main():
  out={}
  async with async_playwright() as p:
    b=await p.chromium.launch(**CHROME)
    for theme in ['light','hc']:
      res={}
      for s in SCREENS:
        pg=await b.new_page(viewport={'width':520,'height':1000})
        await pg.goto(URL+'#'+s); await pg.wait_for_timeout(500)
        if theme=='hc': await pg.evaluate("document.documentElement.classList.add('hc')")
        res[s]=await pg.evaluate(JS_AUDIT); await pg.close()
      out[theme]=res
    # NLU
    pg=await b.new_page(); await pg.goto(URL+'#home'); await pg.wait_for_timeout(300)
    ts=json.load(open(HERE/'bo-cau-thu'/'boA.json',encoding='utf-8'))
    rows=[]
    for u,exp in ts:
      t0=time.perf_counter(); r=await pg.evaluate("t=>{const a=performance.now();const r=anTamNLU(t);const rep=anTamReply(t);return {r,rep,ms:performance.now()-a}}",u)
      rows.append({'u':u,'exp':exp,'got':r['r']['intent'],'ms':r['ms'],'rep':r['rep']})
    out['nlu']=rows
    # task step counts (taps) measured by scripted runs
    async def fresh(h):
      pg=await b.new_page(viewport={'width':520,'height':1000}); await pg.goto(URL+'#'+h); await pg.wait_for_timeout(300); return pg
    tasks={}
    pg=await fresh('reminder'); await pg.click('#aTake'); ok=await pg.evaluate("document.querySelector('#doseList').textContent.includes('lúc 11:50')"); tasks['T1 xác nhận uống từ lời nhắc']={'taps':1,'typed':0,'ok':ok}
    pg=await fresh('home'); await pg.click('#nav [data-go=health]'); await pg.click('[data-go=add-measure]'); await pg.fill('#mv0','145'); await pg.fill('#mv1','92'); await pg.click('#mSave'); fbt=await pg.text_content('#mFb'); tasks['T2a ghi huyết áp bằng biểu mẫu']={'taps':5,'typed':2,'ok':'145/92' in fbt,'fb':fbt}
    pg=await fresh('home'); await pg.click('#nav [data-go=chat]'); await pg.fill('#ask','huyết áp 145 trên 92'); await pg.press('#ask','Enter'); txt=await pg.text_content('#msgs'); tasks['T2b ghi huyết áp bằng trợ lý']={'taps':2,'typed':1,'ok':'145/92' in txt}
    pg=await fresh('home'); taps=0
    await pg.click('#nav [data-go=meds]'); taps+=1; await pg.click('[data-go=add-med]'); taps+=1; await pg.click('[data-nm=Losartan]'); taps+=1; await pg.click('#wzNext'); taps+=1
    await pg.click('[data-cl="#8fc1e8"]'); taps+=1; await pg.click('#wzNext'); taps+=1; await pg.click('#wzNext'); taps+=1; await pg.click('#wzNext'); taps+=1
    ok=await pg.evaluate("document.querySelector('#medList').textContent.includes('Losartan')"); tasks['T3 thêm thuốc mới (Losartan, sáng 7:00)']={'taps':taps,'typed':0,'ok':ok}
    pg=await fresh('home'); await pg.click('#nav [data-go=family]'); await pg.click('[data-call="0"]'); ok=await pg.evaluate("document.querySelector('#dlg').classList.contains('on')"); tasks['T4 gọi con gái']={'taps':2,'typed':0,'ok':ok}
    pg=await fresh('home'); await pg.click('#nav [data-go=meds]'); ok=await pg.evaluate("document.querySelector('#medList').textContent.includes('Còn 5 viên')"); tasks['T5 tìm thuốc sắp hết']={'taps':1,'typed':0,'ok':ok}
    pg=await fresh('home'); await pg.click('#nav [data-go=chat]'); await pg.click('#chips button:nth-child(1)'); txt=await pg.text_content('#msgs'); tasks['T6 hỏi lịch thuốc qua trợ lý (nút gợi ý)']={'taps':2,'typed':0,'ok':'Canxi' in txt}
    out['tasks']=tasks
    await b.close()
  json.dump(out,open(HERE/'ket-qua'/('results_v1.json' if 'v1' in TEN else 'results_v2.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
asyncio.run(main())
