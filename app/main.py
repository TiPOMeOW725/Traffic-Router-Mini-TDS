from fastapi import FastAPI, Request, Header
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from datetime import datetime

app = FastAPI()
templates = Jinja2Templates(directory="templates")

CRAWLER_KEYWORDS = ["bot", "crawl", "spider", "google", "facebook", "headless", "curl"]

def is_crawler(ua):
    if not ua:
        return True
    ua = ua.lower()
    return any(k in ua for k in CRAWLER_KEYWORDS)

def get_country(ip: str):
    if ip.startswith("1."):
        return "US"
    if ip.startswith("2."):
        return "RS"
    return "XX"

@app.get("/")
async def route_traffic(request: Request, user_agent: str = Header(None)):
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        ip = forwarded.split(",")[0].strip()
    else:
        ip = request.client.host if request.client is not None else "0.0.0.0"
    
    if is_crawler(user_agent):
        print(f"[{datetime.now()}] IP: {ip} | UA: {user_agent} | Action: CRAWLER_DETECTED")
        return templates.TemplateResponse("fallback_landing.html", {"request": request})
    
    country = get_country(ip)
    
    if country == "US":
        url = "https://www.google.com"
        action = "REDIRECT_US_OFFER"
    elif country == "RS":
        url = "https://yandex.ru"
        action = "REDIRECT_RS_OFFER"
    else:
        url = "https://en.wikipedia.org"
        action = "REDIRECT_FALLBACK"
    
    print(f"[{datetime.now()}] IP: {ip} | Country: {country} | UA: {user_agent} | Action: {action}")
    return RedirectResponse(url=url, status_code=302)

@app.get("/health")
async def health_check():
    return {"status": "ok"}