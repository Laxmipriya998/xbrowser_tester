# tester/selenium_runner/runner.py
import os
import time
import traceback
from pathlib import Path

from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager

from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.firefox.options import Options as FirefoxOptions

# MEDIA_DIR = project_root/media
MEDIA_DIR = Path(__file__).resolve().parents[2] / "media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)


class SeleniumRunner:
    def __init__(self, url, run_id=None, headless=True, timeout=15):
        self.url = url
        self.run_id = run_id or int(time.time())
        self.headless = headless
        self.timeout = timeout

    def _make_driver(self, browser: str):
        if browser.lower() == "chrome":
            opts = ChromeOptions()
            if self.headless:
                opts.add_argument("--headless=new")
            opts.add_argument("--no-sandbox")
            opts.add_argument("--disable-dev-shm-usage")
            opts.set_capability("browserName", "chrome")

            service = ChromeService(ChromeDriverManager().install())
            return webdriver.Chrome(service=service, options=opts)

        elif browser.lower() == "firefox":
            opts = FirefoxOptions()
            if self.headless:
                opts.add_argument("-headless")
            opts.set_capability("browserName", "firefox")

            service = FirefoxService(GeckoDriverManager().install())
            return webdriver.Firefox(service=service, options=opts)

        else:
            raise ValueError(f"Unsupported browser: {browser}")

    def _save_screenshot(self, driver, name_prefix):
        fname = f"{name_prefix}_{self.run_id}.png"
        fpath = MEDIA_DIR / fname
        try:
            driver.save_screenshot(str(fpath))
            return str(fpath)
        except Exception:
            return ""

    def _test_browser(self, browser):
        driver = None
        result = {"browser": browser, "status": "fail", "message": "", "title": "", "screenshot": ""}
        try:
            driver = self._make_driver(browser)
            driver.set_page_load_timeout(self.timeout)
            driver.get(self.url)
            time.sleep(2)  # small wait for content

            title = driver.title or ""
            result["title"] = title
            result["status"] = "pass"
            result["message"] = "Loaded successfully"

            ss = self._save_screenshot(driver, f"{browser}_success")
            result["screenshot"] = ss

        except Exception as e:
            tb = traceback.format_exc()
            result["status"] = "fail"
            result["message"] = f"{str(e)}\n{tb}"
            try:
                if driver:
                    ss = self._save_screenshot(driver, f"{browser}_error")
                    result["screenshot"] = ss
            except Exception:
                pass

        finally:
            try:
                if driver:
                    driver.quit()
            except Exception:
                pass

        return result

    def run_all(self, browsers=None):
        browsers = browsers or ["chrome", "firefox"]
        all_results = []
        for b in browsers:
            r = self._test_browser(b)
            all_results.append(r)
        return all_results


if __name__ == "__main__":
    import sys
    url = sys.argv[1] if len(sys.argv) > 1 else "https://www.python.org"
    runner = SeleniumRunner(url, headless=True)
    results = runner.run_all()
    print(results)
