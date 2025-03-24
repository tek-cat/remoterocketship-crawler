import json
from crawl4ai import AsyncWebCrawler
from crawl4ai.async_configs import BrowserConfig, CrawlerRunConfig, CacheMode
from openai import OpenAI
import asyncio
import instructor
from dotenv import dotenv_values
from schema import Job
from itertools import accumulate
import re

DOTENV = dotenv_values('.env')

async def wrap_with_semaphore(semaphore, fn, args):
    async with semaphore:
        return await fn(*args)

async def crawl_job_list(list_urls, browser_config, semaphore_limit):

    async def crawl(url, browser_config):
        js_commands = [
            "(() => {if (!window.location.href.includes('page=1')) { [...document.querySelectorAll('button')].filter(a => a.innerText.includes('→')).pop().click() }} )() ",
            "(() => {if (!window.location.href.includes('page=1')) { [...document.querySelectorAll('button')].filter(a => a.innerText.includes('←')).pop().click() }} )() ",
            "document.documentElement.classList.add('ready4crawl')"
        ]

        run_config = CrawlerRunConfig(delay_before_return_html=3,
                                      js_code=js_commands,
                                      cache_mode=CacheMode.BYPASS,
                                      scan_full_page=True,
                                      wait_for="css:html.ready4crawl")

        async with AsyncWebCrawler(config=browser_config) as crawler:
            result = await crawler.arun(
                url=url,
                config=run_config
            )
            return {
                "url": url,
                "links": result.links,
                "markdown": result.markdown,
                "html": result.html
            }

    semaphore = asyncio.Semaphore(semaphore_limit)
    tasks = [wrap_with_semaphore(semaphore, crawl, (url, browser_config)) for url in list_urls]
    return await asyncio.gather(*tasks)

def extract_links(result):
    job_link_re = r'\/company\/.*\/jobs\/'
    return list(set(filter(lambda link: len(re.findall(job_link_re, link)) >= 1,
                            list(accumulate([[link['href'] for link in page['links']['internal']]
                                            for page in result])).pop())))

async def crawl_job_links(job_links, browser_config, semaphore_limit, rrc):

    async def crawl(url, browser_config):
        run_config = CrawlerRunConfig(delay_before_return_html=3,
                                      wait_for="css:.bg-primary.flex.flex-col.px-4.py-4.items-start",
                                      css_selector="div.bg-primary.flex.flex-col.px-4.py-4.items-start")

        def parse(result):
            print(f'Parsing job with LLM: {result.url}')
            ai_client = instructor.from_openai(OpenAI(
                base_url=DOTENV['LLM_BASE_URL'],
                api_key=DOTENV['LLM_API_KEY']
            ))
            try:
                return ai_client.chat.completions.create(
                    model=DOTENV['LLM_MODEL'],
                    messages=[
                        {
                            "role": "user",
                            "content": f"""
                            Extract: Job listing data
                            {result.markdown}
                            """,
                        },
                    ],
                    response_model=Job,
                )
            except Exception as e:
                return {"error": e}

        async with AsyncWebCrawler(config=browser_config) as crawler:
            result = await crawler.arun(
                url=url,
                config=run_config
            )
            try:
                job = parse(result)
                if rrc.save_job_list:
                    outfile = f'{rrc.DEFAULT_OUTFILE_PREFIX}.job-metadata.json'
                    with open(outfile, 'a') as json_file:
                        json_file.write(f'{job.model_dump_json()}\n')
                return {
                    "url": url,
                    "markdown": result.markdown,
                    "json": job.model_dump(mode='json')
                }
            except Exception as e:
                print(f'Error parsing with LLM: {e}')
                return {
                    "url": url,
                    "markdown": result.markdown,
                    "json": e
                }

    semaphore = asyncio.Semaphore(semaphore_limit)
    tasks = [wrap_with_semaphore(semaphore, crawl, (url, browser_config)) for url in job_links]
    return sorted(await asyncio.gather(*tasks), key=lambda job: job['json']['posted_iso'], reverse=True)
