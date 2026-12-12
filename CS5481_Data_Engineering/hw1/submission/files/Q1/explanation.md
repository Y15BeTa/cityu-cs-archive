# Q1 Explanation

## 1. Navigation and extraction approach

I started from the homepage of books.toscrape.com. Using BeautifulSoup, I found each book link inside the `<h3>` tags of the listing pages. I followed the "next" link at the bottom of each page until I had collected 50 book URLs. Since those links were relative, I used `urljoin()` to convert them into absolute URLs. For each book I fetched its detail page and extracted eight fields: upc, title, category, price_gbp, rating, stock_count, source_url and collected_at. Prices, ratings and stock counts were cleaned into numeric types. I also left at least one second between requests, retried failures up to three times, and saved a request log.

## 2. One data-quality check

One data-quality check I performed was deduplication by UPC. This matters because the dataset must contain 50 distinct books rather than the same book twice. I kept the first occurrence of each UPC and dropped any later duplicates, then verified that the dataset contained exactly 50 unique records and that ratings, prices and stock counts were within the required ranges.

## 3. Why this involves both crawling and scraping

Crawling discovers which pages exist. In my code, crawling is following the "next" links and collecting the 50 book URLs. Scraping extracts data from a page that has already been reached. In my code, scraping is fetching each detail page and pulling out its eight fields with BeautifulSoup. Both are needed because scraping cannot begin until crawling provides the URLs.
