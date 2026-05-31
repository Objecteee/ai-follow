import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import re
from urllib.parse import urljoin
import json
import csv

class BestBlogsSeleniumScraper:
    def __init__(self):
        self.base_url = "https://www.bestblogs.dev"
        self.articles = []
        self.driver = None

    def setup_driver(self):
        """Setup Chrome driver with options"""
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.set_page_load_timeout(30)
            print("Chrome driver initialized successfully")
        except Exception as e:
            print(f"Error initializing Chrome driver: {e}")
            print("Make sure Chrome is installed on your system")
            self.driver = None

    def scroll_page(self, scrolls=3, delay=2):
        """Scroll the page to load dynamic content"""
        for i in range(scrolls):
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(delay)
            print(f"Scroll {i+1}/{scrolls} completed")

    def extract_articles(self):
        """Extract article data using Selenium"""
        if not self.driver:
            print("Driver not initialized")
            return []

        articles = []

        selectors = [
            'article',
            '[class*="article"]',
            '[class*="post"]',
            '[class*="card"]',
            '[class*="item"]',
            'a[href*="/articles/"]',
            'a[href*="/post/"]',
            'a[href*="/blog/"]',
        ]

        for selector in selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    print(f"Found {len(elements)} elements with selector: {selector}")
                    break
            except Exception as e:
                continue

        try:
            article_cards = self.driver.find_elements(By.CSS_SELECTOR, 'article, [class*="article"], [class*="post"], [class*="card"]')

            for idx, card in enumerate(article_cards, 1):
                try:
                    title = ''
                    url = ''
                    rating = None
                    content = ''

                    title_elem = card.find_element(By.CSS_SELECTOR, 'h1, h2, h3, a, [class*="title"]')
                    if title_elem:
                        title = title_elem.text.strip()

                    link_elem = card.find_element(By.CSS_SELECTOR, 'a')
                    if link_elem:
                        url = link_elem.get_attribute('href')
                        if url and not url.startswith('http'):
                            url = urljoin(self.base_url, url)

                    try:
                        rating_elem = card.find_element(By.CSS_SELECTOR, '[class*="rating"], [class*="score"], [class*="point"]')
                        rating_text = rating_elem.text.strip()
                        rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                        if rating_match:
                            rating = float(rating_match.group(1))
                    except:
                        pass

                    try:
                        content_elem = card.find_element(By.CSS_SELECTOR, 'p, [class*="desc"], [class*="summary"], [class*="excerpt"]')
                        content = content_elem.text.strip()
                    except:
                        pass

                    if title and len(title) > 5:
                        articles.append({
                            'rank': idx,
                            'title': title,
                            'url': url,
                            'rating': rating,
                            'content': content[:500] if content else None
                        })

                except Exception as e:
                    print(f"Error parsing card {idx}: {e}")
                    continue

        except Exception as e:
            print(f"Error extracting articles: {e}")

        return articles

    def extract_all_links(self):
        """Extract all article links from the page"""
        if not self.driver:
            return []

        all_links = self.driver.find_elements(By.TAG_NAME, 'a')
        articles = []

        for link in all_links:
            try:
                href = link.get_attribute('href')
                text = link.text.strip()

                if href and ('/articles/' in href or '/post/' in href or '/blog/' in href):
                    if text and len(text) > 10 and text not in [a['title'] for a in articles]:
                        articles.append({
                            'title': text,
                            'url': href,
                            'rating': None,
                            'content': None,
                            'rank': len(articles) + 1
                        })
            except:
                continue

        return articles

    def get_page_source(self):
        """Get the rendered page source"""
        if self.driver:
            return self.driver.page_source
        return None

    def scrape(self, max_scrolls=5):
        """Main scraping method"""
        print("Starting Selenium-based scraper...")
        print(f"Target: {self.base_url}")

        self.setup_driver()

        if not self.driver:
            print("Failed to initialize driver")
            return []

        try:
            print("Loading page...")
            self.driver.get(self.base_url)

            print("Waiting for content to load...")
            time.sleep(5)

            print("Scrolling to load dynamic content...")
            self.scroll_page(scrolls=max_scrolls, delay=2)

            print("Extracting articles...")
            self.articles = self.extract_articles()

            if not self.articles:
                print("No structured articles found, extracting links...")
                self.articles = self.extract_all_links()

            print(f"\nFound {len(self.articles)} articles")

        except Exception as e:
            print(f"Error during scraping: {e}")

        finally:
            if self.driver:
                self.driver.quit()
                print("Browser closed")

        return self.articles

    def save_results(self, filename='articles_selenium.json'):
        """Save results to JSON"""
        if self.articles:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.articles, f, ensure_ascii=False, indent=2)
            print(f"Saved to {filename}")

    def display_results(self):
        """Display scraped articles"""
        if not self.articles:
            print("No articles to display")
            return

        print(f"\n{'='*80}")
        print(f"Scraped {len(self.articles)} Articles")
        print('='*80)

        for article in self.articles[:20]:
            print(f"\n[{article['rank']}] {article['title']}")
            print(f"    URL: {article['url']}")
            if article.get('rating'):
                print(f"    Rating: {article['rating']}")

if __name__ == "__main__":
    scraper = BestBlogsSeleniumScraper()
    articles = scraper.scrape(max_scrolls=3)

    if articles:
        scraper.display_results()
        scraper.save_results()

        with open('articles_selenium.csv', 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['rank', 'title', 'url', 'rating', 'content'])
            writer.writeheader()
            writer.writerows(articles)
        print("\nAlso saved to CSV format")
    else:
        print("\nNo articles found. The website structure might have changed.")
