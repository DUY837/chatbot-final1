import asyncio,json,sys
from playwright.async_api import async_playwright
import os, pathlib
HERE=pathlib.Path(__file__).resolve().parent
APP=(HERE/'../prototype').resolve().as_uri()
CHROME={'executable_path':'/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
async def main(f,ts):
  async with async_playwright() as p:
    b=await p.chromium.launch(**CHROME);pg=await b.new_page();await pg.goto(pathlib.Path(f).resolve().as_uri()+'#home');await pg.wait_for_timeout(300)
    rows=[]
    for u,e in json.load(open(ts)):
      g=(await pg.evaluate("t=>anTamNLU(t)",u))['intent'];rows.append((u,e,g))
    c=sum(e==g for _,e,g in rows);print(f.split('/')[-1],ts.split('/')[-1],c,'/',len(rows))
    for u,e,g in rows:
      if e!=g:print('  X',u,e,'->',g)
    await b.close()
asyncio.run(main(sys.argv[1],sys.argv[2]))
