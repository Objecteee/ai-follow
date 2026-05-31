import requests
from bs4 import BeautifulSoup
import json
import time
import re
from urllib.parse import urljoin, quote
from datetime import datetime
import os

class BestBlogsLoginScraper:
    def __init__(self, email, password):
        self.base_url = "https://www.bestblogs.dev"
        self.session = requests.Session()
        self.email = email
        self.password = password
        self.articles = []
        self.output_dir = "articles_logged_in"
        self.logged_in = False

        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })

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

    def get_login_page(self):
        """获取登录页面"""
        login_url = urljoin(self.base_url, '/signin')
        print(f"访问登录页面: {login_url}")

        try:
            response = self.session.get(login_url, timeout=30)
            return response.text
        except Exception as e:
            print(f"获取登录页面失败: {e}")
            return None

    def extract_csrf_token(self, html):
        """从页面提取CSRF token"""
        soup = BeautifulSoup(html, 'html.parser')

        csrf_input = soup.find('input', {'name': re.compile(r'csrf|_token', re.I)})
        if csrf_input:
            return csrf_input.get('value')

        script_tags = soup.find_all('script')
        for script in script_tags:
            if script.string:
                csrf_match = re.search(r'csrf[_\w]*["\']?\s*[:=]\s*["\']([^"\']+)["\']', script.string, re.I)
                if csrf_match:
                    return csrf_match.group(1)

                token_match = re.search(r'_token["\']?\s*[:=]\s*["\']([^"\']+)["\']', script.string)
                if token_match:
                    return token_match.group(1)

        return None

    def try_login(self):
        """尝试多种登录方式"""
        print("\n正在尝试登录...")

        login_url = urljoin(self.base_url, '/api/auth/login')
        print(f"登录接口: {login_url}")

        login_data = {
            'email': self.email,
            'password': self.password,
            'remember': 'on'
        }

        try:
            print("方式1: API登录...")
            response = self.session.post(
                login_url,
                json=login_data,
                timeout=30,
                allow_redirects=True
            )

            if response.status_code == 200:
                data = response.json()
                if data.get('success') or data.get('user') or data.get('token'):
                    print("✓ API登录成功！")
                    self.logged_in = True
                    return True
        except Exception as e:
            print(f"API登录失败: {e}")

        try:
            print("\n方式2: 表单登录...")
            login_url_form = urljoin(self.base_url, '/signin')
            response = self.session.get(login_url_form, timeout=30)

            csrf_token = self.extract_csrf_token(response.text)

            login_data = {
                'email': self.email,
                'password': self.password,
                '_token': csrf_token,
                'remember': 'on'
            }

            response = self.session.post(
                login_url_form,
                data=login_data,
                timeout=30,
                allow_redirects=True
            )

            if response.status_code == 200:
                text = response.text.lower()
                if 'logout' in text or 'sign out' in text or 'signout' in text:
                    print("✓ 表单登录成功！")
                    self.logged_in = True
                    return True

        except Exception as e:
            print(f"表单登录失败: {e}")

        try:
            print("\n方式3: OAuth/SSO登录...")
            oauth_url = urljoin(self.base_url, '/auth/google')
            response = self.session.get(oauth_url, timeout=30)
            if response.status_code in [200, 302]:
                print("OAuth登录响应已获取")

        except Exception as e:
            print(f"OAuth登录失败: {e}")

        return False

    def get_user_dashboard(self):
        """获取用户仪表盘页面"""
        if not self.logged_in:
            print("未登录，无法访问仪表盘")
            return None

        dashboard_urls = [
            '/dashboard',
            '/home',
            '/my',
            '/feed',
            '/articles'
        ]

        for url_suffix in dashboard_urls:
            url = urljoin(self.base_url, url_suffix)
            print(f"尝试访问: {url}")

            try:
                response = self.session.get(url, timeout=30)
                if response.status_code == 200:
                    print(f"✓ 成功访问: {url}")
                    return response.text
            except Exception as e:
                print(f"访问 {url} 失败: {e}")
                continue

        return None

    def extract_user_articles(self, html):
        """从用户页面提取文章"""
        if not html:
            return []

        articles = []
        soup = BeautifulSoup(html, 'html.parser')

        json_data = self.extract_json_from_page(html)
        if json_data:
            articles.extend(json_data)

        article_links = soup.find_all('a', href=re.compile(r'/article/|/post/'))
        for link in article_links:
            href = link.get('href', '')
            title = link.get_text(strip=True)

            if title and len(title) > 5:
                full_url = urljoin(self.base_url, href)
                rating = self.extract_rating_from_element(link)

                articles.append({
                    'title': title,
                    'url': full_url,
                    'rating': rating
                })

        unique_articles = []
        seen_urls = set()
        for article in articles:
            if article['url'] not in seen_urls:
                seen_urls.add(article['url'])
                unique_articles.append(article)

        return unique_articles

    def extract_json_from_page(self, html):
        """从页面提取JSON数据"""
        articles = []

        patterns = [
            r'window\.__\w+__\s*=\s*(\{.*?\});',
            r'window\.__INITIAL_STATE__\s*=\s*(\{.*?\});',
            r'"articles"\s*:\s*(\[.*?\])',
            r'"posts"\s*:\s*(\[.*?\])',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, html, re.DOTALL)
            for match in matches:
                try:
                    if match.startswith('{'):
                        data = json.loads(match)
                    elif match.startswith('['):
                        data = json.loads(match)
                    else:
                        continue

                    articles.extend(self.parse_json_data(data))
                except (json.JSONDecodeError, KeyError):
                    continue

        return articles

    def parse_json_data(self, data, depth=0):
        """递归解析JSON数据"""
        articles = []
        if depth > 10:
            return articles

        if isinstance(data, dict):
            if 'title' in data and ('url' in data or 'link' in data):
                url = data.get('url') or data.get('link') or ''
                title = data.get('title', '')

                if title and len(str(title)) > 5:
                    articles.append({
                        'title': str(title),
                        'url': url if url.startswith('http') else urljoin(self.base_url, url),
                        'rating': data.get('rating') or data.get('score') or data.get('points'),
                        'content': data.get('content') or data.get('description')
                    })

            for value in data.values():
                if isinstance(value, (dict, list)):
                    articles.extend(self.parse_json_data(value, depth + 1))

        elif isinstance(data, list):
            for item in data:
                articles.extend(self.parse_json_data(item, depth + 1))

        return articles

    def extract_rating_from_element(self, element):
        """从元素提取评分"""
        rating_elem = element.find(class_=re.compile(r'rating|score|point'))
        if rating_elem:
            rating_text = rating_elem.get_text(strip=True)
            rating_match = re.search(r'(\d+\.?\d*)', rating_text)
            if rating_match:
                return float(rating_match.group(1))
        return None

    def get_article_content(self, url):
        """获取单篇文章内容"""
        print(f"  → 正在获取: {url[:80]}...")

        try:
            response = self.session.get(url, timeout=30)
            if response.status_code != 200:
                return None

            soup = BeautifulSoup(response.text, 'html.parser')

            article_data = {
                'title': '',
                'url': url,
                'content': '',
                'rating': None,
                'published_date': None,
                'author': None,
                'source': None
            }

            title_elem = soup.find('h1')
            if not title_elem:
                title_elem = soup.find(class_=re.compile(r'title|headline'))
            if title_elem:
                article_data['title'] = title_elem.get_text(strip=True)

            content_elem = soup.find('article')
            if not content_elem:
                content_elem = soup.find(class_=re.compile(r'content|post|body'))
            if content_elem:
                article_data['content'] = content_elem.get_text(strip=True)
            else:
                meta_desc = soup.find('meta', attrs={'name': 'description'})
                if meta_desc:
                    article_data['content'] = meta_desc.get('content', '')

            rating_elem = soup.find(class_=re.compile(r'rating|score'))
            if rating_elem:
                rating_text = rating_elem.get_text(strip=True)
                rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                if rating_match:
                    article_data['rating'] = float(rating_match.group(1))

            author_elem = soup.find(class_=re.compile(r'author'))
            if author_elem:
                article_data['author'] = author_elem.get_text(strip=True)

            return article_data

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
                f.write(f"作者: {article_data.get('author', 'N/A')}\n")
                f.write(f"发布时间: {article_data.get('published_date', 'N/A')}\n")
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
            print(f"  ✗ JSON保存失败: {e}")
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
                f.write(f"**作者**: {article_data.get('author', 'N/A')}\n\n")
                f.write(f"**发布时间**: {article_data.get('published_date', 'N/A')}\n\n")
                f.write(f"**爬取时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write(f"---\n\n")
                f.write(f"## 内容\n\n")
                f.write(article_data.get('content', '内容获取失败'))

            print(f"  ✓ Markdown已保存: {filename}")
            return True
        except Exception as e:
            print(f"  ✗ Markdown保存失败: {e}")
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
        print("BestBlogs 登录爬虫")
        print("="*80)
        print(f"\n账号: {self.email}")
        print(f"密码: {'*' * len(self.password)}\n")

        self.create_output_directory()

        print("步骤1: 登录...")
        if not self.try_login():
            print("\n✗ 登录失败！请检查账号密码是否正确")
            print("或者网站登录方式可能有变化")
            return False

        print("\n步骤2: 获取文章列表...")
        html = self.get_user_dashboard()

        if html:
            self.articles = self.extract_user_articles(html)
            print(f"✓ 找到 {len(self.articles)} 篇文章")
        else:
            print("✗ 无法获取文章列表")
            self.articles = []

        if not self.articles:
            print("\n⚠ 未找到文章，可能需要更多页面")
            print("尝试访问更多页面...")

            more_pages = ['/articles?time=7d', '/articles?time=30d', '/my/articles']
            for page in more_pages:
                url = urljoin(self.base_url, page)
                print(f"\n访问: {url}")
                try:
                    response = self.session.get(url, timeout=30)
                    if response.status_code == 200:
                        articles = self.extract_user_articles(response.text)
                        if articles:
                            self.articles.extend(articles)
                            print(f"  ✓ 在 {page} 找到 {len(articles)} 篇文章")
                except Exception as e:
                    print(f"  ✗ 访问失败: {e}")

            unique_urls = set()
            unique_articles = []
            for article in self.articles:
                if article['url'] not in unique_urls:
                    unique_urls.add(article['url'])
                    unique_articles.append(article)
            self.articles = unique_articles

        print(f"\n步骤3: 爬取文章内容...")
        print(f"总计 {len(self.articles)} 篇文章需要处理\n")

        if not self.articles:
            print("⚠ 没有找到任何文章")
            print("\n可能原因:")
            print("1. 账号没有订阅任何内容")
            print("2. 需要先在网站上添加订阅源")
            print("3. 登录已过期")
            return False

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
                    'content': '内容获取失败，请访问原链接查看',
                    'author': None,
                    'source': None
                }
                self.save_article_to_file(placeholder, i)
                self.save_article_to_md(placeholder, i)

            time.sleep(1.5)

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

if __name__ == "__main__":
    email = "3038305994@qq.com"
    password = "793602678a"

    print(f"使用账号: {email}")
    print(f"密码: {'*' * len(password)}\n")

    scraper = BestBlogsLoginScraper(email, password)
    success = scraper.run()

    if not success:
        print("\n" + "="*80)
        print("登录失败，可能需要手动处理")
        print("建议:")
        print("1. 检查账号密码是否正确")
        print("2. 手动登录网站查看是否有验证码")
        print("3. 查看网站是否有API文档")
        print("="*80)
