#!/usr/bin/env python3

import json
import re
import fire
import instructor
from rrc import jobs
from datetime import datetime
from dotenv import dotenv_values
from crawl4ai.async_configs import BrowserConfig

DOTENV = dotenv_values('.env')
NOW = datetime.now().isoformat()

def env_or(key, orVal):
    try:
        orVal = int(orVal)
    except Exception:
        pass
    return DOTENV[key] if key in DOTENV.keys() else orVal

class RRC():
    """remoterocketship-crawler"""

    DEFAULT_URL = 'https://www.remoterocketship.com/?page=1&sort=DateAdded'
    DEFAULT_PAGES=1
    DEFAULT_SAVE_JOB_LIST_METADATA=True
    DEFAULT_SAVE_JOB_METADATA=True
    DEFAULT_SEMAPHORE_LIMIT=10

    OUTFILE = f'rrc-crawl.{NOW}.json'

    def __init__(self,
                 url=env_or('DEFAULT_URL', DEFAULT_URL),
                 pages=env_or('DEFAULT_PAGES', DEFAULT_PAGES),
                 resume_from=None,
                 semaphore_limit=env_or('SEMAPHORE_LIMIT', DEFAULT_SEMAPHORE_LIMIT)):

        def remove_page_from_url(url):
            pattern = r"page=[0-9]+&?"
            return re.sub(pattern, '', url).rstrip('&') if re.search(pattern, url) else url

        def set_page_on_url(url, page_number):
            return f"{remove_page_from_url(url)}&page={page_number}"

        self.url = remove_page_from_url(url)
        self.pages = pages
        self.urls = list(map(lambda page_number: set_page_on_url(self.url, page_number), range(1, self.pages + 1, 1)))
        self.resume_from = resume_from
        self.semaphore_limit = semaphore_limit

        self.from_data = None
        self.job_links = None
        self.job_list = None
        self.job_data = None

        try:
            self._cookies = json.loads(open('cookies.json').read())
            self._browser_config = BrowserConfig(cookies=self._cookies)
        except Exception as e:
            self._cookies = {}
            print(f"Error loading cookies.json: {e}")
            exit(-1)

    def _gen_config(self):
        return {
            "config": {
                "now": NOW,
                "resume_from": self.resume_from,
                "url": self.url,
                "pages": self.pages,
                "urls": self.urls,
                "cookies": self._cookies,
                "dotenv": DOTENV
            }
        }

    def config(self):
        """Display configuration and exit"""
        print(json.dumps(self._gen_config(), indent=2))

    def dotenv(self):
        """Display .env key value pairs and exit"""
        print(json.dumps(DOTENV, indent=2))

    def _gen_output(self):
        return {
            "config": self._gen_config()['config'],
            "job_links": self.job_links,
            "job_list": self.job_list,
            "job_data": (list(sorted(self.job_data, key=lambda job: job['json']['posted_iso'], reverse=True))
                         if self.job_data is not None and len(self.job_data) > 1 else None)
        }

    def _write_output(self):
        with open(self.OUTFILE, 'w') as json_file:
            json.dump(self._gen_output(), json_file, indent=4)
            print(f'Wrote data to outfile: {self.OUTFILE}')

    async def crawl(self):

        self.config()

        if self.resume_from is None:

            self.job_list = await jobs.crawl_job_list(self)
            self.job_links = jobs.extract_links(self.job_list)
            print(f'Found {len(self.job_links)} job links')
            self._write_output()

        else:
            try:
                print(f'Resuming crawl from: {self.resume_from}')
                self.from_data = json.loads(open(self.resume_from).read())
                self.job_links = self.from_data['job_links']
                self.job_list = self.from_data['job_list']
                print(f'Found {len(self.job_links)} job links')

            except Exception as e:
                print(f'Error loading job list metadata: {e}')
                exit(-1)

        self.job_data = await jobs.crawl_job_links(self)

        self._write_output()

def main():
    fire.Fire(RRC)

if __name__ == '__main__':
    main()
