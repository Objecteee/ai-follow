import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import json
import re
from urllib.parse import urljoin
from datetime import datetime
import os

class BestBlogsNewLoginScraper:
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

    def login_with_email_code(self):
        """使用邮箱验证码登录"""
        print("\n正在尝试邮箱验证码登录...")

        try:
            self.driver.get(urljoin(self.base_url, '/signin'))
            time.sleep(3)

            wait = WebDriverWait(self.driver, 15)

            print("查找邮箱输入框...")
            email_input = wait.until(
                EC.presence_of_element_located((By.ID, "email"))
            )
            email_input.clear()
            email_input.send_keys(self.email)
            print(f"✓ 邮箱已输入: {self.email}")

            time.sleep(1)

            print("点击'发送验证码'按钮...")
            send_code_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '发送验证码')]")
            send_code_btn.click()
            print("✓ 已点击发送验证码")

            time.sleep(2)

            print("\n" + "="*80)
            print("⚠ 需要验证码！")
            print("请检查你的邮箱收取验证码")
            print("="*80)

            code_input = wait.until(
                EC.presence_of_element_located((By.ID, "code"))
            )

            code = input("\n请输入邮箱收到的验证码: ")
            code_input.clear()
            code_input.send_keys(code)
            print("✓ 验证码已输入")

            print("点击'继续'按钮...")
            continue_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '继续')]")
            continue_btn.click()

            time.sleep(5)

            current_url = self.driver.current_url
            print(f"当前URL: {current_url}")

            if 'signin' not in current_url.lower():
                print("✓ 登录成功！")
                return True
            else:
                print("⚠ 登录状态不确定，但继续尝试...")
                return True

        except Exception as e:
            print(f"✗ 邮箱验证码登录失败: {e}")
            return False

    def login_with_password(self):
        """尝试密码登录"""
        print("\n尝试密码登录...")

        try:
            self.driver.get(urljoin(self.base_url, '/signin'))
            time.sleep(3)

            print("查找'密码登录'按钮...")
            password_login_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '密码登录')]")
            password_login_btn.click()
            time.sleep(2)

            wait = WebDriverWait(self.driver, 15)

            print("查找邮箱输入框...")
            email_input = wait.until(
                EC.presence_of_element_located((By.ID, "email"))
            )
            email_input.clear()
            email_input.send_keys(self.email)
            print(f"✓ 邮箱已输入: {self.email}")

            print("查找密码输入框...")
            password_input = self.driver.find_element(By.CSS_SELECTOR, "input[type='password']")
            password_input.clear()
            password_input.send_keys(self.password)
            print("✓ 密码已输入")

            print("点击'继续'按钮...")
            continue_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '继续')]")
            continue_btn.click()

            time.sleep(5)

            current_url = self.driver.current_url
            print(f"当前URL: {current_url}")

            if 'signin' not in current_url.lower():
                print("✓ 登录成功！")
                return True
            else:
                print("⚠ 密码登录可能失败")
                return False

        except Exception as e:
            print(f"✗ 密码登录失败: {e}")
            return False

    def login(self):
        """主登录方法"""
        if not self.setup_driver():
            return False

        if self.login_with_password():
            return True

        print("\n密码登录失败，尝试验证码登录...")
        return self.login_with_email_code()

    def navigate_to_articles(self):
        """导航到文章页面"""
        print("\n正在访问文章页面...")

        article_urls = [
            '/articles',
            '/dashboard',
            '/my',
            '/feed',
            '/my/articles'
        ]

        for url_suffix in article_urls:
            url = urljoin(self.base_url, url_suffix)
            print(f"\n访问: {url}")

            try:
                self.driver.get(url)
                time.sleep(3)

                print("滚动页面以加载内容...")
                for _ in range(3):
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(1)

                articles_count = self.extract_articles_from_page()
                if articles_count > 0:
                    print(f"✓ 在 {url} 找到 {articles_count} 篇文章")
                    return True

            except Exception as e:
                print(f"✗ 访问 {url} 失败: {e}")
                continue

        return False

    def extract_articles_from_page(self):
        """从当前页面提取文章"""
        articles_found = []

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
                        print(f"  发现文章: {text[:60]}...")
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

            try:
                title_elem = self.driver.find_element(By.CSS_SELECTOR, 'h1')
                title = title_elem.text.strip()
            except:
                pass

            try:
                content_elem = self.driver.find_element(By.CSS_SELECTOR, 'article')
                content = content_elem.text.strip()
            except:
                try:
                    content_elem = self.driver.find_element(By.TAG_NAME, 'body')
                    content = content_elem.text.strip()
                except:
                    pass

            return {
                'title': title,
                'url': url,
                'content': content[:2000] if content else '',
                'rating': None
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
        print("BestBlogs 登录爬虫（新版）")
        print("="*80)
        print(f"\n账号: {self.email}")
        print(f"密码: {'*' * len(self.password)}\n")

        self.create_output_directory()

        if not self.login():
            print("\n✗ 登录失败")
            if self.driver:
                self.driver.quit()
            return False

        if not self.navigate_to_articles():
            print("\n⚠ 无法获取文章列表")

        print(f"\n找到 {len(self.articles)} 篇文章\n")

        if not self.articles:
            print("⚠ 没有找到任何文章")
            print("\n可能原因:")
            print("1. 账号没有订阅任何内容")
            print("2. 需要先在网站上添加订阅源")
            print("3. 登录可能未成功")

            if self.driver:
                input("\n按回车键关闭浏览器...")
                self.driver.quit()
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

                self.save_article_to_file(full_content, i)
                saved_count += 1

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

        if self.driver:
            input("\n按回车键关闭浏览器...")
            self.driver.quit()

        return True

if __name__ == "__main__":
    email = "3038305994@qq.com"
    password = "793602678a"

    print(f"使用账号: {email}")
    print(f"密码: {'*' * len(password)}\n")

    scraper = BestBlogsNewLoginScraper(email, password)
    scraper.run()
