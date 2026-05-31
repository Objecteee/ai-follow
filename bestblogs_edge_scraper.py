import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.microsoft import EdgeChromiumDriverManager
import json
import re
from urllib.parse import urljoin
from datetime import datetime
import os

class BestBlogsEdgeScraper:
    def __init__(self, email, password):
        self.base_url = "https://www.bestblogs.dev"
        self.email = email
        self.password = password
        self.driver = None
        self.articles = []
        self.output_dir = "articles_logged_in"

    def setup_driver(self):
        """设置Edge驱动"""
        edge_options = Options()
        edge_options.add_argument('--start-maximized')
        edge_options.add_argument('--no-sandbox')
        edge_options.add_argument('--disable-dev-shm-usage')
        edge_options.add_argument('--disable-gpu')
        edge_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0')

        try:
            service = Service(EdgeChromiumDriverManager().install())
            self.driver = webdriver.Edge(service=service, options=edge_options)
            self.driver.set_page_load_timeout(60)
            print("✓ Edge驱动初始化成功")
            return True
        except Exception as e:
            print(f"✗ Edge驱动初始化失败: {e}")
            print("请确保已安装 Microsoft Edge 浏览器")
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

    def wait_for_manual_login(self):
        """等待手动登录"""
        print("\n" + "="*80)
        print("请手动完成登录过程！")
        print("="*80)
        print(f"\n1. 在Edge浏览器窗口中登录: {self.base_url}/signin")
        print("2. 使用 Google 或 GitHub 账号登录")
        print("3. 登录完成后，确保浏览器不要关闭！")
        print("\n等待检测登录状态...")

        max_wait = 180
        waited = 0

        while waited < max_wait:
            time.sleep(5)
            waited += 5

            try:
                current_url = self.driver.current_url
                page_source = self.driver.page_source

                if 'bestblogs.dev' in current_url and 'signin' not in current_url.lower():
                    if any(keyword in page_source for keyword in ['article', 'post', '内容', '文章']):
                        print(f"\n✓ 检测到登录成功！")
                        time.sleep(3)
                        return True

                print(f"  已等待 {waited} 秒，检测中...", end='\r')

            except Exception as e:
                print(f"\n⚠ 检测到浏览器状态异常: {e}")
                print("请确保浏览器窗口已打开并完成登录")
                time.sleep(5)

        print("\n⚠ 等待超时，但继续尝试...")
        return True

    def navigate_and_collect_articles(self):
        """导航并收集文章"""
        print("\n正在访问文章页面...")

        urls_to_try = [
            '/articles',
            '/my',
            '/dashboard',
            '/feed',
            '/explore?type=article'
        ]

        all_articles = []

        for url_suffix in urls_to_try:
            url = urljoin(self.base_url, url_suffix)
            print(f"\n访问: {url}")

            try:
                self.driver.get(url)
                time.sleep(5)

                for _ in range(10):
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(1.5)

                articles = self.extract_articles_from_page()
                if articles:
                    print(f"  ✓ 找到 {len(articles)} 篇文章")
                    all_articles.extend(articles)

            except Exception as e:
                print(f"  ✗ 访问失败: {e}")
                continue

        unique_articles = []
        seen_urls = set()
        for article in all_articles:
            if article['url'] not in seen_urls:
                seen_urls.add(article['url'])
                unique_articles.append(article)

        self.articles = unique_articles
        return len(unique_articles)

    def extract_articles_from_page(self):
        """从当前页面提取文章"""
        articles_found = []

        all_links = self.driver.find_elements(By.TAG_NAME, 'a')
        for link in all_links:
            try:
                href = link.get_attribute('href')
                text = link.text.strip()

                if href and ('/article/' in href or '/post/' in href):
                    if text and len(text) > 10:
                        full_url = href if href.startswith('http') else urljoin(self.base_url, href)
                        articles_found.append({
                            'title': text,
                            'url': full_url,
                            'rating': None
                        })
            except:
                continue

        return articles_found

    def wait_for_article_content(self, timeout=15):
        """等待文章内容加载"""
        print("    等待内容加载...")
        
        selectors_to_try = [
            (By.CSS_SELECTOR, 'article'),
            (By.CSS_SELECTOR, '[class*="content"]'),
            (By.CSS_SELECTOR, 'main'),
            (By.TAG_NAME, 'body')
        ]

        for selector in selectors_to_try:
            try:
                element = WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located(selector)
                )
                
                body_text = element.text.strip()
                
                if len(body_text) > 200:
                    print(f"    ✓ 内容加载完成 ({len(body_text)} 字符)")
                    return True
                    
            except:
                continue

        time.sleep(5)
        return True

    def get_article_content(self, url):
        """获取单篇文章内容"""
        article_id = url.split('/')[-1].split('?')[0][:20]
        print(f"  → 获取: {article_id}...")

        try:
            self.driver.get(url)
            time.sleep(3)

            self.wait_for_article_content()

            for _ in range(8):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)

            title = ''
            content = ''

            try:
                title_elem = self.driver.find_element(By.CSS_SELECTOR, 'h1')
                title = title_elem.text.strip()
                print(f"    标题: {title[:40]}...")
            except:
                pass

            time.sleep(3)

            try:
                content_elem = self.driver.find_element(By.CSS_SELECTOR, 'article')
                content = content_elem.text.strip()
            except:
                try:
                    main_elem = self.driver.find_element(By.TAG_NAME, 'main')
                    content = main_elem.text.strip()
                except:
                    try:
                        body_elem = self.driver.find_element(By.TAG_NAME, 'body')
                        content = body_elem.text.strip()
                    except:
                        pass

            if len(content) < 100:
                print(f"    ⚠ 内容过少，重新获取...")
                time.sleep(5)
                try:
                    body_elem = self.driver.find_element(By.TAG_NAME, 'body')
                    content = body_elem.text.strip()
                except:
                    pass

            content = self.clean_content(content)

            print(f"    ✓ 内容长度: {len(content)} 字符")

            return {
                'title': title,
                'url': url,
                'content': content[:8000] if content else '',
                'rating': None
            }

        except Exception as e:
            print(f"  ✗ 失败: {e}")
            return None

    def clean_content(self, content):
        """清理内容，去除无关部分"""
        if not content:
            return ''

        lines = content.split('\n')
        cleaned_lines = []
        skip_patterns = [
            'BestBlogs',
            '搜索',
            'Ctrl+K',
            '切换语言',
            '切换主题',
            '初始配置',
            '挑选公共源',
            '导入已有订阅源',
            '下一步',
            '跳转到主要内容',
            '我的早报',
            '每日回顾',
            '请选择你信赖的订阅源',
            '从下列分类中至少选',
            '我的关注',
            '订阅源',
            '设置'
        ]

        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            should_skip = False
            for pattern in skip_patterns:
                if pattern in line:
                    should_skip = True
                    break
            
            if not should_skip and len(line) > 5:
                cleaned_lines.append(line)

        return '\n'.join(cleaned_lines)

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

            print(f"  ✓ 已保存: {filename[:50]}...")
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
        print("BestBlogs 爬虫（Edge浏览器版）")
        print("="*80)
        print(f"\n账号: {self.email}\n")

        self.create_output_directory()

        if not self.setup_driver():
            return False

        print("\n正在打开登录页面...")
        self.driver.get(urljoin(self.base_url, '/signin'))

        if self.wait_for_manual_login():
            count = self.navigate_and_collect_articles()
            print(f"\n总共找到 {count} 篇文章\n")

            if count > 0:
                print("开始爬取文章内容（Edge版，等待更长时间）...")
                saved_count = 0

                for i, article_info in enumerate(self.articles, 1):
                    print(f"\n[{i}/{len(self.articles)}]")
                    full_content = self.get_article_content(article_info.get('url', ''))

                    if full_content:
                        if not full_content.get('title') and article_info.get('title'):
                            full_content['title'] = article_info['title']
                        if not full_content.get('url') and article_info.get('url'):
                            full_content['url'] = article_info['url']

                        self.save_article_to_file(full_content, i)
                        saved_count += 1

                    time.sleep(2)

                self.save_index_file()
                self.save_summary_json()

                print(f"\n{'='*80}")
                print(f"✓ 爬取完成！")
                print(f"{'='*80}")
                print(f"文章总数: {len(self.articles)}")
                print(f"成功保存: {saved_count} 篇")
                print(f"保存位置: {os.path.abspath(self.output_dir)}")
                print(f"{'='*80}\n")

        print("按回车键关闭浏览器...")
        input()
        self.driver.quit()

        return True

if __name__ == "__main__":
    email = "3038305994@qq.com"
    password = "793602678a"

    print(f"使用账号: {email}")
    print(f"使用浏览器: Microsoft Edge\n")

    scraper = BestBlogsEdgeScraper(email, password)
    scraper.run()
