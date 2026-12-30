"""Developer acceptance check. pip install playwright; install a Chromium or set CHROME_PATH."""
from pathlib import Path
import tempfile, os, json, shutil
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
with sync_playwright() as pw, tempfile.TemporaryDirectory() as td:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROME_PATH') or shutil.which('chromium') or None,args=['--no-sandbox'])
 pg=browser.new_page(viewport={'width':1280,'height':900},device_scale_factor=1,accept_downloads=True)
 errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto((R/'index.html').as_uri())
 assert pg.locator('#verdict').inner_text()=='Evidence below target'
 assert pg.locator('#raw').inner_text()=='+7.70%'
 pg.screenshot(path=str(R/'media'/'01-speed-trap.png'))
 pg.locator('#sample').select_option('signal');pg.locator('#load').click();assert pg.locator('#verdict').inner_text()=='Target supported in this sample'
 pg.locator('#results').scroll_into_view_if_needed();pg.screenshot(path=str(R/'media'/'02-matched.png'))
 pg.locator('#file').set_input_files(str(R/'samples'/'fault.csv'));assert pg.locator('#pairs').inner_text()=='4 accepted / 4 held'
 pg.locator('#results').scroll_into_view_if_needed();pg.screenshot(path=str(R/'media'/'03-audit.png'))
 pg.locator('#noteInput').fill('the fan setting wandered between passes');pg.locator('#triageBtn').click();assert 'independently flags' in pg.locator('#triageOut').inner_text();pg.locator('#reviewPanel').scroll_into_view_if_needed();pg.screenshot(path=str(R/'media'/'04a-note.png'))
 pg.locator('#reply').fill('{"id":"speed","ref":"P02"}');pg.locator('#check').click();assert 'Rejected' in pg.locator('#replyStatus').inner_text()
 pg.locator('#reviewPanel').scroll_into_view_if_needed();pg.screenshot(path=str(R/'media'/'04-reject.png'))
 pg.locator('#reply').fill('{"id":"speed","ref":"P01"}');pg.locator('#check').click();assert 'Verified route' in pg.locator('#replyStatus').inner_text()
 pg.locator('#reviewPanel').scroll_into_view_if_needed();pg.screenshot(path=str(R/'media'/'05-review.png'))
 for id in ('report','getprompt','json'):
  with pg.expect_download() as dl: pg.locator('#'+id).click()
  src=dl.value.path(); assert src.stat().st_size>100
  if id=='json': assert json.loads(src.read_text())['held']==4
 pg.locator('#edit summary').click();pg.locator('#csv').fill('bad');assert not pg.locator('#results').is_visible();pg.locator('#run').click()
 assert 'header' in pg.locator('#error').inner_text();pg.locator('#sample').select_option('trap');pg.locator('#load').click();assert pg.locator('#results').is_visible()
 pg.set_viewport_size({'width':375,'height':812});pg.goto((R/'index.html').as_uri());assert pg.evaluate('document.documentElement.scrollWidth <= innerWidth')
 assert pg.locator('#raw').inner_text()=='+7.70%';pg.screenshot(path=str(R/'media'/'mobile.png'));pg.goto((R/'FlowPair-Demo.html').as_uri());assert pg.locator('#norm').inner_text()=='-0.15%';pg.locator('#triageBtn').click();assert 'Suggested:' in pg.locator('#triageOut').inner_text();assert errs==[], errs
 print('PASS: desktop + mobile; CSV upload / paste / recovery; held row references; positive/negative AI review; three valid exports; no JS errors.')
 browser.close()
