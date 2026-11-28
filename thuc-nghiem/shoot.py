import asyncio, sys
from playwright.async_api import async_playwright
import os, pathlib
HERE=pathlib.Path(__file__).resolve().parent
APP=(HERE/'../prototype').resolve().as_uri()
CHROME={'executable_path':'/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
URL=APP+'/index.html'
SCREENS=['home','reminder','meds','add-med','health','add-measure','chat','chat-demo','family','display']
os.makedirs(HERE/'anh',exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        errs=[]
        for s in SCREENS:
            pg=await b.new_page(viewport={'width':520,'height':1000},device_scale_factor=2)
            pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.goto(URL+'#'+s); await pg.wait_for_timeout(700)
            if s=='add-med':
                await pg.click('[data-nm="Losartan"]'); await pg.click('#wzNext'); await pg.click('#wzNext')
            await pg.locator('#phone').screenshot(path=str(HERE/'anh'/f'{s}.png'))
            await pg.close()
        print('errors:',errs)
        await b.close()
asyncio.run(main())
