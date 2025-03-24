#!/usr/bin/env python3

import json
import re
import fire
import instructor
import jobs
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
    DEFAULT_OUTFILE_PREFIX = f'rrc-crawl.{NOW}'
    DEFAULT_PAGES=1
    DEFAULT_SAVE_JOB_LIST_METADATA=True
    DEFAULT_SAVE_JOB_METADATA=True
    DEFAULT_SEMAPHORE_LIMIT=10

    def __init__(self,
                 url=env_or('DEFAULT_URL', DEFAULT_URL),
                 pages=env_or('DEFAULT_PAGES', DEFAULT_PAGES),
                 from_job_list=None,
                 save_job_list=env_or('DEFAULT_SAVE_JOB_LIST_METADATA', DEFAULT_SAVE_JOB_LIST_METADATA),
                 save_job_metadata=env_or('DEFAULT_SAVE_JOB_METADATA', DEFAULT_SAVE_JOB_METADATA),
                 semaphore_limit=env_or('SEMAPHORE_LIMIT', DEFAULT_SEMAPHORE_LIMIT)):

        def remove_page_from_url(url):
            pattern = r"page=[0-9]+&?"
            return re.sub(pattern, '', url).rstrip('&') if re.search(pattern, url) else url

        def set_page_on_url(url, page_number):
            return f"{remove_page_from_url(url)}&page={page_number}"

        self.urls = list(map(lambda page_number: set_page_on_url(url, page_number), range(1, pages + 1, 1)))
        self.save_job_list = save_job_list
        self.save_job_metadata = save_job_metadata
        self.from_job_list = from_job_list
        self.pages = pages
        self.semaphore_limit = semaphore_limit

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
                "pages": self.pages,
                "urls": self.urls,
                "cookies": self._cookies,
                "save_job_list": self.save_job_list,
                "save_job_metadata": self.save_job_metadata,
                "from_job_list": self.from_job_list,
                "now": NOW
            }
        }

    def config(self):
        """Display configuration and exit"""
        print(json.dumps(self._gen_config(), indent=2))

    def dotenv(self):
        """Display .env key value pairs and exit"""
        print(json.dumps(DOTENV, indent=2))

    async def crawl(self):

        self.config()
        self.dotenv()

        if self.from_job_list is None:

            job_list = await jobs.crawl_job_list(self.urls, self._browser_config, self.semaphore_limit)
            job_links = jobs.extract_links(job_list)
            print(f'Found {len(job_links)} job links')

            if self.save_job_list:
                outfile = f'{self.DEFAULT_OUTFILE_PREFIX}.job-list-metadata.json'
                with open(outfile, 'w') as json_file:
                    data = {
                        "config": self._gen_config()['config'],
                        "dotenv": DOTENV,
                        "job_links": job_links,
                        "data": job_list
                    }
                    json.dump(data, json_file, indent=4)
                    print(f'Wrote job list to outfile: {outfile}')

        else:
            try:
                print(f'Crawling jobs from link file: {self.from_job_list}')
                job_links = json.loads(open(self.from_job_list).read())['job_links']
                print(f'Found {len(job_links)} job links')

            except Exception as e:
                print(f'Error loading job list metadata: {e}')
                exit(-1)


        job_data = await jobs.crawl_job_links(job_links, self._browser_config, self.semaphore_limit, self)

        if self.save_job_metadata:
            outfile = f'{self.DEFAULT_OUTFILE_PREFIX}.job-metadata.json'
            with open(outfile, 'w') as json_file:
                data = {
                    "config": self._gen_config()['config'],
                    "dotenv": DOTENV,
                    "data": job_data
                }
                json.dump(data, json_file, indent=4)
                print(f'Wrote job metadata to outfile: {outfile}')

if __name__ == '__main__':
    fire.Fire(RRC)
