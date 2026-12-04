"""Seeded resident-event regression adapted from baseline."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import os
root=Path(__file__).resolve().parents[1]
art=root/'artifacts';art.mkdir(exist_ok=True)
with sync_playwright() as pw:
 options={'headless':True}
 if os.getenv('CHROMIUM_EXECUTABLE'):options['executable_path']=os.environ['CHROMIUM_EXECUTABLE']
 b=pw.chromium.launch(**options)
 p=b.new_page(viewport={'width':1440,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(root.joinpath('web','standalone.html').read_text());p.wait_for_timeout(200)
 p.locator('[data-action="x:career"]').click();p.locator('[data-action="x:sandbox"]').click();p.locator('[data-mode="survey"]').click();p.evaluate('C().drama=true; C().next=s.elapsed+9999; s.nextEvent=s.elapsed+9999')
 def act(a):p.locator(f'#community [data-life="{a}"]').click(timeout=3000)
 def create(kind,i=0):
  assert p.evaluate(f'createLifeTicket("{kind}",{i})'),kind
  p.evaluate('chosenTicket=liveTickets().at(-1).id;renderCommunity()')
 p.locator('#communityBadge').click()
 create('wifi');act('diag');p.screenshot(path=str(art/'complaint.png'));before=p.evaluate('s.cash');act('wrong');assert p.evaluate('s.cash')<=before-25000;act('remote');assert p.evaluate('C().solved')==1
 create('gaming',1);act('visit');assert p.evaluate('s.jobs.some(j=>j.type==="support")');p.evaluate('s.jobs.find(j=>j.type==="support").left=.01');p.wait_for_function('C().solved===2',timeout=4000)
 p.evaluate('s.accrued=10000');create('billing',2);assert p.evaluate('C().people[2].debt')==4000;act('collect');assert p.evaluate('C().people[2].debt')==1600;act('tab-people');act('debt-2');assert p.evaluate('C().people[2].debt')==0;act('tab-inbox')
 create('competitor',3);act('discount');assert p.evaluate('C().people[3].discountUntil>s.elapsed')
 create('festival',4);act('festival');p.evaluate('s.jobs.find(j=>j.type==="support").left=.01');p.wait_for_function('C().solved===5',timeout=4000)
 create('road',5);act('protect');assert p.evaluate('C().solved')==6
 p.evaluate('s.fault={zone:2,kind:"power",diagnosed:false,repairing:false};s.houses[12].status="active"');create('outage',12);act('update');assert p.evaluate('liveTickets()[0].extended');p.evaluate('s.fault=null');p.wait_for_function('C().solved===7',timeout=4000)
 p.evaluate('s.up=100');create('congestion',6);p.evaluate('s.up=1000');p.wait_for_function('C().solved===8',timeout=4000)
 create('wifi',7);p.evaluate('liveTickets()[0].deadline=s.elapsed-.1');p.wait_for_function('C().missed===1',timeout=4000)
 act('tab-history');p.screenshot(path=str(art/'community-history.png'))
 p.evaluate('C().drama=true;C().next=s.elapsed-.1');p.wait_for_function('liveTickets().length>0',timeout=4000)
 assert p.evaluate('JSON.parse(JSON.stringify(s)).life.solved')==8
 assert not errors,errors;print('PASS: eight seeded resident events and ticket expiration');b.close()
