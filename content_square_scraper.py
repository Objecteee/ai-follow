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

class BestBlogsContentSquareScraper:
    def __init__(self, email, password):
        self.base_url = "https://www.bestblogs.dev"
        self.email = email
        self.password = password
        self.driver = None
        self.articles = []
        self.output_dir = "content_square_articles"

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
        if len(filename) > 60:
            filename = filename[:60]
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
                time.sleep(5)

        print("\n⚠ 等待超时，但继续尝试...")
        return True

    def navigate_to_content_square(self):
        """导航到内容广场"""
        print("\n正在访问内容广场...")

        content_square_url = '/explore?type=article'
        url = urljoin(self.base_url, content_square_url)
        print(f"\n访问: {url}")

        try:
            self.driver.get(url)
            time.sleep(5)

            for _ in range(10):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1.5)

            print("✓ 已访问内容广场（仅文章）")

        except Exception as e:
            print(f"✗ 访问失败: {e}")
            return False

        return True

    def extract_articles_from_content_square(self):
        """从内容广场提取文章"""
        print("\n正在提取文章...")

        articles_found = []
        all_links = self.driver.find_elements(By.TAG_NAME, 'a')

        for link in all_links:
            try:
                href = link.get_attribute('href')
                text = link.text.strip()

                if href and '/article/' in href:
                    if text and len(text) > 10:
                        full_url = href if href.startswith('http') else urljoin(self.base_url, href)

                        if full_url not in [a['url'] for a in articles_found]:
                            articles_found.append({
                                'title': text,
                                'url': full_url,
                                'rating': None
                            })
                            print(f"  发现文章: {text[:50]}...")

            except:
                continue

        self.articles = articles_found
        print(f"\n✓ 共找到 {len(articles_found)} 篇文章")
        return len(articles_found)

    def wait_for_article_content(self):
        """等待文章内容加载"""
        print("    等待内容加载...")

        time.sleep(5)

        try:
            body_elem = self.driver.find_element(By.TAG_NAME, 'body')
            body_text = body_elem.text.strip()

            if len(body_text) > 200:
                print(f"    ✓ 内容加载完成 ({len(body_text)} 字符)")
                return True

        except:
            pass

        time.sleep(3)
        return True

    def get_article_content(self, url, index):
        """获取单篇文章内容"""
        article_id = url.split('/')[-1].split('?')[0]
        print(f"  → 获取文章 {index}: {article_id}...")

        try:
            self.driver.get(url)
            time.sleep(3)

            self.wait_for_article_content()

            for _ in range(8):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)

            time.sleep(3)

            article_data = self.extract_article_data()
            return article_data

        except Exception as e:
            print(f"  ✗ 获取失败: {e}")
            return None

    def extract_article_data(self):
        """提取文章数据"""
        try:
            title = ''
            content = ''
            author = None
            source = None
            publish_date = None
            read_time = None
            ai_summary = None
            recommend_reason = None
            tags = []
            rating = 0

            try:
                title_elem = self.driver.find_element(By.CSS_SELECTOR, 'h1')
                title = title_elem.text.strip()
                print(f"    标题: {title[:40]}...")
            except:
                pass

            try:
                body_elem = self.driver.find_element(By.TAG_NAME, 'body')
                full_text = body_elem.text.strip()

                content = self.clean_article_content(full_text)

            except:
                pass

            try:
                author_elem = self.driver.find_element(By.CSS_SELECTOR, '[class*="author"], [class*="source"]')
                author = author_elem.text.strip()
            except:
                pass

            try:
                time_elem = self.driver.find_element(By.CSS_SELECTOR, 'time, [class*="date"], [class*="time"]')
                publish_date = time_elem.text.strip()
            except:
                pass

            try:
                read_time_elem = self.driver.find_element(By.XPATH, "//*[contains(text(), '分钟') or contains(text(), '字')]")
                read_time = read_time_elem.text.strip()
            except:
                pass

            try:
                summary_elem = self.driver.find_element(By.CSS_SELECTOR, '[class*="summary"], [class*="abstract"]')
                ai_summary = summary_elem.text.strip()
            except:
                pass

            try:
                reason_elem = self.driver.find_element(By.XPATH, "//*[contains(text(), '推荐理由')]")
                if reason_elem:
                    parent = reason_elem.find_element(By.XPATH, "./..")
                    recommend_reason = parent.text.strip()
            except:
                pass

            try:
                tag_elements = self.driver.find_elements(By.CSS_SELECTOR, '[class*="tag"], [class*="label"], [class*="topic"]')
                for tag_elem in tag_elements:
                    tag_text = tag_elem.text.strip()
                    if tag_text and 2 < len(tag_text) < 30:
                        if not any(skip in tag_text for skip in ['搜索', '切换', '展开', '收起', '查看']):
                            tags.append(tag_text)
                tags = list(set(tags))[:10]

                if not tags:
                    all_text = self.driver.find_element(By.TAG_NAME, 'body').text
                    lines = all_text.split('\n')
                    for line in lines:
                        line = line.strip()
                        if line and 2 < len(line) < 20:
                            if not any(skip in line for skip in ['·', '关注', '精选', '推荐', '查看原文', '分钟', '字)']):
                                if line not in ['⭐', '★', '⬆', '⬇', '•']:
                                    tags.append(line)
                                    break

                tags = list(set(tags))[:10]
                print(f"    标签: {tags if tags else '无'}")
            except:
                pass

            try:
                stars = self.driver.find_elements(By.CSS_SELECTOR, '[class*="star"], svg[class*="star"], span[class*="rating"]')
                rating_count = 0
                for star in stars:
                    star_html = star.get_attribute('innerHTML') or star.get_attribute('outerHTML') or ''
                    if 'fill' in star_html or 'star' in star_html.lower():
                        rating_count += 1

                if rating_count == 0:
                    rating_text = self.driver.find_element(By.TAG_NAME, 'body').text
                    if '⭐' in rating_text:
                        rating_count = rating_text.count('⭐')
                    elif '★' in rating_text:
                        rating_count = rating_text.count('★')

                rating = rating_count if rating_count > 0 else None
                print(f"    评分: {rating} ⭐" if rating else "    评分: 无")
            except:
                rating = None

            return {
                'title': title,
                'url': self.driver.current_url,
                'content': content[:10000] if content else '',
                'author': author,
                'source': source,
                'publish_date': publish_date,
                'read_time': read_time,
                'ai_summary': ai_summary,
                'recommend_reason': recommend_reason,
                'tags': tags,
                'rating': rating,
                'crawled_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }

        except Exception as e:
            print(f"    ✗ 提取数据失败: {e}")
            return None

    def clean_article_content(self, content):
        """清理文章内容"""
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
            '设置',
            '展开'
        ]

        for line in lines:
            line = line.strip()
            if not line or len(line) < 5:
                continue

            should_skip = False
            for pattern in skip_patterns:
                if pattern in line:
                    should_skip = True
                    break

            if not should_skip:
                cleaned_lines.append(line)

        return '\n'.join(cleaned_lines)

    def save_article_to_json(self, article_data, index):
        """保存文章到JSON文件"""
        if not article_data or not article_data.get('title'):
            return False

        title = self.sanitize_filename(article_data['title'])
        filename = f"{index:03d}_{title}.json"
        filepath = os.path.join(self.output_dir, filename)

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(article_data, f, ensure_ascii=False, indent=2)

            print(f"    ✓ 已保存: {filename}")
            return True

        except Exception as e:
            print(f"    ✗ 保存失败: {e}")
            return False

    def save_index_file(self):
        """保存索引文件"""
        index_file = os.path.join(self.output_dir, 'index.json')

        try:
            with open(index_file, 'w', encoding='utf-8') as f:
                index_data = {
                    'scrape_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'email': self.email,
                    'total_articles': len(self.articles),
                    'source': 'content_square',
                    'filter': 'articles_only',
                    'articles': [
                        {
                            'index': i + 1,
                            'title': article.get('title', ''),
                            'url': article.get('url', ''),
                            'rating': article.get('rating')
                        }
                        for i, article in enumerate(self.articles)
                    ]
                }
                json.dump(index_data, f, ensure_ascii=False, indent=2)

            print(f"\n✓ 索引文件已保存: {index_file}")
        except Exception as e:
            print(f"✗ 索引保存失败: {e}")

    def save_summary_file(self):
        """保存汇总文件"""
        summary_file = os.path.join(self.output_dir, 'summary.json')

        try:
            with open(summary_file, 'w', encoding='utf-8') as f:
                summary_data = {
                    'scrape_info': {
                        'scrape_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'email': self.email,
                        'source': 'content_square',
                        'content_type': 'articles_only',
                        'filter_out': ['videos', 'blogs']
                    },
                    'statistics': {
                        'total_articles': len(self.articles),
                        'articles_with_content': len([a for a in self.articles if a.get('content')])
                    },
                    'articles': self.articles
                }
                json.dump(summary_data, f, ensure_ascii=False, indent=2)

            print(f"✓ 汇总文件已保存: {summary_file}")
        except Exception as e:
            print(f"✗ 汇总保存失败: {e}")

    def run(self):
        """主运行方法"""
        print("="*80)
        print("BestBlogs 内容广场文章爬虫")
        print("="*80)
        print(f"\n账号: {self.email}")
        print(f"目标: 内容广场 - 仅文章（过滤视频和博客）")
        print(f"输出格式: 标准JSON\n")

        self.create_output_directory()

        if not self.setup_driver():
            return False

        print("\n正在打开登录页面...")
        self.driver.get(urljoin(self.base_url, '/signin'))

        if self.wait_for_manual_login():
            if self.navigate_to_content_square():
                count = self.extract_articles_from_content_square()

                if count > 0:
                    print("\n开始爬取文章内容...")
                    saved_count = 0

                    for i, article_info in enumerate(self.articles, 1):
                        article_data = self.get_article_content(article_info.get('url', ''), i)

                        if article_data:
                            if self.save_article_to_json(article_data, i):
                                saved_count += 1

                            self.articles[i-1]['content'] = article_data.get('content', '')[:100]

                        time.sleep(2)

                    self.save_index_file()
                    self.save_summary_file()

                    print(f"\n{'='*80}")
                    print(f"✓ 爬取完成！")
                    print(f"{'='*80}")
                    print(f"文章总数: {len(self.articles)}")
                    print(f"成功保存: {saved_count} 篇")
                    print(f"保存位置: {os.path.abspath(self.output_dir)}")
                    print(f"文件格式: JSON")
                    print(f"{'='*80}\n")

        print("按回车键关闭浏览器...")
        input()
        self.driver.quit()

        return True

if __name__ == "__main__":
    email = "3038305994@qq.com"
    password = "793602678a"

    print(f"使用账号: {email}")
    print(f"使用浏览器: Microsoft Edge")
    print(f"爬取目标: 内容广场文章\n")

    scraper = BestBlogsContentSquareScraper(email, password)
    scraper.run()
