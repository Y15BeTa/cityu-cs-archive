# CS5481 Assignment 1 - Q1
# Collect the first 50 books from https://books.toscrape.com/
#
# Environment : Python 3.12.8
# Packages    : requests 2.34.2, beautifulsoup4 4.15.0, lxml 6.1.3
# Reproduce   : python q1_scraper.py    (run from this folder, takes about 1-2 minutes)
# Outputs     : data/books.csv, logs/request_log.csv, html_samples/*.html

import csv
import re
import time
from datetime import datetime, timezone

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_URL = "https://books.toscrape.com/"

# 每次请求都记一条，最后写成 request log
REQUEST_LOG = []


def fetch(url, max_retries=3):
    """统一发请求并记录日志；失败时有界重试，仍失败则抛出。"""
    for attempt in range(1, max_retries + 1):
        try:
            r = requests.get(url, timeout=15)
            REQUEST_LOG.append({
                "url": url,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "status": r.status_code,
                "error": "",
            })
            return r
        except Exception as e:
            REQUEST_LOG.append({
                "url": url,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "status": "",
                "error": f"attempt {attempt}/{max_retries}: {type(e).__name__}: {e}",
            })
            if attempt == max_retries:
                raise
            time.sleep(2 * attempt)   # 失败后等一会儿再试，避免连续冲击


def get_books_from_listing(page_url):
    """抓一个列表页，返回 [(书名, 详情页绝对链接), ...] 和解析好的 soup。"""
    books = []
    r = fetch(page_url)
    soup = BeautifulSoup(r.text, "lxml")
    for a in soup.select("h3 a"):
        title = a.get_text()
        href = a.get("href")
        books.append((title, urljoin(page_url, href)))
    return books, soup


def get_book_detail(detail_url):
    """抓一个详情页，返回 8 个字段的字典。"""
    r = fetch(detail_url)
    soup = BeautifulSoup(r.text, "lxml")

    title = soup.select_one("h1").get_text()
    upc = soup.select_one("table tr td").get_text()

    # 价格形如 "£51.77"，去掉货币符号和乱码字符
    price_text = soup.select_one("p.price_color").get_text()
    price_gbp = float(price_text.replace("Â", "").replace("£", ""))

    # 评分是 class 里的英文单词，如 "Three"
    star = soup.select_one("p.star-rating")
    rating = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}[star["class"][1]]

    # 库存形如 "In stock (22 available)"，取其中的数字
    stock_text = soup.select_one("p.instock.availability").get_text()
    stock_count = int(re.search(r"\d+", stock_text).group())

    # 分类在面包屑导航的第三个链接（Home > Books > Poetry）
    category = soup.select("ul.breadcrumb li a")[2].get_text()

    return {
        "upc": upc,
        "title": title,
        "category": category,
        "price_gbp": price_gbp,
        "rating": rating,
        "stock_count": stock_count,
        "source_url": detail_url,
        "collected_at": datetime.now(timezone.utc).isoformat(),
    }


def get_next_page_url(page_url, soup):
    """返回下一页的绝对链接；没有下一页时返回 None。"""
    nxt = soup.select_one("li.next a")
    if nxt is None:
        return None
    return urljoin(page_url, nxt.get("href"))


def main():
    # 1) 顺着 next 链接翻页，凑够 50 本书的链接
    all_books = []
    page_url = BASE_URL
    while len(all_books) < 50 and page_url is not None:
        books, soup = get_books_from_listing(page_url)
        all_books.extend(books)
        print(f"已收集 {len(all_books)} 本")
        time.sleep(1)
        page_url = get_next_page_url(page_url, soup)
    all_books = all_books[:50]
    print(f"列表页收集完成，共 {len(all_books)} 本")

    # 2) 逐本抓详情页
    records = []
    for i, (title, url) in enumerate(all_books, 1):
        try:
            rec = get_book_detail(url)
            records.append(rec)
            print(f"[{i}/50] {rec['title']}")
        except Exception as e:
            print(f"[{i}/50] 失败 {url} -> {type(e).__name__}: {e}")
        time.sleep(1)

    # 3) 按 upc 去重，保留第一次出现的
    seen = set()
    unique = []
    for rec in records:
        if rec["upc"] not in seen:
            seen.add(rec["upc"])
            unique.append(rec)
    print(f"去重后 {len(unique)} 条")

    # 4) 校验记录数和类型/范围
    problems = []
    if len(unique) != 50:
        problems.append(f"记录数不是 50，实际 {len(unique)}")
    for rec in unique:
        if not (1 <= rec["rating"] <= 5):
            problems.append(f"{rec['upc']}: rating 非法 = {rec['rating']}")
        if rec["stock_count"] < 0:
            problems.append(f"{rec['upc']}: stock 为负 = {rec['stock_count']}")
        if not isinstance(rec["price_gbp"], (int, float)):
            problems.append(f"{rec['upc']}: price 不是数字 = {rec['price_gbp']}")
    if problems:
        print("\n发现以下问题：")
        for p in problems:
            print("  -", p)
    else:
        print("\n校验通过：50 条唯一记录，类型和范围都正常")

    # 5) 存数据为 UTF-8 CSV
    fieldnames = ["upc", "title", "category", "price_gbp", "rating",
                  "stock_count", "source_url", "collected_at"]
    with open("data/books.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(unique)
    print("已保存 data/books.csv")

    # 6) 存原始 HTML 样本（列表页 + 详情页）
    r_list = fetch(BASE_URL)
    with open("html_samples/listing_page.html", "wb") as f:
        f.write(r_list.content)
    r_detail = fetch(all_books[0][1])
    with open("html_samples/detail_page.html", "wb") as f:
        f.write(r_detail.content)
    print("已保存 html_samples/ 下的两个 HTML")

    # 7) 存请求日志
    with open("logs/request_log.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["url", "timestamp", "status", "error"])
        writer.writeheader()
        writer.writerows(REQUEST_LOG)
    print(f"已保存 logs/request_log.csv，共 {len(REQUEST_LOG)} 条")


if __name__ == "__main__":
    main()
