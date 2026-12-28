import os
for key in ("TRACELEARN_HOSTED","TRACELEARN_STATIC","TRACELEARN_STUDENT_PASSWORD","TRACELEARN_FACULTY_PASSWORD","DATABASE_URL"):
    os.environ.pop(key,None)
"""After npm run build, run python tests/live.py with Playwright and Chromium."""
import os,sys,subprocess,tempfile,time,urllib.request,json
from pathlib import Path
from playwright.sync_api import sync_playwright
Path('logs').mkdir(exist_ok=True)
url='http://127.0.0.1:3067'
with tempfile.TemporaryDirectory() as directory:
    env=dict(os.environ,FOLIO_DB=str(Path(directory)/'test.db'),TRACELEARN_FACULTY_PASSWORD='',OPENROUTER_API_KEY='')
    children=[]
    try:
        commands = [[sys.executable,'-m','uvicorn','backend.main:app','--port','3067']]
        if os.getenv('TEST_STATIC'):
            env['TRACELEARN_STATIC']='1'
        else:
            commands[0][-1]='8000'
            commands.append(['node','node_modules/next/dist/bin/next','start','-H','127.0.0.1','-p','3067'])
        for cmd in commands:
            children.append(subprocess.Popen(cmd,env=env))
        for i in range(30):
            assert all(c.poll() is None for c in children)
            try:
                with urllib.request.urlopen(url+'/api/health',timeout=3) as res:
                    if json.load(res)['status']=='ok':break
            except OSError:time.sleep(1)
        else:raise RuntimeError('No health response')
        assert Path(env['FOLIO_DB']).exists()
        print('Next to FastAPI proxy OK',flush=True)
        with sync_playwright() as pw:
            b=pw.chromium.launch(channel=os.getenv('TEST_BROWSER') or None,timeout=90000)
            p=b.new_page(viewport={'width':1360,'height':850})
            p.set_default_timeout(8000)
            p.on('pageerror',lambda e:print(e,flush=True))
            def click(action):
                p.locator('[data-a="'+action+'"]').first.click()
                p.wait_for_function('!document.querySelector("button:disabled")')
            def submit(note):
                p.fill('textarea[name=note]',note)
                p.locator('form button.primary').click()
                p.wait_for_function('!document.querySelector("button:disabled")')
            p.goto(url)
            p.wait_for_selector('.role')
            p.wait_for_timeout(600)
            p.screenshot(path='logs/login.png')
            click('enter')
            p.wait_for_selector('.spot')
            p.wait_for_timeout(600)
            p.screenshot(path='logs/queue.png')
            p.select_option('#filter',label='Result mismatch')
            p.fill('#query','#7')
            p.wait_for_selector('.row[data-a="open:7"]')
            click('open:7')
            assert '11.5' in p.inner_text('.metric')
            p.locator('.metric summary').first.click()
            assert 'validation' in p.inner_text('.metric')
            p.wait_for_timeout(400)
            p.screenshot(path='logs/detail.png')
            click('tab:Understanding')
            submit('What split did you use?')
            click('switch')
            click('enter')
            click('open:7')
            click('tab:Understanding')
            submit('I confused the splits.')
            click('switch')
            click('enter')
            click('open:7')
            click('tab:Understanding')
            assert 'confused' in p.input_value('textarea[name=note]')
            click('tab:Review history')
            submit('Verified')
            click('validation')
            assert '20 of 20' in p.inner_text('h2')
            click('add')
            p.set_input_files('[name=files]','examples/report.txt')
            p.set_input_files('#csv','examples/results.csv')
            p.locator('form button.primary').click()
            p.wait_for_selector('.metric')
            assert '11.5' in p.inner_text('.metric')
            p.set_viewport_size({'width':390,'height':844})
            for action in ['home','open:7','add','refs','policy','validation','switch']:
                click(action)
                print(action,p.evaluate('document.documentElement.scrollWidth'),flush=True)
                assert p.evaluate('document.documentElement.scrollWidth<=390'),action
            print('Live rehearsal passed')
            b.close()
    finally:
        for c in children:
            c.terminate()
            c.wait(timeout=10)

