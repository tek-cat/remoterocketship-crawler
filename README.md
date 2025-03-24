# RemoteRocketship Crawler (RRC)

A high-performance, asynchronous web crawler for extracting job listings from [RemoteRocketship.com](https://www.remoterocketship.com).

## Features

- 🚀 **Asynchronous crawling** using Crawl4AI
- 🤖 **AI-powered parsing** with OpenAI/instructor

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/remoterocketship-crawler.git
   cd remoterocketship-crawler
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` with your configuration:
   ```ini
   # Required
   LLM_API_KEY=your_openai_api_key
   LLM_BASE_URL=https://api.openai.com/v1
   LLM_MODEL=gpt-4-turbo

   # Optional
   DEFAULT_URL="https://remoterocketship.com"
   DEFAULT_PAGES=3
   SEMAPHORE_LIMIT=5
   ```

4. Set up cookies file:
   ```bash
   cp cookies.example.json cookies.json
   ```
   Edit `cookies.json` with your auth cookie. You can obtain the cookie by inspecting network requests in your browser's developer tools after logging in. The auth cookie ends with `-auth-token`.
   ```json
   [
       {
           "name": "<token>-auth-token",
           "value": "<value>",
           "domain": "www.remoterocketship.com",
           "path": "/"
       }
   ]
   ```

## Usage

### Basic Crawling
```bash
python rrc.py crawl
```

### Advanced Options
```bash
python rrc.py crawl \
  --url "https://www.remoterocketship.com/?page=1&sort=DateAdded" \
  --pages 5 \
  --semaphore_limit 10 \
  --save_job_list_metadata true \
  --save_job_metadata true
```

### Using Existing Job List
```bash
python rrc.py crawl --from-job-list="rrc-crawl.2024-03-30T12:00:00.job-list-metadata.json"
```

### View Configuration
```bash
python rrc.py config
```

### View Environment Variables
```bash
python rrc.py dotenv
```

## Output Files

The crawler generates two types of output files:

1. **Job List Metadata** (`rrc-crawl.{timestamp}.job-list-metadata.json`):
   - Contains raw crawled data from listing pages
   - Includes all discovered job links

2. **Job Metadata** (`rrc-crawl.{timestamp}.job-metadata.json`):
   - Contains raw crawled data from and job pages
   - Includes structured job data parsed by LLM

## Project Structure
```
remoterocketship-crawler/
├── rrc.py                # Main CLI interface
├── jobs.py               # Crawling and parsing logic
├── schema.py             # Data models
├── date.py               # Date parsing utilities
├── requirements.txt      # Dependencies
├── cookies.example.json  # Cookies template
└── .env.example          # Environment template
```
