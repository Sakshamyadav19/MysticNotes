# StudyBuddy Backend Implementation Checklist

## Phase 1: Project Setup ✅
- [ ] Create project structure
- [ ] Install Python dependencies (`pip install -r requirements.txt`)
- [ ] Set up `.env` file with all credentials
- [ ] Test Flask app starts (`python app.py`)
- [ ] Verify CORS is working

## Phase 2: Service Integrations

### Sanity Service
- [ ] Install Sanity Python client
- [ ] Create `services/sanity_service.py`
- [ ] Implement `create_package()` method
- [ ] Implement `create_slide()` method
- [ ] Implement `create_quiz_question()` method
- [ ] Implement `create_flashcard()` method
- [ ] Implement `upload_asset()` method (for PDFs, audio, images)
- [ ] Test Sanity connection

### OpenRouter Service
- [ ] Create `services/llm_service.py`
- [ ] Implement OpenRouter API client
- [ ] Implement `generate_topics()` method
- [ ] Implement `generate_slide_content()` method
- [ ] Implement `generate_quiz_questions()` method
- [ ] Implement `generate_flashcards()` method
- [ ] Add retry logic with exponential backoff
- [ ] Test LLM calls

### Embedding Service
- [ ] Create `services/embedding_service.py`
- [ ] Implement `generate_embedding()` method using OpenRouter
- [ ] Test embedding generation

### RedisVL Service
- [ ] Install RedisVL client
- [ ] Set up Redis connection
- [ ] Create `services/redisvl_service.py`
- [ ] Implement `store_embedding()` method
- [ ] Implement `search_similar()` method
- [ ] Test vector storage and retrieval

### Web Scraper
- [ ] Install Lightpanda (Node.js dependency)
- [ ] Create `services/web_scraper.py`
- [ ] Implement Lightpanda integration
- [ ] Implement `scrape_url()` method
- [ ] Test web scraping

### PDF Extractor
- [ ] Create `services/pdf_extractor.py`
- [ ] Implement `extract_text()` method
- [ ] Test PDF extraction

## Phase 3: Content Processing

### Text Processing
- [ ] Create `utils/text_processing.py`
- [ ] Implement `chunk_text()` method
- [ ] Implement text cleaning utilities

### Ingestion Pipeline
- [ ] Create `pipelines/ingestion_pipeline.py`
- [ ] Implement file/URL input handling
- [ ] Implement text extraction flow
- [ ] Implement chunking and embedding storage
- [ ] Test end-to-end ingestion

### RAG Pipeline
- [ ] Create `pipelines/rag_pipeline.py`
- [ ] Implement query embedding generation
- [ ] Implement vector search
- [ ] Implement context retrieval
- [ ] Test RAG flow

### Content Generation
- [ ] Create `pipelines/content_generator.py`
- [ ] Implement topic extraction
- [ ] Implement slide generation with RAG
- [ ] Implement quiz generation with RAG
- [ ] Implement flashcard generation with RAG
- [ ] Test content generation

## Phase 4: Asset Generation

### Image Generation
- [ ] Research Sanity agent actions for image generation
- [ ] Implement image generation integration
- [ ] Link images to slides

### Audio Generation (TTS)
- [ ] Set up TTS service (via Postman or direct API)
- [ ] Create `services/tts_service.py`
- [ ] Implement `generate_audio()` method
- [ ] Upload audio to Sanity
- [ ] Link audio to slides/flashcards

### Parallel Processing
- [ ] Implement async processing for images
- [ ] Implement async processing for audio
- [ ] Test parallel processing

## Phase 5: API Endpoints

### Authentication
- [ ] Create `api/auth.py`
- [ ] Implement `POST /api/auth/start`
- [ ] Implement token validation middleware
- [ ] Test authentication

### Package Management
- [ ] Create `api/packages.py`
- [ ] Implement `POST /api/packages`
- [ ] Implement `GET /api/packages/<id>`
- [ ] Add background job handling
- [ ] Test package creation

### Content Retrieval
- [ ] Implement `GET /api/packages/<id>/slides`
- [ ] Implement `GET /api/packages/<id>/slides/<index>`
- [ ] Implement `GET /api/packages/<id>/quiz`
- [ ] Implement `GET /api/packages/<id>/flashcards`
- [ ] Test all retrieval endpoints

### Progress Tracking
- [ ] Implement `POST /api/packages/<id>/quiz/answer`
- [ ] Implement `POST /api/packages/<id>/flashcards/progress`
- [ ] Implement `GET /api/packages/<id>/progress`
- [ ] Test progress tracking

## Phase 6: Error Handling & Testing

### Error Handling
- [ ] Add retry logic for all external services
- [ ] Implement graceful degradation
- [ ] Add comprehensive error logging
- [ ] Test error scenarios

### Testing
- [ ] Write unit tests for services
- [ ] Write integration tests for pipelines
- [ ] Write API endpoint tests
- [ ] Test end-to-end flow

### Documentation
- [ ] Document API endpoints
- [ ] Document service integrations
- [ ] Create setup guide
- [ ] Document environment variables

## Quick Start Commands

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install Node.js dependencies for Lightpanda (if needed)
npm install @lightpanda/browser

# Set up environment
cp .env.example .env
# Edit .env with your credentials

# Run Flask app
python app.py

# Test health endpoint
curl http://localhost:5000/health
```

