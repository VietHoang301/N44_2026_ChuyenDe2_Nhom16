"""Browser integration tests: local server, actual Python calculation and canvas output."""
import subprocess
import sys
import time
import unittest
from urllib.request import urlopen
from playwright.sync_api import sync_playwright

class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=subprocess.Popen([sys.executable,'server.py'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:
                with urlopen('http://127.0.0.1:8503',timeout=1):break
            except OSError:time.sleep(.1)
        else:
            cls.server.terminate()
            raise RuntimeError('Local server not ready')
        cls.pw=sync_playwright().start()
        cls.browser=cls.pw.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.terminate()
        cls.server.wait(timeout=10)

    def test_demo(self):
        page=self.browser.new_page(accept_downloads=True)
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.goto('http://127.0.0.1:8503')
        for problem,method in [('Benchmark','AGA-R'),('TSP','AGA-R+2opt'),('WSN','AGA')]:
            page.select_option('[name=problem]',problem)
            page.select_option('[name=method]',method)
            page.fill('[name=P]','8');page.fill('[name=G]','3')
            if problem!='Benchmark':page.fill('[name=n]','8')
            if problem=='WSN':page.fill('[name=rounds]','4')
            with page.expect_response(lambda r:'/api?' in r.url) as response:
                page.click('#run')
            self.assertTrue(response.value.ok)
            page.wait_for_function("document.querySelector('#status').textContent.includes('Hoàn tất')")
            self.assertFalse(page.locator('#frame').is_disabled())
            self.assertNotEqual(page.locator('#value').inner_text(),'—')
            page.locator('#frame').evaluate("(e)=>{e.value=0;e.dispatchEvent(new Event('input'))}")
            self.assertIn('0',page.locator('#step').inner_text())
            page.click('#end')
            if method=='AGA-R+2opt':
                self.assertEqual(page.locator('#step').inner_text(),'2-opt')
                self.assertIn('sau 2-opt',page.locator('#curvelegend').inner_text())
                with page.expect_download() as dl:page.click('#csv')
                from pathlib import Path
                self.assertIn('2-opt',Path(dl.value.path()).read_text())
        self.assertEqual(errors,[])
        page.close()

if __name__=='__main__':unittest.main()
