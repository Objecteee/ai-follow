# BestBlogs 爬虫使用说明

## 文件说明

1. **bestblogs_scraper.py** - 基础版爬虫（使用 requests）
2. **bestblogs_selenium_scraper.py** - 高级版爬虫（使用 Selenium，支持 JavaScript 渲染）
3. **requirements.txt** - Python 依赖包列表

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 方法 1：基础版爬虫（推荐先尝试）

```bash
python bestblogs_scraper.py
```

特点：
- 轻量级，速度快
- 适用于静态页面
- 自动尝试多种数据提取方式

### 方法 2：Selenium 爬虫（用于动态内容）

```bash
python bestblogs_selenium_scraper.py
```

特点：
- 支持 JavaScript 渲染的页面
- 自动滚动页面加载更多内容
- 需要安装 Chrome 浏览器

## 输出文件

运行后会生成以下文件：
- `articles.json` - JSON 格式的文章数据
- `articles.csv` - CSV 格式的文章数据

## 爬取的数据字段

- **rank**: 文章排名
- **title**: 文章标题
- **url**: 文章链接
- **rating**: 文章评分
- **content**: 文章内容摘要

## 注意事项

1. 确保网络连接正常
2. 如果网站结构变化，可能需要调整选择器
3. Selenium 版本需要 Chrome 浏览器支持
4. 爬取时注意遵守网站的 robots.txt 规则
5. 建议设置适当的延迟避免频繁请求
