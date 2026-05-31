import requests
from bs4 import BeautifulSoup
import json
import time
import re
from urllib.parse import urljoin
import csv
from datetime import datetime

class BestBlogsScraper:
    def __init__(self):
        self.base_url = "https://www.bestblogs.dev"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
        }
        self.articles = []

    def fetch_page(self, url):
        """Fetch a web page with error handling"""
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None

    def extract_articles_from_html(self, html_content):
        """Extract article data from HTML content"""
        if not html_content:
            return []

        soup = BeautifulSoup(html_content, 'html.parser')
        articles = []

        article_cards = soup.find_all('article') or soup.find_all(class_=re.compile(r'article|post|item', re.I))

        if not article_cards:
            all_links = soup.find_all('a', href=True)
            for link in all_links:
                href = link.get('href', '')
                if '/articles/' in href or '/post/' in href or '/blog/' in href:
                    title = link.get_text(strip=True)
                    if title and len(title) > 10:
                        full_url = urljoin(self.base_url, href)
                        articles.append({
                            'title': title,
                            'url': full_url,
                            'rating': None,
                            'content': None,
                            'rank': len(articles) + 1
                        })

        for card in article_cards:
            article_data = self.parse_article_card(card)
            if article_data:
                articles.append(article_data)

        return articles

    def parse_article_card(self, card):
        """Parse a single article card element"""
        try:
            title_elem = card.find(['h1', 'h2', 'h3', 'a']) or card.find(class_=re.compile(r'title|name', re.I))
            title = title_elem.get_text(strip=True) if title_elem else ''

            link_elem = card.find('a', href=True) or (title_elem if title_elem and title_elem.name == 'a' else None)
            url = ''
            if link_elem:
                url = link_elem.get('href', '')
                if url and not url.startswith('http'):
                    url = urljoin(self.base_url, url)

            rating_elem = card.find(class_=re.compile(r'rating|score|vote|point', re.I))
            rating = None
            if rating_elem:
                rating_text = rating_elem.get_text(strip=True)
                rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                if rating_match:
                    rating = float(rating_match.group(1))

            content_elem = card.find(class_=re.compile(r'desc|summary|excerpt|content', re.I))
            content = content_elem.get_text(strip=True) if content_elem else None

            return {
                'title': title,
                'url': url,
                'rating': rating,
                'content': content,
                'rank': len(self.articles) + 1
            }
        except Exception as e:
            print(f"Error parsing article card: {e}")
            return None

    def extract_json_data(self, html_content):
        """Try to extract JSON data embedded in the page"""
        if not html_content:
            return []

        json_patterns = [
            r'window\.__INITIAL_STATE__\s*=\s*({.*?});',
            r'window\.__DATA__\s*=\s*({.*?});',
            r'"articles"\s*:\s*(\[.*?\])',
            r'"posts"\s*:\s*(\[.*?\])',
        ]

        for pattern in json_patterns:
            matches = re.findall(pattern, html_content, re.DOTALL)
            for match in matches:
                try:
                    if match.startswith('{') or match.startswith('['):
                        data = json.loads(match)
                        return self.parse_json_data(data)
                except json.JSONDecodeError:
                    continue

        return []

    def parse_json_data(self, data):
        """Parse JSON data structure for articles"""
        articles = []

        def recursive_search(obj, depth=0):
            if depth > 10 or not obj:
                return

            if isinstance(obj, dict):
                if 'title' in obj and ('url' in obj or 'link' in obj):
                    url = obj.get('url') or obj.get('link') or ''
                    if not url.startswith('http'):
                        url = urljoin(self.base_url, url)

                    articles.append({
                        'title': obj.get('title', ''),
                        'url': url,
                        'rating': obj.get('rating') or obj.get('score') or obj.get('points'),
                        'content': obj.get('content') or obj.get('description') or obj.get('excerpt'),
                        'rank': len(articles) + 1
                    })

                for value in obj.values():
                    recursive_search(value, depth + 1)

            elif isinstance(obj, list):
                for item in obj:
                    recursive_search(item, depth + 1)

        recursive_search(data)
        return articles

    def scrape_main_page(self):
        """Scrape articles from the main page"""
        print("Fetching main page...")
        html = self.fetch_page(self.base_url)

        if html:
            json_articles = self.extract_json_data(html)
            if json_articles:
                print(f"Found {len(json_articles)} articles from JSON data")
                self.articles.extend(json_articles)
                return

            html_articles = self.extract_articles_from_html(html)
            if html_articles:
                print(f"Found {len(html_articles)} articles from HTML")
                self.articles.extend(html_articles)
                return

        print("Trying to find API endpoint...")
        self.try_api_endpoints()

    def try_api_endpoints(self):
        """Try common API endpoints"""
        endpoints = [
            "/api/articles",
            "/api/posts",
            "/api/blogs",
            "/articles.json",
            "/posts.json",
        ]

        for endpoint in endpoints:
            url = urljoin(self.base_url, endpoint)
            print(f"Trying {url}...")
            html = self.fetch_page(url)

            if html and ('[' in html or '{' in html):
                articles = self.extract_json_data(html)
                if articles:
                    print(f"Found {len(articles)} articles from {endpoint}")
                    self.articles.extend(articles)
                    return

    def get_article_content(self, url):
        """Get full content of a specific article"""
        print(f"Fetching article: {url}")
        html = self.fetch_page(url)

        if html:
            soup = BeautifulSoup(html, 'html.parser')

            content_elem = soup.find('article') or soup.find(class_=re.compile(r'content|post|article', re.I))
            if content_elem:
                return content_elem.get_text(strip=True)

            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc:
                return meta_desc.get('content', '')

        return None

    def enrich_articles_with_content(self):
        """Fetch full content for each article"""
        for article in self.articles:
            if not article['content']:
                content = self.get_article_content(article['url'])
                if content:
                    article['content'] = content[:500]
                time.sleep(0.5)

    def sort_by_rating(self):
        """Sort articles by rating in descending order"""
        rated_articles = [a for a in self.articles if a.get('rating') is not None]
        unrated_articles = [a for a in self.articles if a.get('rating') is None]

        rated_articles.sort(key=lambda x: x['rating'], reverse=True)
        for i, article in enumerate(rated_articles, 1):
            article['rank'] = i

        return rated_articles + unrated_articles

    def save_to_json(self, filename='articles.json'):
        """Save articles to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.articles, f, ensure_ascii=False, indent=2)
        print(f"Saved {len(self.articles)} articles to {filename}")

    def save_to_csv(self, filename='articles.csv'):
        """Save articles to CSV file"""
        if not self.articles:
            print("No articles to save")
            return

        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['rank', 'title', 'url', 'rating', 'content'])
            writer.writeheader()
            writer.writerows(self.articles)
        print(f"Saved {len(self.articles)} articles to {filename}")

    def display_articles(self):
        """Display articles in console"""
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

    def run(self):
        """Main execution method"""
        print("Starting BestBlogs scraper...")
        print(f"Target: {self.base_url}")

        self.scrape_main_page()

        if self.articles:
            print("\nEnriching articles with full content...")
            self.enrich_articles_with_content()

            sorted_articles = self.sort_by_rating()
            self.articles = sorted_articles

            self.display_articles()
            self.save_to_json()
            self.save_to_csv()

            print("\nScraping completed successfully!")
        else:
            print("\nNo articles found. The website might use JavaScript rendering.")
            print("Try using the Selenium-based scraper for dynamic content.")

        return self.articles

if __name__ == "__main__":
    scraper = BestBlogsScraper()
    articles = scraper.run()
