# remoterocketship-crawler

A high-performance, asynchronous web crawler for extracting job listings from [remoterocketship.com](https://www.remoterocketship.com)

### Features

- 🚀 **Asynchronous crawling** using Crawl4AI
- 🤖 **AI-powered parsing** with OpenAI/instructor

### Installation

#### 1. Clone repository and install dependencies
   ```bash
   # 1. Clone the repository:
   git clone https://github.com/yourusername/remoterocketship-crawler.git
   cd remoterocketship-crawler

   # 2. Setup virtual environment
   python -m venv venv

   # 3. Install dependencies
   pip install -r requirements.txt
   crawl4ai-setup
   crawl4ai-doctor
   ```

#### 2. Set up environment variables:
   Copy example config to `.env`
   ```bash
   cp .env.example .env
   ```
   Edit `.env` as follows:
   ```ini
   # Required
   LLM_API_KEY=<openai_api_key>
   LLM_BASE_URL=<openai_base_url>
   LLM_MODEL=<openai_model>

   # Optional
   DEFAULT_URL="https://remoterocketship.com"
   DEFAULT_PAGES=1
   SEMAPHORE_LIMIT=5
   ```

#### 3. Set up cookies file:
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

```bash
# Basic Crawling
python rrc.py crawl

# Advanced Options
python rrc.py crawl \
  --url "https://www.remoterocketship.com/?page=1&sort=DateAdded" \
  --pages 5 \
  --semaphore_limit 10 \

# Using Existing Job List
python rrc.py crawl --resume-from="rrc-crawl.2024-03-30T12:00:00.json"

# View Configuration
python rrc.py config

# View Environment Variables
python rrc.py dotenv
```

## Output Files

#### **`rrc-crawl.{timestamp}.json`**
- Contains raw crawled data from listing pages
- Includes all discovered job links
- Contains raw crawled data from job pages
- Includes json data parsed by LLM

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
