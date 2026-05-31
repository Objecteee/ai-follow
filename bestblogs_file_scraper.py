import requests
from bs4 import BeautifulSoup
import json
import time
import re
from urllib.parse import urljoin, quote
from datetime import datetime
import os

class BestBlogsFileScraper:
    def __init__(self):
        self.base_url = "https://www.bestblogs.dev"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })
        self.articles = []
        self.output_dir = "articles_output"

    def create_output_directory(self):
        """创建输出目录"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            print(f"创建输出目录: {self.output_dir}")

    def sanitize_filename(self, filename):
        """清理文件名，移除非法字符"""
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        filename = filename.strip()
        if len(filename) > 100:
            filename = filename[:100]
        return filename if filename else 'untitled'

    def fetch_page(self, url, timeout=30):
        """获取页面内容"""
        try:
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None

    def extract_articles_from_html(self, html_content):
        """从HTML中提取文章信息"""
        if not html_content:
            return []

        soup = BeautifulSoup(html_content, 'html.parser')
        articles = []

        json_data = self.extract_json_data(html_content)
        if json_data:
            articles.extend(json_data)

        links = soup.find_all('a', href=True)
        for link in links:
            href = link.get('href', '')
            title = link.get_text(strip=True)

            if '/article/' in href or '/post/' in href:
                full_url = urljoin(self.base_url, href)
                if title and len(title) > 5 and full_url not in [a['url'] for a in articles]:
                    articles.append({
                        'title': title,
                        'url': full_url,
                        'rating': None
                    })

        return articles

    def extract_json_data(self, html_content):
        """从HTML中提取JSON数据"""
        articles = []

        patterns = [
            r'window\.__\w+__\s*=\s*(\{.*?\});',
            r'window\.__INITIAL_STATE__\s*=\s*(\{.*?\});',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, html_content, re.DOTALL)
            for match in matches:
                try:
                    data = json.loads(match)
                    articles.extend(self.parse_json_recursive(data))
                except json.JSONDecodeError:
                    continue

        return articles

    def parse_json_recursive(self, data, depth=0):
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
                        'content': data.get('content') or data.get('description') or data.get('excerpt')
                    })

            for value in data.values():
                if isinstance(value, (dict, list)):
                    articles.extend(self.parse_json_recursive(value, depth + 1))

        elif isinstance(data, list):
            for item in data:
                articles.extend(self.parse_json_recursive(item, depth + 1))

        return articles

    def get_article_content(self, url):
        """获取单篇文章的完整内容"""
        print(f"  正在获取: {url}")
        html = self.fetch_page(url)

        if not html:
            return None

        soup = BeautifulSoup(html, 'html.parser')

        article_data = {
            'title': '',
            'url': url,
            'content': '',
            'rating': None,
            'published_date': None,
            'author': None,
            'source': None
        }

        title_elem = soup.find('h1') or soup.find(class_=re.compile(r'title|headline'))
        if title_elem:
            article_data['title'] = title_elem.get_text(strip=True)

        content_elem = soup.find('article') or soup.find(class_=re.compile(r'content|post|article'))
        if content_elem:
            article_data['content'] = content_elem.get_text(strip=True)
        else:
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc:
                article_data['content'] = meta_desc.get('content', '')

        rating_elem = soup.find(class_=re.compile(r'rating|score|point'))
        if rating_elem:
            rating_text = rating_elem.get_text(strip=True)
            rating_match = re.search(r'(\d+\.?\d*)', rating_text)
            if rating_match:
                article_data['rating'] = float(rating_match.group(1))

        author_elem = soup.find(class_=re.compile(r'author')) or soup.find('meta', attrs={'name': 'author'})
        if author_elem:
            article_data['author'] = author_elem.get('content', author_elem.get_text(strip=True))

        return article_data

    def save_article_to_file(self, article_data, index):
        """将单篇文章保存到文件"""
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
                f.write(f"来源: {article_data.get('source', 'N/A')}\n")
                f.write(f"爬取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"\n{'='*80}\n")
                f.write(f"内容:\n")
                f.write(f"{'='*80}\n\n")
                f.write(article_data.get('content', '内容获取失败'))

            print(f"  ✓ 保存成功: {filename}")
            return True

        except Exception as e:
            print(f"  ✗ 保存失败: {e}")
            return False

    def save_article_to_json(self, article_data, index):
        """将单篇文章保存为JSON格式"""
        if not article_data or not article_data.get('title'):
            return False

        title = self.sanitize_filename(article_data['title'])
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
        """将单篇文章保存为Markdown格式"""
        if not article_data or not article_data.get('title'):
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
                f.write(f"**来源**: {article_data.get('source', 'N/A')}\n\n")
                f.write(f"**爬取时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write(f"---\n\n")
                f.write(f"## 内容\n\n")
                f.write(article_data.get('content', '内容获取失败'))

            print(f"  ✓ Markdown保存成功: {filename}")
            return True
        except Exception as e:
            print(f"  ✗ Markdown保存失败: {e}")
            return False

    def save_index_file(self):
        """保存文章索引文件"""
        index_file = os.path.join(self.output_dir, 'index.txt')

        with open(index_file, 'w', encoding='utf-8') as f:
            f.write(f"BestBlogs 文章索引\n")
            f.write(f"爬取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"文章总数: {len(self.articles)}\n")
            f.write(f"\n{'='*80}\n\n")

            for i, article in enumerate(self.articles, 1):
                f.write(f"[{i}] {article.get('title', 'N/A')}\n")
                f.write(f"    链接: {article.get('url', 'N/A')}\n")
                f.write(f"    评分: {article.get('rating', 'N/A')}\n")
                f.write(f"    文件: {i:03d}_{self.sanitize_filename(article.get('title', 'untitled'))}.txt\n")
                f.write(f"\n")

        print(f"\n✓ 索引文件已保存: {index_file}")

    def run(self):
        """主运行方法"""
        print("="*80)
        print("BestBlogs 多文件爬虫")
        print("="*80)

        self.create_output_directory()

        print("\n正在获取文章列表...")
        html = self.fetch_page(self.base_url)

        if html:
            self.articles = self.extract_articles_from_html(html)

        if not self.articles:
            print("未能获取到文章列表，尝试其他页面...")
            alternative_urls = [
                "/articles",
                "/en/articles",
                "/blog"
            ]

            for url_suffix in alternative_urls:
                url = urljoin(self.base_url, url_suffix)
                print(f"\n尝试: {url}")
                html = self.fetch_page(url)
                if html:
                    articles = self.extract_articles_from_html(html)
                    if articles:
                        self.articles = articles
                        break

        print(f"\n找到 {len(self.articles)} 篇文章\n")

        if not self.articles:
            print("未找到任何文章，请检查网站是否需要登录或结构是否有变化")
            return

        saved_count = 0

        for i, article_info in enumerate(self.articles, 1):
            print(f"\n[{i}/{len(self.articles)}] 正在处理: {article_info.get('title', 'Unknown')[:50]}...")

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
                    'content': '内容未能获取，可能需要登录或链接已失效',
                    'author': None,
                    'source': None
                }
                self.save_article_to_file(placeholder, i)
                self.save_article_to_md(placeholder, i)

            time.sleep(1)

        self.save_index_file()

        print(f"\n{'='*80}")
        print(f"爬取完成！")
        print(f"总计: {len(self.articles)} 篇文章")
        print(f"成功保存: {saved_count} 篇")
        print(f"保存位置: {os.path.abspath(self.output_dir)}")
        print(f"{'='*80}\n")

if __name__ == "__main__":
    scraper = BestBlogsFileScraper()
    scraper.run()
