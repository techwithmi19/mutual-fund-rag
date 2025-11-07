import requests
from bs4 import BeautifulSoup
import json
from datetime import date, datetime, timedelta, timezone
import os
import feedparser
from email.utils import parsedate_to_datetime
from langchain_community.document_loaders import WebBaseLoader

def fetch_rss_feed(url):
    feed = feedparser.parse(url)
    articles = []
    for entry in feed.entries:
        articles.append({
            'title': entry.title.strip(),
            'link': entry.link,
            'published': entry.get('published', '')
        })
    return articles

def remove_duplicates(articles):
    seen = set()
    unique_articles = []
    for article in articles:
        title = article['title'].lower()
        if title not in seen:
            seen.add(title)
            unique_articles.append(article)
    return unique_articles

def fetch_article_content(url):
    try:
        loader = WebBaseLoader(url)
        docs = loader.load()
        if docs and len(docs[0].page_content) > 200:
            return docs[0].page_content.strip()
        return ""
    except Exception as e:
        print(f"⚠️ WebLoader failed for {url}: {e}")
        return ""

def filter_recent_articles(articles, days=1):
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)  # make cutoff timezone-aware (UTC)
    recent = []

    for a in articles:
        pub_str = a.get('published')
        if not pub_str:
            continue
        try:
            pub_date = parsedate_to_datetime(pub_str)
            if pub_date is None:
                continue

            # Ensure timezone-aware datetime
            if pub_date.tzinfo is None:
                pub_date = pub_date.replace(tzinfo=timezone.utc)

            # Compare in UTC
            pub_date_utc = pub_date.astimezone(timezone.utc)
            if pub_date_utc >= cutoff:
                recent.append(a)
        except Exception as e:
            print(f"⚠️ Error parsing date {pub_str}: {e}")
            continue

    print(f"✅ Found {len(recent)} recent articles (last {days} days)")
    return recent



def fetch_all_mutual_fund_news():
    sources = {
        "GoogleNews": "https://news.google.com/rss/search?q=mutual+funds+India&hl=en-IN&gl=IN&ceid=IN:en",
    }

    all_articles = []
    for name, url in sources.items():
        try:
            articles = fetch_rss_feed(url)
            all_articles.extend(articles)
        except Exception as e:
            print(f'Error fetching {name}: {e}')

    combined = remove_duplicates(all_articles)
    recent = filter_recent_articles(combined, days=1)

    for a in recent:
        a['content'] = fetch_article_content(a['link'])

    os.makedirs('data', exist_ok=True)
    file_path = f'data/{date.today()}-news.json'
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(recent, f, indent=2, ensure_ascii=False)

    print(f'\n Saved {len(recent)} unique articles to {file_path}')
    return recent

result = fetch_all_mutual_fund_news()
# for a in result:
#     print(a)
