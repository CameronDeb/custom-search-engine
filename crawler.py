import requests
from bs4 import BeautifulSoup
import os
import json
from urllib.parse import urljoin, urlparse

# --- configuration ---
START_URL = "https://en.wikipedia.org/wiki/Python_(programming_language)" # url to start crawling
MAX_PAGES = 10 # maximum number of pages to crawl
DATA_DIR = "crawled_data" # directory to store crawled data

def is_valid_url(url):
    # checks if a url is valid for crawling
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https")

def crawl():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

    crawled_urls = set()
    queue = [START_URL]
    pages_crawled = 0

    while queue and pages_crawled < MAX_PAGES:
        url = queue.pop(0)
        if url in crawled_urls:
            continue

        try:
            response = requests.get(url, timeout=5)
            if response.status_code != 200:
                continue

            crawled_urls.add(url)
            pages_crawled += 1
            print(f"crawling [{pages_crawled}/{MAX_PAGES}]: {url}")

            soup = BeautifulSoup(response.content, 'html.parser')

            # extract text
            text = soup.get_text(separator=' ', strip=True)

            # save content
            page_data = {'url': url, 'text': text}
            filename = os.path.join(DATA_DIR, f"page_{pages_crawled}.json")
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(page_data, f)

            # find new links to crawl
            for link in soup.find_all('a', href=True):
                abs_link = urljoin(url, link['href'])
                if is_valid_url(abs_link) and urlparse(abs_link).netloc == urlparse(START_URL).netloc:
                    if abs_link not in crawled_urls:
                        queue.append(abs_link)

        except requests.RequestException as e:
            print(f"error fetching {url}: {e}")

if __name__ == "__main__":
    crawl()

