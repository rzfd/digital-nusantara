"""Seeded sandbox B2B coverage, adapted from baseline."""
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
 p.locator('[data-action="x:career"]').click();p.locator('[data-action="x:sandbox"]').click();p.evaluate('C().drama=false;BIZ().events=false;s.nextEvent=1e9')
 p.locator('[data-biz-open]').click()
 def click(a):p.locator(f'[data-b2b="{a}"]').click(timeout=3000)
 def activate(i,link,tech):
  click(f'pick-{i}');click('survey');click('link-'+link)
  for f in tech:click('tech-'+f)
  click('build');p.evaluate('s.jobs.forEach(j=>j.left=.01)');p.wait_for_function(f'bs({i}).state==="installed"');p.locator('#b2bVlan').fill(str(300+i));click('vlan');click('activate');assert p.evaluate(f'bizHealth(bizDefs[{i}])')
 activate(0,'ftth',['guest']);activate(2,'ftth',['guest','firewall'])
 click('pick-0');click('drill');assert not p.evaluate('bizHealth(bizDefs[0])');click('diag');click('fix-vpn');assert p.evaluate('bs(0).mood===72');click('fix-guest');p.evaluate('s.jobs.forEach(j=>j.left=.01)');p.wait_for_function('bizHealth(bizDefs[0])')
 p.evaluate('''s.quest=17;s.rewarded=Array.from({length:17},(_,i)=>i);s.cash=5e7;Object.assign(E(),{hosts:[{cpu:64,ram:256,disk:4000,power:300}],vms:[{cpu:48,ram:128,disk:1000}],ups:true,cooling:3,version:2,replicas:20,db:4,lb:true,firewall:true,soc:true,monitor:true,national:true,links:[0,1,2]});renderUI();renderBusiness()''')
 activate(8,'dual',['vpn','firewall','backup','qos']);assert p.evaluate('window.dnB2BWork()===45')
 p.screenshot(path=str(art/'bank.png'));click('drill');click('diag');click('fix-vpn');p.evaluate('s.jobs.forEach(j=>j.left=.01)');p.wait_for_function('bizHealth(bizDefs[8])')
 p.evaluate('s.up=100');assert not p.evaluate('bizHealth(bizDefs[8])');p.evaluate('s.up=1000;renderBusiness()');assert p.evaluate('bizHealth(bizDefs[8])')
 assert p.evaluate('JSON.parse(JSON.stringify(s)).business.sites[8].state==="active"')
 click('upgrade-uplink');assert p.evaluate('s.up===2000');click('upgrade-uplink');assert p.evaluate('s.up===5000')
 p.evaluate('E().vms=[{cpu:64,ram:128,disk:2560}];E().replicas=32;E().db=8;renderBusiness()')
 for i,link,tech in [(1,'ftth',['guest','qos']),(3,'ftth',['guest','vpn','qos']),(4,'dedicated',['vpn','qos']),(5,'dedicated',['guest','firewall','qos']),(6,'dedicated',['vpn','firewall','backup']),(7,'dedicated',['guest','qos','backup']),(9,'dual',['vpn','firewall','backup','qos']),(10,'dual',['vpn','firewall','backup','qos']),(11,'dual',['vpn','firewall','backup','qos'])]:activate(i,link,tech)
 assert p.evaluate('bizActive().length===12&&bizActive().every(bizHealth)')
 click('tab-map');p.screenshot(path=str(art/'business-map.png'));p.locator('svg [data-b2b="pick-8"] rect').first.click();assert p.evaluate('bizPick===8')
 assert not errors,errors;print('PASS: 12 seeded B2B contracts, incident and capacity');b.close()
