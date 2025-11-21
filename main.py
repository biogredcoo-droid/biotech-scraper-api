from fastapi import FastAPI
import feedparser
import requests
from bs4 import BeautifulSoup

app = FastAPI()

RSS_FEEDS = {
    "Nature_Biotech": "https://www.nature.com/nbt.rss",
    "ScienceDaily_Biotech": "https://www.sciencedaily.com/rss/health_medicine/biotech.xml",
    "GEN": "https://www.genengnews.com/category/topics/bioprocessing/feed/",
    "FierceBiotech": "https://www.fiercebiotech.com/rss",
    "NIH_News": "https://www.nih.gov/news-events/news-releases/feed"
}

def scrape_stat():
    try:
        url = "https://www.statnews.com/category/biotechnology/"
        html = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}).text
        soup = BeautifulSoup(html, "html.parser")

        articles = []
        for item in soup.select("article")[:10]:
            title = item.select_one("h3")
            link = item.select_one("a")
            if not title or not link:
                continue

            articles.append({
                "title": title.text.strip(),
                "source": "STAT News",
                "published": "",
                "summary": "",
                "url": link["href"]
            })
        return articles
    except Exception as e:
        return []

@app.get("/biotech/latest")
def get_biotech():
    all_news = []

    # RSS sources
    for name, url in RSS_FEEDS.items():
        feed = feedparser.parse(url)
        for entry in feed.entries[:10]:
            all_news.append({
                "title": entry.get("title"),
                "source": name,
                "published": entry.get("published", ""),
                "summary": entry.get("summary", "")[:300],
                "url": entry.get("link")
            })

    # STAT scraping
    all_news.extend(scrape_stat())

    return {
        "count": len(all_news),
        "data": all_news
    }
