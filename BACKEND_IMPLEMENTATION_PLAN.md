# StudyBuddy Backend Implementation Plan

## Overview
This document outlines the implementation plan for the StudyBuddy Flask backend, integrating:
- **RedisVL API** for vector storage and RAG
- **OpenRouter** for LLM and embeddings
- **Lightpanda** for web scraping
- **Sanity** for content storage

## Technology Stack

### Core
- **Flask** - Python web framework
- **Python 3.9+** - Backend language

### Services Integration
- **RedisVL** - Vector database for embeddings and RAG
- **OpenRouter** - LLM provider (API key: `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`)
- **Lightpanda** - Browser automation for web scraping
- **Sanity** - Content management system
- **Postman** - API testing and orchestration (optional)

### Python Libraries
- `flask` - Web framework
- `flask-cors` - CORS handling
- `python-sanity` - Sanity client
- `redisvl` - RedisVL client
- `openai` or `httpx` - OpenRouter API client
- `@lightpanda/browser` (via subprocess) or `playwright`/`puppeteer` - Web scraping
- `PyPDF2` or `pdfplumber` - PDF text extraction
- `requests` - HTTP requests
- `python-dotenv` - Environment variables

## Project Structure

```
backend/
├── app.py                 # Flask application entry point
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
├── .env                   # Local environment variables (gitignored)
├── api/
│   ├── __init__.py
│   ├── auth.py           # Authentication endpoints
│   ├── packages.py       # Study package endpoints
│   └── routes.py         # Route registration
├── services/
│   ├── __init__.py
│   ├── sanity_service.py      # Sanity CMS integration
│   ├── llm_service.py          # OpenRouter LLM integration
│   ├── embedding_service.py    # OpenRouter embedding integration
│   ├── redisvl_service.py      # RedisVL vector operations
│   ├── web_scraper.py          # Lightpanda web scraping
│   ├── pdf_extractor.py        # PDF text extraction
│   └── tts_service.py          # TTS integration (via Postman/API)
├── pipelines/
│   ├── __init__.py
│   ├── ingestion_pipeline.py  # Main ingestion workflow
│   ├── content_generator.py    # Content generation (slides, quizzes, flashcards)
│   └── rag_pipeline.py         # RAG-based content generation
├── models/
│   ├── __init__.py
│   └── schemas.py              # Data models and schemas
├── utils/
│   ├── __init__.py
│   ├── text_processing.py      # Text chunking, cleaning
│   ├── auth_utils.py           # Session token management
│   └── error_handling.py       # Error handling utilities
└── tests/
    ├── __init__.py
    └── test_api.py
```

## Implementation Phases

### Phase 1: Project Setup & Core Infrastructure
**Duration: 1-2 days**

1. **Initialize Flask Project**
   - Set up project structure
   - Install dependencies
   - Configure environment variables
   - Set up CORS

2. **Authentication System**
   - Implement session token generation
   - Create `/api/auth/start` endpoint
   - Add token validation middleware

3. **Configuration Management**
   - Environment variable setup
   - Service configuration (RedisVL, OpenRouter, Sanity, Lightpanda)

### Phase 2: Service Integrations
**Duration: 2-3 days**

1. **Sanity Service** (`services/sanity_service.py`)
   - Initialize Sanity client
   - Implement CRUD operations for:
     - `studyPackage`
     - `slide`
     - `quizQuestion`
     - `flashcard`
     - `studyProgress`
   - Asset upload (PDFs, audio, images)

2. **OpenRouter Service** (`services/llm_service.py`, `services/embedding_service.py`)
   - Configure OpenRouter API client
   - Implement LLM calls for:
     - Topic extraction
     - Slide generation
     - Quiz generation
     - Flashcard generation
   - Implement embedding generation
   - Add retry logic with exponential backoff

3. **RedisVL Service** (`services/redisvl_service.py`)
   - Initialize RedisVL client
   - Implement vector storage:
     - Store embeddings with metadata
     - Key format: `study:<packageId>:chunk:<index>:embedding`
   - Implement similarity search:
     - Query embedding generation
     - Nearest neighbor search
     - Top N chunk retrieval

4. **Web Scraper** (`services/web_scraper.py`)
   - Set up Lightpanda integration
   - Implement URL content extraction
   - Text cleaning and processing

5. **PDF Extractor** (`services/pdf_extractor.py`)
   - Implement PDF text extraction
   - Handle various PDF formats
   - Text cleaning and normalization

### Phase 3: Content Processing Pipeline
**Duration: 3-4 days**

1. **Ingestion Pipeline** (`pipelines/ingestion_pipeline.py`)
   - File/URL input handling
   - Text extraction (PDF or web scraping)
   - Text chunking (paragraphs or fixed-size blocks)
   - Embedding generation for all chunks
   - Store embeddings in RedisVL
   - Create `studyPackage` document in Sanity

2. **Content Generation Pipeline** (`pipelines/content_generator.py`)
   - Topic extraction using LLM
   - Slide outline generation
   - Slide content generation (with RAG)
   - Quiz question generation (with RAG)
   - Flashcard generation (with RAG)

3. **RAG Pipeline** (`pipelines/rag_pipeline.py`)
   - Query embedding generation
   - Vector similarity search in RedisVL
   - Context retrieval (top N chunks)
   - Context injection into LLM prompts

### Phase 4: Asset Generation & Storage
**Duration: 2-3 days**

1. **Image Generation**
   - Integrate with Sanity agent actions for image generation
   - Link generated images to slides

2. **Audio Generation (TTS)**
   - TTS API integration (via Postman or direct API)
   - Audio file generation
   - Upload audio to Sanity as file asset
   - Link audio to slides/flashcards

3. **Parallel Processing**
   - Implement async/parallel processing for:
     - Image generation per slide
     - Audio generation per slide
     - Multiple slide processing

### Phase 5: API Endpoints
**Duration: 2-3 days**

1. **Package Management**
   - `POST /api/packages` - Create study package
   - `GET /api/packages/<id>` - Get package metadata
   - Background job handling for long-running processes

2. **Content Retrieval**
   - `GET /api/packages/<id>/slides` - Get all slides
   - `GET /api/packages/<id>/slides/<index>` - Get single slide
   - `GET /api/packages/<id>/quiz` - Get quiz questions
   - `GET /api/packages/<id>/flashcards` - Get flashcards

3. **Progress Tracking**
   - `POST /api/packages/<id>/quiz/answer` - Submit quiz answer
   - `POST /api/packages/<id>/flashcards/progress` - Update flashcard progress
   - `GET /api/packages/<id>/progress` - Get study progress

### Phase 6: Error Handling & Optimization
**Duration: 1-2 days**

1. **Error Handling**
   - Retry logic for external API calls
   - Graceful degradation (continue without optional features)
   - Error logging and reporting

2. **Performance Optimization**
   - Caching LLM responses in Redis
   - Batch processing where possible
   - Async processing for long operations

3. **Testing**
   - Unit tests for services
   - Integration tests for pipelines
   - API endpoint tests

## Configuration Details

### Environment Variables (.env)

```env
# Flask
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here

# Sanity
SANITY_PROJECT_ID=m8qel8d9
SANITY_DATASET=production
SANITY_API_TOKEN=your-sanity-token

# OpenRouter
OPENROUTER_API_KEY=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
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

# RedisVL
REDISVL_HOST=localhost
REDISVL_PORT=6379
REDISVL_PASSWORD=
REDISVL_INDEX_NAME=studybuddy_vectors

# Lightpanda
LIGHTPANDA_HOST=127.0.0.1
LIGHTPANDA_PORT=9222

# TTS (if using external service)
TTS_API_URL=
TTS_API_KEY=
```

## Key Implementation Details

### 1. RAG Implementation Flow

```python
# Example RAG flow for slide generation
def generate_slide_with_rag(topic: str, package_id: str):
    # 1. Generate query embedding
    query_embedding = embedding_service.generate(topic)
    
    # 2. Search RedisVL for relevant chunks
    relevant_chunks = redisvl_service.search(
        query_embedding,
        package_id=package_id,
        top_k=5
    )
    
    # 3. Build context from chunks
    context = "\n\n".join([chunk['text'] for chunk in relevant_chunks])
    
    # 4. Generate slide with context
    slide_content = llm_service.generate_slide(
        topic=topic,
        context=context
    )
    
    return slide_content
```

### 2. Ingestion Pipeline Flow

```python
async def process_study_package(file=None, url=None, topic=None):
    # 1. Extract text
    if file:
        text = pdf_extractor.extract(file)
    elif url:
        text = web_scraper.scrape(url)
    
    # 2. Chunk text
    chunks = text_processing.chunk_text(text)
    
    # 3. Generate embeddings and store in RedisVL
    for i, chunk in enumerate(chunks):
        embedding = embedding_service.generate(chunk)
        redisvl_service.store(
            package_id=package_id,
            chunk_index=i,
            embedding=embedding,
            text=chunk
        )
    
    # 4. Create package in Sanity
    package = sanity_service.create_package(topic, source_info)
    
    # 5. Generate content (slides, quizzes, flashcards)
    await generate_all_content(package_id, chunks)
    
    return package_id
```

### 3. Sanity Schema Implementation

The backend will create documents matching these schemas:

- **studyPackage**: title, topic, summary, source (type, originalUrl, asset), createdAt
- **slide**: package (ref), index, title, body, bulletPoints, image, audio, keyConcepts
- **quizQuestion**: package (ref), question, options, correctIndex, explanation, difficulty
- **flashcard**: package (ref), front, back, image, audio, tags
- **studyProgress**: package (ref), completedSlides, quizResults, flashcardStats

## API Endpoint Specifications

### Authentication
- `POST /api/auth/start` - Generate session token

### Packages
- `POST /api/packages` - Create new study package (multipart: file, url, topic)
- `GET /api/packages/<id>` - Get package metadata
- `GET /api/packages/<id>/slides` - Get all slides
- `GET /api/packages/<id>/slides/<index>` - Get single slide
- `GET /api/packages/<id>/quiz` - Get quiz questions
- `POST /api/packages/<id>/quiz/answer` - Submit quiz answer
- `GET /api/packages/<id>/flashcards` - Get flashcards
- `POST /api/packages/<id>/flashcards/progress` - Update flashcard progress

## Next Steps

1. **Set up Flask project structure**
2. **Install and configure all services**
3. **Implement service integrations one by one**
4. **Build ingestion pipeline**
5. **Implement content generation with RAG**
6. **Add asset generation (images, audio)**
7. **Create API endpoints**
8. **Add error handling and optimization**
9. **Test end-to-end flow**

## Resources

- [RedisVL Documentation](https://redisvl.io/)
- [OpenRouter API Documentation](https://openrouter.ai/docs)
- [Lightpanda Documentation](https://lightpanda.io/docs/quickstart/installation-and-setup)
- [Sanity Python Client](https://github.com/sanity-io/python-client)
- [Flask Documentation](https://flask.palletsprojects.com/)

