# CodeAlpha_URLShortener

Simple URL Shortener built for the CodeAlpha Backend Development internship (Task 1).

## Features
- Flask backend + SQLite database
- `POST /api/shorten` creates a short code (random or custom)
- `GET /<code>` redirects to the original URL and counts clicks
- `GET /api/urls` lists recent links, `DELETE /api/urls/<code>` removes one
- Frontend to paste a URL, copy the short link and see click counts

## Run
```bash
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## API example
```bash
curl -X POST http://127.0.0.1:5000/api/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/long/page"}'
```

## Structure
```
app.py             Flask app, API, redirect, SQLite
templates/index.html   Frontend
requirements.txt
```
