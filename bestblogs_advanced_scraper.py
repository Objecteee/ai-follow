import requests
from bs4 import BeautifulSoup
import json
import time
import re
from urllib.parse import urljoin
import csv
from datetime import datetime

class BestBlogsAdvancedScraper:
    def __init__(self):
        self.base_url = "https://www.bestblogs.dev"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })
        self.articles = []

    def try_articles_page(self):
        """Try to access the articles listing page"""
        pages_to_try = [
            "/articles",
            "/articles?time=1d&qualified=true",
            "/blog",
            "/posts",
            "/en/articles",
            "/en/blog",
        ]

        for page in pages_to_try:
            url = urljoin(self.base_url, page)
            print(f"Trying: {url}")

            try:
                response = self.session.get(url, timeout=10)
                if response.status_code == 200:
                    articles = self.extract_from_page(response.text, url)
                    if articles:
                        print(f"Found {len(articles)} articles on {page}")
                        self.articles.extend(articles)
                        return True
            except Exception as e:
                print(f"Error accessing {page}: {e}")
                continue

        return False

    def extract_from_page(self, html, page_url):
        """Extract articles from HTML page"""
        soup = BeautifulSoup(html, 'html.parser')
        articles = []

        script_tags = soup.find_all('script')
        for script in script_tags:
            if script.string:
                json_data = self.extract_json_from_script(script.string)
                if json_data:
                    articles.extend(json_data)

        if not articles:
            articles = self.extract_articles_selenium_style(soup)

        return articles

    def extract_json_from_script(self, script_text):
        """Extract JSON data from script tags"""
        articles = []

        patterns = [
            r'window\.__\w+__\s*=\s*(\{.*?\});',
            r'window\.__INITIAL_STATE__\s*=\s*(\{.*?\});',
            r'"articles"\s*:\s*(\[.*?\])',
            r'"posts"\s*:\s*(\[.*?\])',
            r'"data"\s*:\s*(\{.*?"articles".*?\})',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, script_text, re.DOTALL)
            for match in matches:
                try:
                    if match.startswith('{'):
                        data = json.loads(match)
                    elif match.startswith('['):
                        data = json.loads(match)
                    else:
                        continue

                    articles.extend(self.parse_json_articles(data))
                except (json.JSONDecodeError, KeyError) as e:
                    continue

        return articles

    def parse_json_articles(self, data, depth=0):
        """Recursively parse JSON data for articles"""
        articles = []
        if depth > 10:
            return articles

        if isinstance(data, dict):
            if 'title' in data and ('url' in data or 'link' in data or 'href' in data):
                url = data.get('url') or data.get('link') or data.get('href') or ''
                if not url.startswith('http'):
                    url = urljoin(self.base_url, url)

                title = data.get('title', '')

                if title and len(title) > 5 and '/articles/' in url or '/post/' in url:
                    articles.append({
                        'title': str(title),
                        'url': url,
                        'rating': data.get('rating') or data.get('score') or data.get('points') or data.get('rank'),
                        'content': data.get('content') or data.get('description') or data.get('excerpt'),
                        'rank': len(articles) + 1
                    })

            for key, value in data.items():
                if isinstance(value, (dict, list)):
                    articles.extend(self.parse_json_articles(value, depth + 1))

        elif isinstance(data, list):
            for item in data:
                articles.extend(self.parse_json_articles(item, depth + 1))

        return articles

    def extract_articles_selenium_style(self, soup):
        """Extract articles using various selectors"""
        articles = []

        selectors = [
            ('article', None),
            ('div[class*="article"]', None),
            ('div[class*="post"]', None),
            ('div[class*="card"]', None),
            ('a[href*="/article/"]', 'href'),
            ('a[href*="/post/"]', 'href'),
        ]

        seen_urls = set()

        for selector, attr in selectors:
            elements = soup.select(selector)
            for elem in elements:
                if attr:
                    url = elem.get(attr, '')
                    title = elem.get_text(strip=True)
                else:
                    link = elem.find('a', href=True)
                    if link:
                        url = link.get('href', '')
                        title = elem.get_text(strip=True)
                    else:
                        continue

                if url and '/article/' in url or '/post/' in url or '/blog/' in url:
                    if url not in seen_urls and len(title) > 10:
                        seen_urls.add(url)
                        if not url.startswith('http'):
                            url = urljoin(self.base_url, url)

                        articles.append({
                            'title': title,
                            'url': url,
                            'rating': self.extract_rating(elem),
                            'content': self.extract_content(elem),
                            'rank': len(articles) + 1
                        })

        return articles

    def extract_rating(self, element):
        """Extract rating from element"""
        rating_elem = element.find(class_=re.compile(r'rating|score|point|vote'))
        if rating_elem:
            rating_text = rating_elem.get_text(strip=True)
            rating_match = re.search(r'(\d+\.?\d*)', rating_text)
            if rating_match:
                return float(rating_match.group(1))
        return None

    def extract_content(self, element):
        """Extract content from element"""
        content_elem = element.find(['p', 'div'], class_=re.compile(r'desc|summary|excerpt|content'))
        if content_elem:
            return content_elem.get_text(strip=True)[:500]
        return None

    def get_page_html(self, url):
        """Get HTML from URL"""
        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                return response.text
        except Exception as e:
            print(f"Error getting {url}: {e}")
        return None

    def display_results(self):
        """Display scraped articles"""
        if not self.articles:
            print("No articles found")
            return

        print(f"\n{'='*80}")
        print(f"Found {len(self.articles)} articles")
        print('='*80)

        for i, article in enumerate(self.articles[:20], 1):
            print(f"\n[{i}] Title: {article['title']}")
            print(f"    URL: {article['url']}")
            if article.get('rating'):
                print(f"    Rating: {article['rating']}")
            if article.get('content'):
                print(f"    Content: {article['content'][:100]}...")

    def save_results(self):
        """Save results to files"""
        if not self.articles:
            print("No articles to save")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        json_file = f'articles_{timestamp}.json'
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(self.articles, f, ensure_ascii=False, indent=2)
        print(f"Saved to {json_file}")

        csv_file = f'articles_{timestamp}.csv'
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['rank', 'title', 'url', 'rating', 'content'])
            writer.writeheader()
            writer.writerows(self.articles)
        print(f"Saved to {csv_file}")

    def run(self):
        """Main execution method"""
        print("Starting BestBlogs Advanced Scraper...")
        print(f"Target: {self.base_url}")

        if self.try_articles_page():
            print("\nSuccessfully scraped from articles page!")
        else:
            print("\nCould not access articles page directly")
            print("The website might require authentication")

        if self.articles:
            self.display_results()
            self.save_results()
        else:
            print("\nNo articles found")
            print("\nAlternative approaches:")
            print("1. Use Selenium-based scraper for JavaScript-rendered content")
            print("2. Check if the website has an API endpoint")
            print("3. The website might require login to view articles")

        return self.articles

if __name__ == "__main__":
    scraper = BestBlogsAdvancedScraper()
    articles = scraper.run()
