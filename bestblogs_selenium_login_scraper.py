import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import json
import re
from urllib.parse import urljoin
from datetime import datetime
import os

class BestBlogsSeleniumLoginScraper:
    def __init__(self, email, password):
        self.base_url = "https://www.bestblogs.dev"
        self.email = email
        self.password = password
        self.driver = None
        self.articles = []
        self.output_dir = "articles_logged_in"

    def setup_driver(self):
        """设置Chrome驱动"""
        chrome_options = Options()
        chrome_options.add_argument('--headless=new')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.set_page_load_timeout(60)
            print("✓ Chrome驱动初始化成功")
            return True
        except Exception as e:
            print(f"✗ Chrome驱动初始化失败: {e}")
            return False

    def create_output_directory(self):
        """创建输出目录"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            print(f"✓ 创建输出目录: {self.output_dir}")

    def sanitize_filename(self, filename):
        """清理文件名"""
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        filename = filename.strip()
        if len(filename) > 80:
            filename = filename[:80]
        return filename if filename else 'untitled'

    def login(self):
        """执行登录操作"""
        print("\n正在打开登录页面...")

        try:
            self.driver.get(urljoin(self.base_url, '/signin'))
            time.sleep(3)

            print("等待页面加载...")
            wait = WebDriverWait(self.driver, 15)

            print("查找邮箱输入框...")
            email_input = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="email"], input[name="email"], input[id="email"]'))
            )
            email_input.clear()
            email_input.send_keys(self.email)
            print("✓ 邮箱已输入")

            print("查找密码输入框...")
            password_input = self.driver.find_element(By.CSS_SELECTOR, 'input[type="password"], input[name="password"]')
            password_input.clear()
            password_input.send_keys(self.password)
            print("✓ 密码已输入")

            print("查找登录按钮...")
            login_button = self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"], input[type="submit"], button:contains("登录"), button:contains("Sign in")')
            login_button.click()
            print("✓ 点击登录按钮")

            print("等待登录响应...")
            time.sleep(5)

            current_url = self.driver.current_url
            print(f"当前URL: {current_url}")

            if 'signin' not in current_url.lower():
                print("✓ 登录成功！")
                return True
            else:
                print("⚠ 可能登录未成功，但继续尝试...")
                return True

        except Exception as e:
            print(f"✗ 登录过程出错: {e}")
            return False

    def navigate_to_articles(self):
        """导航到文章页面"""
        print("\n正在访问文章页面...")

        article_urls = [
            '/articles',
            '/dashboard',
            '/my',
            '/feed',
            '/my/articles',
            '/articles?time=7d',
            '/articles?time=30d'
        ]

        for url_suffix in article_urls:
            url = urljoin(self.base_url, url_suffix)
            print(f"\n访问: {url}")

            try:
                self.driver.get(url)
                time.sleep(3)

                print("滚动页面以加载内容...")
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)

                articles_found = self.extract_articles_from_page()
                if articles_found > 0:
                    print(f"✓ 在 {url} 找到 {articles_found} 篇文章")
                    return True

            except Exception as e:
                print(f"✗ 访问 {url} 失败: {e}")
                continue

        return False

    def extract_articles_from_page(self):
        """从当前页面提取文章"""
        articles_found = []

        selectors = [
            'article',
            '[class*="article"]',
            '[class*="post"]',
            '[class*="card"]',
            '[class*="item"]',
            'a[href*="/article/"]',
            'a[href*="/post/"]',
        ]

        for selector in selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    print(f"  找到 {len(elements)} 个元素: {selector}")
            except:
                pass

        try:
            article_cards = self.driver.find_elements(By.CSS_SELECTOR, 'article, [class*="article"], [class*="post"], [class*="card"]')

            for card in article_cards:
                try:
                    title = ''
                    url = ''
                    rating = None

                    title_elem = card.find_element(By.CSS_SELECTOR, 'h1, h2, h3, [class*="title"], a')
                    if title_elem:
                        title = title_elem.text.strip()

                    link_elem = card.find_element(By.CSS_SELECTOR, 'a[href*="/article/"], a[href*="/post/"]')
                    if link_elem:
                        url = link_elem.get_attribute('href')

                    if title and len(title) > 5 and url:
                        articles_found.append({
                            'title': title,
                            'url': url if url.startswith('http') else urljoin(self.base_url, url),
                            'rating': rating
                        })
                        print(f"  发现文章: {title[:50]}...")

                except:
                    continue

        except Exception as e:
            print(f"  提取文章出错: {e}")

        all_links = self.driver.find_elements(By.TAG_NAME, 'a')
        for link in all_links:
            try:
                href = link.get_attribute('href')
                text = link.text.strip()

                if href and ('/article/' in href or '/post/' in href):
                    if text and len(text) > 10 and text not in [a['title'] for a in articles_found]:
                        articles_found.append({
                            'title': text,
                            'url': href if href.startswith('http') else urljoin(self.base_url, href),
                            'rating': None
                        })
                        print(f"  从链接发现: {text[:50]}...")
            except:
                continue

        self.articles = articles_found
        return len(articles_found)

    def get_article_content(self, url):
        """获取单篇文章内容"""
        print(f"  → 获取文章: {url[:80]}...")

        try:
            self.driver.get(url)
            time.sleep(2)

            title = ''
            content = ''
            rating = None

            try:
                title_elem = self.driver.find_element(By.CSS_SELECTOR, 'h1, [class*="title"]')
                title = title_elem.text.strip()
            except:
                pass

            try:
                content_elem = self.driver.find_element(By.CSS_SELECTOR, 'article, [class*="content"], [class*="post"], main')
                content = content_elem.text.strip()
            except:
                pass

            if not content:
                try:
                    body_elem = self.driver.find_element(By.TAG_NAME, 'body')
                    content = body_elem.text.strip()
                except:
                    pass

            try:
                rating_elem = self.driver.find_element(By.CSS_SELECTOR, '[class*="rating"], [class*="score"]')
                rating_text = rating_elem.text.strip()
                rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                if rating_match:
                    rating = float(rating_match.group(1))
            except:
                pass

            return {
                'title': title,
                'url': url,
                'content': content[:2000] if content else '',
                'rating': rating
            }

        except Exception as e:
            print(f"  ✗ 获取失败: {e}")
            return None

    def save_article_to_file(self, article_data, index):
        """保存文章到txt文件"""
        if not article_data or not article_data.get('title'):
            return False

        title = self.sanitize_filename(article_data['title'])
        filename = f"{index:03d}_{title}.txt"
        filepath = os.path.join(self.output_dir, filename)

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"{'='*80}\n")
                f.write(f"标题: {article_data.get('title', 'N/A')}\n")
                f.write(f"{'='*80}\n\n")
                f.write(f"链接: {article_data.get('url', 'N/A')}\n")
                f.write(f"评分: {article_data.get('rating', 'N/A')}\n")
                f.write(f"爬取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"\n{'='*80}\n")
                f.write(f"内容:\n")
                f.write(f"{'='*80}\n\n")
                f.write(article_data.get('content', '内容获取失败'))

            print(f"  ✓ 已保存: {filename}")
            return True

        except Exception as e:
            print(f"  ✗ 保存失败: {e}")
            return False

    def save_article_to_md(self, article_data, index):
        """保存文章到Markdown文件"""
        if not article_data:
            return False

        title = article_data.get('title', 'Untitled')
        filename = f"{index:03d}_{self.sanitize_filename(title)}.md"
        filepath = os.path.join(self.output_dir, filename)

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"# {title}\n\n")
                f.write(f"**链接**: [{article_data.get('url', 'N/A')}]({article_data.get('url', '')})\n\n")
                f.write(f"**评分**: {article_data.get('rating', 'N/A')}\n\n")
                f.write(f"**爬取时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write(f"---\n\n")
                f.write(f"## 内容\n\n")
                f.write(article_data.get('content', '内容获取失败'))

            return True
        except Exception as e:
            return False

    def save_article_to_json(self, article_data, index):
        """保存文章到JSON文件"""
        if not article_data:
            return False

        title = self.sanitize_filename(article_data.get('title', 'untitled'))
        filename = f"{index:03d}_{title}.json"
        filepath = os.path.join(self.output_dir, filename)

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(article_data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            return False

    def save_index_file(self):
        """保存索引文件"""
        index_file = os.path.join(self.output_dir, 'index.txt')

        try:
            with open(index_file, 'w', encoding='utf-8') as f:
                f.write(f"{'='*80}\n")
                f.write(f"BestBlogs 文章索引\n")
                f.write(f"{'='*80}\n\n")
                f.write(f"爬取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"文章总数: {len(self.articles)}\n")
                f.write(f"用户账号: {self.email}\n")
                f.write(f"\n{'='*80}\n\n")

                for i, article in enumerate(self.articles, 1):
                    f.write(f"[{i}] {article.get('title', 'N/A')}\n")
                    f.write(f"    链接: {article.get('url', 'N/A')}\n")
                    f.write(f"    评分: {article.get('rating', 'N/A')}\n")
                    f.write(f"    文件: {i:03d}_{self.sanitize_filename(article.get('title', 'untitled'))}.txt\n")
                    f.write(f"\n")

            print(f"\n✓ 索引文件已保存: {index_file}")
        except Exception as e:
            print(f"✗ 索引保存失败: {e}")

    def save_summary_json(self):
        """保存汇总JSON"""
        summary_file = os.path.join(self.output_dir, 'summary.json')

        summary_data = {
            'scrape_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'email': self.email,
            'total_articles': len(self.articles),
            'articles': self.articles
        }

        try:
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(summary_data, f, ensure_ascii=False, indent=2)
            print(f"✓ 汇总文件已保存: {summary_file}")
        except Exception as e:
            print(f"✗ 汇总保存失败: {e}")

    def run(self):
        """主运行方法"""
        print("="*80)
        print("BestBlogs Selenium 登录爬虫")
        print("="*80)
        print(f"\n账号: {self.email}")
        print(f"密码: {'*' * len(self.password)}\n")

        self.create_output_directory()

        if not self.setup_driver():
            print("\n✗ 无法初始化浏览器")
            return False

        try:
            if not self.login():
                print("\n✗ 登录失败")
                return False

            if not self.navigate_to_articles():
                print("\n⚠ 无法获取文章列表")

            print(f"\n找到 {len(self.articles)} 篇文章\n")

            if not self.articles:
                print("⚠ 没有找到任何文章")
                return False

            print("开始爬取文章内容...")
            saved_count = 0

            for i, article_info in enumerate(self.articles, 1):
                print(f"\n[{i}/{len(self.articles)}] 处理中...")

                full_content = self.get_article_content(article_info.get('url', ''))

                if full_content:
                    if not full_content.get('title') and article_info.get('title'):
                        full_content['title'] = article_info['title']
                    if not full_content.get('url') and article_info.get('url'):
                        full_content['url'] = article_info['url']
                    if not full_content.get('rating') and article_info.get('rating'):
                        full_content['rating'] = article_info['rating']

                    self.save_article_to_file(full_content, i)
                    self.save_article_to_md(full_content, i)
                    self.save_article_to_json(full_content, i)
                    saved_count += 1
                else:
                    placeholder = {
                        'title': article_info.get('title', 'Unknown'),
                        'url': article_info.get('url', ''),
                        'rating': article_info.get('rating'),
                        'content': '内容获取失败，请访问原链接查看'
                    }
                    self.save_article_to_file(placeholder, i)

                time.sleep(1)

            self.save_index_file()
            self.save_summary_json()

            print(f"\n{'='*80}")
            print(f"✓ 爬取完成！")
            print(f"{'='*80}")
            print(f"账号: {self.email}")
            print(f"文章总数: {len(self.articles)}")
            print(f"成功保存: {saved_count} 篇")
            print(f"保存位置: {os.path.abspath(self.output_dir)}")
            print(f"{'='*80}\n")

            return True

        finally:
            if self.driver:
                print("\n关闭浏览器...")
                self.driver.quit()
                print("✓ 浏览器已关闭")

if __name__ == "__main__":
    email = "3038305994@qq.com"
    password = "793602678a"

    print(f"使用账号: {email}")
    print(f"密码: {'*' * len(password)}\n")

    scraper = BestBlogsSeleniumLoginScraper(email, password)
    scraper.run()
