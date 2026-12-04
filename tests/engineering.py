"""Seeded sandbox integration coverage adapted from the original smoke.py."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import os

root=Path(__file__).resolve().parents[1]
art=root/'artifacts';art.mkdir(exist_ok=True)
with sync_playwright() as pw:
 options={'headless':True}
 if os.getenv('CHROMIUM_EXECUTABLE'): options['executable_path']=os.environ['CHROMIUM_EXECUTABLE']
 b=pw.chromium.launch(**options)
 page=b.new_page(viewport={'width':1440,'height':900});errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
 page.set_content(root.joinpath('web','standalone.html').read_text());page.wait_for_timeout(300)
 def click(a): page.locator(f'[data-action="x:{a}"]').click(timeout=3000)
 def mode(a): page.locator(f'[data-mode="{a}"]').click(timeout=3000)
 click('career');click('sandbox');page.evaluate('C().drama=false')
 for a in ['office','stock','stock','sys','enterprise']:click(a)
 mode('dc');click('rack');page.select_option('#hostType','large');click('host');click('ups');click('cool')
 for _ in range(2):page.select_option('#vmType','large');click('vm')
 mode('dev')
 for a in ['devhire','docker','kube','pipeline','release','replica','replica']:click(a)
 mode('sre')
 for a in ['srehire','monitor','logs','alert','canary','appdiag','rollback']:click(a)
 mode('dc');page.select_option('#hostType','large');click('host');click('cool')
 for _ in range(2):page.select_option('#vmType','large');click('vm')
 mode('dev')
 for _ in range(8):click('replica')
 mode('city')
 for i in range(4):click('city'+str(i))
 mode('cloud')
 for a in ['cloud','db','db','lb','firewall','soc','security','secdiag','mitigate','db']:click(a)
 mode('national')
 for i in range(3):click('region'+str(i));click('link'+str(i))
 click('national');assert page.evaluate('s.quest===quests.length');assert not errs
 page.screenshot(path=str(art/'engineering-national.png'))
 mode('dc');page.locator('[data-work="host-1"]').click();assert 'HOST 2' in page.locator('#engineeringWorkspace').inner_text()
 mode('dev');old=page.evaluate('E().version');page.locator('[data-work="release-run"]').click()
 page.locator('#speed').click();page.locator('#speed').click();page.wait_for_function('L().deploy===null',timeout=15000);assert page.evaluate('E().version')==old+1
 mode('sre');page.locator('[data-work="drill-0"]').click();assert not page.evaluate('svcOK()')
 page.locator('[data-work="diagnose-lab"]').click();cash=page.evaluate('s.cash')
 page.locator('[data-work="fix-0"]').click();assert page.evaluate('L().incident.attempts')==1;assert page.evaluate('s.cash')<=cash-25000
 page.locator('[data-work="fix-1"]').click();assert page.evaluate('svcOK()')
 for i,fix in [(1,2),(2,0),(3,1)]:
  page.locator(f'[data-work="drill-{i}"]').click();page.locator('[data-work="diagnose-lab"]').click();page.locator(f'[data-work="fix-{fix}"]').click();assert page.evaluate('svcOK()')
 assert page.evaluate('L().solved')==4
 assert page.evaluate('JSON.parse(JSON.stringify(s)).ext.national')
 assert not errs,errs
 print('PASS: seeded sandbox career and four engineering incidents; not fresh career or persistence')
 b.close()
