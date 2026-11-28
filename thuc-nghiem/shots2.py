import asyncio
from playwright.async_api import async_playwright
import os, pathlib
HERE=pathlib.Path(__file__).resolve().parent
APP=(HERE/'../prototype').resolve().as_uri()
CHROME={'executable_path':'/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
V2=APP+'/index.html'; V1=APP+'/index_v1.html'; S=str(HERE/'anh')+'/'; os.makedirs(S,exist_ok=True)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(**CHROME)
    async def page(url,h):
      pg=await b.new_page(viewport={'width':520,'height':1000},device_scale_factor=2); await pg.goto(url+'#'+h); await pg.wait_for_timeout(700); return pg
    # chat emergency + stock
    pg=await page(V2,'chat')
    for q in ['Tôi bị đau ngực','thuoc con bao nhieu']:
      await pg.fill('#ask',q); await pg.press('#ask','Enter'); await pg.wait_for_timeout(200)
    await pg.evaluate("document.querySelector('#msgs').scrollTop=150")
    await pg.locator('#phone').screenshot(path=S+'chat-emerg.png')
    pg=await page(V2,'chat')
    for q in ['Tôi quên uống thuốc sáng','Gọi con gái']:
      await pg.fill('#ask',q); await pg.press('#ask','Enter'); await pg.wait_for_timeout(200)
    await pg.locator('#phone').screenshot(path=S+'chat-missed.png')
    # SOS hold
    pg=await page(V2,'family'); bx=await pg.locator('#sos').bounding_box()
    await pg.mouse.move(bx['x']+bx['width']/2,bx['y']+bx['height']/2); await pg.mouse.down(); await pg.wait_for_timeout(1100)
    await pg.locator('#phone').screenshot(path=S+'sos-hold.png'); await pg.mouse.up()
    # large text & high contrast
    for cls,name in [('huge','home-huge'),('hc','home-hc')]:
      pg=await page(V2,'home'); await pg.evaluate(f"document.documentElement.classList.add('{cls}')"); await pg.wait_for_timeout(200)
      await pg.locator('#phone').screenshot(path=S+name+'.png')
    # v1 vs v2 crops
    for url,v in [(V1,'v1'),(V2,'v2')]:
      pg=await page(url,'family'); await pg.locator('#nav').screenshot(path=S+f'nav-{v}.png')
      await pg.locator('#v-family .card').screenshot(path=S+f'tog-{v}.png')
      pg=await page(url,'home'); await pg.locator('#doseList .dose').first.screenshot(path=S+f'dose-{v}.png')
    # heuristic issues
    pg=await page(V2,'add-measure'); await pg.fill('#mv0','13'); await pg.fill('#mv1','8'); await pg.click('#mSave'); await pg.wait_for_timeout(200)
    await pg.locator('#phone').screenshot(path=S+'h-bp.png')
    pg=await page(V2,'add-med'); await pg.click('#wzNext'); await pg.wait_for_timeout(200)
    await pg.locator('#phone').screenshot(path=S+'h-name.png')
    pg=await page(V2,'chat'); await pg.locator('#phone').screenshot(path=S+'h-chips.png')
    await b.close()
asyncio.run(main())
