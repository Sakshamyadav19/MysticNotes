# StudyBuddy Backend

Flask backend for StudyBuddy application, integrating RedisVL, OpenRouter, Lightpanda, and Sanity.

## Quick Start

### 1. Install Dependencies

```bash
# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Python dependencies
pip install -r requirements.txt

# Node.js dependencies for Lightpanda-driven scraping
npm install @lightpanda/browser puppeteer-core
```

### 2. Set Up Environment Variables

```bash
cp .env.example .env
# Edit .env with your credentials
```

Required environment variables:
- `SANITY_PROJECT_ID` - Your Sanity project ID
- `SANITY_API_TOKEN` - Your Sanity API token
- `OPENROUTER_API_KEY` - Your OpenRouter API key
- `REDISVL_HOST` - Redis host (default: localhost)
- `REDISVL_PORT` - Redis port (default: 6379)

### 3. Run the Application

```bash
python app.py
# or specify env manually
FLASK_ENV=development FLASK_DEBUG=True python app.py
```

The server will start on `http://localhost:5001`

### Lightpanda Scrapers

We rely on two helper scripts powered by the Lightpanda + Puppeteer stack described in the official quickstart [docs](https://lightpanda.io/docs/quickstart/installation-and-setup) and extraction guide [here](https://lightpanda.io/docs/quickstart/build-your-first-extraction-script):

1. `scripts/lightpanda-scraper.mjs` – fetch a single URL (used for fallback scraping).
2. `scripts/lightpanda-google.mjs` – run a Google search for the inferred topic, grab the top five organic links, open each page, and stream back their text so our content generator has the freshest context.

Manual tests:

```bash
cd backend
# Scrape a specific URL
node scripts/lightpanda-scraper.mjs https://example.com

# Run a Google search and gather top articles
node scripts/lightpanda-google.mjs "latest AI in education"
```

### 4. Test Health Endpoint

```bash
curl http://localhost:5000/health
```

## API Endpoints

### Authentication
- `POST /api/auth/start` - Start session and get token

### Packages
- `POST /api/packages` - Create new study package
- `GET /api/packages/<id>` - Get package metadata
- `GET /api/packages/<id>/slides` - Get all slides
- `GET /api/packages/<id>/quiz` - Get quiz questions
- `GET /api/packages/<id>/flashcards` - Get flashcards

## Project Structure

```
backend/
├── app.py              # Flask application
├── config.py           # Configuration
├── api/                # API endpoints
├── services/           # Service integrations
├── pipelines/          # Processing pipelines
├── models/             # Data models
└── utils/              # Utilities
```

## Development

See `IMPLEMENTATION_CHECKLIST.md` for detailed implementation steps.

## Documentation

- [Backend Implementation Plan](../BACKEND_IMPLEMENTATION_PLAN.md)
- [System Design Document](../StudyBuddy_System_Design_Final.md)

