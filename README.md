# Simple Traffic Distribution System (TDS)

This is a small demo project where I learn how to:

- route HTTP traffic,
- work with headers and IPs,
- run a FastAPI app behind Nginx using Docker.

The app decides what to do with a request based on:

- the client IP (simulated geo-location),
- the `User-Agent` (very simple crawler check).

---

## Features

- **Geo routing:**  
  Uses a fake Geo-IP check (based on IP prefix) to send users to different URLs.

- **Simple crawler check:**  
  Looks at the `User-Agent` and, if it looks like a bot/crawler, returns a basic HTML page instead of a redirect.

- **Works behind Nginx:**  
  Reads headers like `X-Forwarded-For` and `X-Real-IP` that are usually set by reverse proxies.

- **Logging:**  
  Prints IP, country, user-agent, and action for each request.

- **Docker setup:**  
  Nginx + FastAPI run together via Docker Compose.
---

## Tech Stack

- **Language:** Python 3.14  
- **Framework:** FastAPI  
- **Web Server:** Uvicorn + Nginx (reverse proxy)  
- **Containerization:** Docker & Docker Compose  
- **Templates:** Jinja2  

---

## Architecture

Basic flow:

1. **Nginx (port 80):** Receives HTTP requests and forwards them to the FastAPI app.
2. **FastAPI app (port 8000):**  
   - checks headers (IP, `User-Agent`),  
   - decides if it should return HTML or redirect,  
   - responds with either `200 OK` (HTML) or `302 Redirect`.

### Data Flow

```mermaid
flowchart TD
    User[User / Client] -->|HTTP Request| Nginx[Nginx (Port 80)]
    Nginx -->|Proxy Pass + Headers| App[Python FastAPI Container]
    
    subgraph "Core Logic"
        App -->|1. Analyze Headers| CrawlerCheck{Is Crawler?}
        CrawlerCheck -- Yes (Crawler) --> FallbackPage[Render Fallback HTML Page]
        CrawlerCheck -- No (User) --> GeoCheck{Check Geo IP}
        
        GeoCheck -- US IP --> EndpointUS[Redirect: Google (US Endpoint)]
        GeoCheck -- RS IP --> EndpointRS[Redirect: Yandex (RS Endpoint)]
        GeoCheck -- Other --> Fallback[Redirect: Wikipedia]
    end
```

---

## Project Structure

```text
traffic-router/
├── docker-compose.yml
├── nginx/
│   └── default.conf
├── app/
│   ├── Dockerfile
│   ├── main.py
│   ├── requirements.txt
│   └── templates/
│       └── fallback_landing.html
└── README.md
```

---

## Getting Started

### Prerequisites

- Docker  
- Docker Compose  

### Run

1. Clone the repo:

   ```bash
   git clone https://github.com/YOUR_USERNAME/traffic-distribution-system.git
   cd traffic-distribution-system
   ```

2. Build and start:

   ```bash
   docker-compose up --build
   ```

App entrypoint: `http://localhost:8080`

---

## Testing

You can use `curl` to try different scenarios.

### 1. Crawler / Bot (fallback page)

```bash
curl -v -A "Googlebot" http://localhost:8080
```

Expected: `200 OK` with HTML from the fallback template.

**Example:**

![example1](Screenshot_1.png)

### 2. US traffic (IP starts with `1.`)

```bash
curl -v \
  -A "Mozilla/5.0" \
  -H "X-Forwarded-For: 1.2.3.4" \
  http://localhost:8080
```

Expected: `302 Found` -> `Location: https://www.google.com`

**Example:**

![example2](Screenshot_2.png)

### 3. Serbia traffic (IP starts with `2.`)

```bash
curl -v \
  -A "Mozilla/5.0" \
  -H "X-Forwarded-For: 2.2.3.4" \
  http://localhost:8080
```

Expected: `302 Found` -> `Location: https://yandex.ru`

**Example:**

![example3](Screenshot_3.png)

### 4. Other traffic (fallback redirect)

```bash
curl -v -A "Mozilla/5.0" http://localhost:8080
```

Expected: `302 Found` -> `Location: https://en.wikipedia.org`

**Example:**

![example4](Screenshot_4.png)

---

## How It Works

1. **Get IP:**  
   Uses `X-Forwarded-For` if present, otherwise the client IP.

2. **Check if crawler:**  
   Looks for simple keywords in `User-Agent` (like `bot`, `crawl`, `spider`, etc.).

3. **Decide response:**
   - If crawler → return `fallback_landing.html`.
   - If normal user:
     - IP starts with `1.` → redirect to Google.
     - IP starts with `2.` → redirect to Yandex.
     - Anything else → redirect to Wikipedia.