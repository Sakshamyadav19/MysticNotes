# StudyBuddy - Full System Design Document

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--\
Sponsor Responsibilities (Brief Overview)\
\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--\
Sanity:\
- Acts as the core content operating system.\
- Stores structured study packages, slides, quizzes, flashcards and
study progress.\
- Handles asset storage for audio, images and PDFs.\
- Provides agent actions for image generation and content rewriting on
top of stored documents.\
\
Postman:\
- Used to call external APIs such as TTS providers, PDF extractors and
notification or calendar APIs.\
- Can orchestrate and document API calls used in the StudyBuddy
backend.\
- Useful for testing and mocking external integrations used by the Flask
backend.\
\
Skyflow:\
- Intended to securely store any sensitive user identifiers, tokens or
personal data if extended in the future.\
- In the current single user per session design it is used only if we
decide to protect secrets or sensitive configuration.\
\
Redis:\
- Used for caching, personalization and improving RAG performance.\
- Stores embeddings of text chunks so StudyBuddy can retrieve relevant
context for accurate generation.\
\
Anthropic or other LLM Provider:\
- Responsible for topic extraction, slide generation, quiz creation,
flashcards and rewriting content.\
- Provides embeddings for RAG where needed.

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

1\. Overview

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

StudyBuddy converts raw study material (PDF, text, URL or notes) into a
complete visual learning package that includes:

\- Slide deck with AI generated diagrams.

\- Audio explanations.

\- Flashcards.

\- Quizzes.

\- A simple study plan.

\- Real time content storage and retrieval using Sanity.

The system uses:

\- React on the frontend.

\- Python Flask on the backend.

\- Sanity as the content operating system.

\- An LLM provider for content generation.

\- A TTS service for audio.

\- Image generation via Sanity agent actions.

\- Redis for caching and retrieval augmented generation (RAG).

The system is designed for a single user per session, with session auth
stored in local storage.

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

2\. Authentication

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

Authentication method:

\- On first visit the frontend calls a simple Flask endpoint that issues
a session token.

\- The token is stored in browser local storage.

\- All subsequent API requests include this token in an Authorization
header.

\- The backend validates this token before processing a request.

\- There is no multi user account database in this version.

\- Sanity documents do not store personal identifiers, they are tied to
the logical session only.

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

3\. High Level Architecture

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

Flow of data:

React Frontend

\- Renders pages, handles uploads, shows slides, quizzes and flashcards.

\- Stores a session token in local storage.

\- Talks only to the Flask backend.

Flask Backend

\- Provides REST endpoints.

\- Orchestrates ingestion, generation and storage.

\- Calls Sanity, LLM, TTS, image generation and Redis.

Sanity

\- Stores all structured content and assets.

\- Acts as the long term memory and content graph.

LLM Provider

\- Generates topics, slide text, quizzes, flashcards and study
summaries.

\- Provides embeddings for RAG.

TTS Service (via Postman)

\- Converts slide text into spoken audio files.

Image Generation via Sanity Agent Actions

\- Produces diagrams and visual aids linked to slides.

Redis

\- Stores embeddings and cached results.

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

4\. RAG Architecture

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

RAG is used to improve accuracy for:

\- Slide generation.

\- Quiz question and explanation generation.

\- Flashcard content.

\- Follow up refinements when the user uploads additional material for
the same topic.

RAG flow:

1\. After ingestion of content from PDF or text, the backend splits the
text into chunks (for example paragraphs or fixed sized blocks).

2\. For each chunk the backend requests an embedding from the LLM
embedding API.

3\. Each embedding is stored in Redis keyed by package identifier and
chunk index.

Example Redis keys:

\- study:\<packageId\>:chunk:\<i\>:embedding

\- study:\<packageId\>:chunk:\<i\>:text

4\. When generating slides, quizzes or flashcards the backend:

\- Takes the current topic or question.

\- Requests an embedding for that query.

\- Uses Redis to perform nearest neighbour search over stored
embeddings.

\- Collects the top N relevant chunks.

\- Sends those chunks as context to the LLM, along with the instruction
to stay grounded in those chunks.

This keeps generated content aligned with the original notes and reduces
hallucination.

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

5\. Backend API Specifications

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

All endpoints require the session token in the Authorization header.

5.1 Start Session

POST /api/auth/start

Response:

{

\"token\": \"\<sessionToken\>\"

}

5.2 Create Study Package

POST /api/packages

Multipart body:

\- file: PDF or text file (optional if url is provided)

\- url: string (optional)

\- topic: string (optional display title)

Response:

{

\"packageId\": \"\<id\>\",

\"status\": \"processing_started\"

}

5.3 Get Package Metadata

GET /api/packages/\<id\>

Response:

{

\"id\": \"\<id\>\",

\"title\": \"Intro to Networks\",

\"topic\": \"Computer Networks\",

\"createdAt\": \"2025-01-01T12:00:00Z\",

\"slideCount\": 12,

\"quizCount\": 8,

\"flashcardCount\": 20

}

5.4 Get Slides

GET /api/packages/\<id\>/slides

Response:

{

\"slides\": \[

{

\"index\": 0,

\"title\": \"What is a Network\",

\"body\": \"A computer network is \...\",

\"bulletPoints\": \[\"Definition\", \"Examples\"\],

\"imageUrl\": \"https://cdn.sanity.io/\...\",

\"audioUrl\": \"https://cdn.sanity.io/\...\"

},

\...

\]

}

GET /api/packages/\<id\>/slides/\<index\>

Response:

{

\"index\": 0,

\"title\": \"What is a Network\",

\"body\": \"A computer network is \...\",

\"bulletPoints\": \[\"Definition\", \"Examples\"\],

\"imageUrl\": \"https://cdn.sanity.io/\...\",

\"audioUrl\": \"https://cdn.sanity.io/\...\"

}

5.5 Get Quiz

GET /api/packages/\<id\>/quiz

Response:

{

\"questions\": \[

{

\"id\": \"quizQuestionDocId\",

\"question\": \"What is a router\",

\"options\": \[\"Device A\", \"Device B\", \"Device C\", \"Device D\"\],

\"explanation\": \"A router is \...\"

},

\...

\]

}

5.6 Submit Quiz Answer

POST /api/packages/\<id\>/quiz/answer

Body:

{

\"questionId\": \"quizQuestionDocId\",

\"chosenIndex\": 1

}

Response:

{

\"correct\": true,

\"correctIndex\": 1,

\"explanation\": \"A router is \...\"

}

5.7 Get Flashcards

GET /api/packages/\<id\>/flashcards

Response:

{

\"flashcards\": \[

{

\"id\": \"flashcardDocId\",

\"front\": \"Define latency\",

\"back\": \"Latency is \...\",

\"imageUrl\": \"https://cdn.sanity.io/\...\",

\"audioUrl\": \"https://cdn.sanity.io/\...\"

},

\...

\]

}

5.8 Update Flashcard Progress

POST /api/packages/\<id\>/flashcards/progress

Body:

{

\"cardId\": \"flashcardDocId\",

\"status\": \"learning\" // \"new\", \"learning\", \"known\"

}

Response:

{

\"status\": \"ok\"

}

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

6\. Sanity Schemas

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

6.1 studyPackage

Fields:

\- \_type: \"studyPackage\"

\- title: string

\- topic: string

\- summary: text

\- source:

\- type: \"object\"

\- fields:

\- type: \"string\" // \"pdf\", \"text\", \"url\"

\- originalUrl: url

\- asset: file // uploaded PDF or text

\- createdAt: datetime

6.2 slide

Fields:

\- \_type: \"slide\"

\- package: reference to studyPackage

\- index: number

\- title: string

\- body: text

\- bulletPoints: array of strings

\- image: image asset

\- audio: file asset

\- keyConcepts: array of strings

6.3 quizQuestion

Fields:

\- \_type: \"quizQuestion\"

\- package: reference to studyPackage

\- question: text

\- options: array of strings

\- correctIndex: number

\- explanation: text

\- difficulty: string

6.4 flashcard

Fields:

\- \_type: \"flashcard\"

\- package: reference to studyPackage

\- front: text

\- back: text

\- image: image asset (optional)

\- audio: file asset (optional)

\- tags: array of strings

6.5 studyProgress

Fields:

\- \_type: \"studyProgress\"

\- package: reference to studyPackage

\- completedSlides: array of numbers

\- quizResults: array of objects:

\- questionRef: reference to quizQuestion

\- correct: boolean

\- timestamp: datetime

\- flashcardStats: array of objects:

\- cardRef: reference to flashcard

\- status: string

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

7\. Pipelines

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

7.1 Ingestion Pipeline (PDF to Study Package)

Steps:

1\. React uploads file and calls POST /api/packages.

2\. Flask validates session and file.

3\. Flask extracts raw text from the PDF or fetches URL content.

4\. Flask calls LLM to:

\- identify main topics.

\- create a structured outline for slides.

5\. Flask creates a studyPackage document in Sanity.

6\. Flask calls LLM again to generate slide text per topic.

7\. For each slide:

\- Flask creates a slide document in Sanity with text fields populated.

\- Flask calls Sanity agent action for image generation, writing output
into the slide.image field.

\- Flask calls TTS service via Postman with the slide body text.

\- Flask uploads returned audio into Sanity as a file asset and sets
slide.audio.

8\. Flask calls LLM to generate a set of quiz questions and explanations
and stores them as quizQuestion documents.

9\. Flask calls LLM to generate flashcards and stores them as flashcard
documents.

10\. Flask chunks original text, generates embeddings and stores those
embeddings in Redis under the package key.

11\. Flask returns the new packageId to the frontend.

7.2 Slide Viewing Flow

\- React calls GET /api/packages/\<id\>/slides.

\- Flask queries Sanity using GROQ for all slides for that package,
sorted by index.

\- Flask maps Sanity assets to public URLs.

\- React renders these slides and uses standard HTML audio for playback.

7.3 Quiz Flow

\- React calls GET /api/packages/\<id\>/quiz to load questions.

\- On answer submission, React calls POST
/api/packages/\<id\>/quiz/answer.

\- Flask checks correctness by reading quizQuestion from Sanity.

\- Flask logs the result in studyProgress.

\- Flask responds with correctness and explanation.

\- React shows feedback and updates progress UI.

7.4 Flashcard Flow

\- React calls GET /api/packages/\<id\>/flashcards.

\- React displays flashcards with flip interactions.

\- When the user marks a card as \"known\" or \"learning\", React calls
POST /api/packages/\<id\>/flashcards/progress.

\- Flask updates the studyProgress document accordingly.

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

8\. TTS Integration Examples

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

TTS is called through Postman or directly via HTTP from the backend.

Example TTS request (JSON over HTTP):

POST https://tts-provider.com/api/v1/tts

Body:

{

\"text\": \"A computer network is a group of computers that share
resources.\",

\"voice\": \"female_en_1\",

\"format\": \"mp3\"

}

Response:

\- Binary audio stream or a URL to the generated audio file.

Flask then:

\- Saves the audio bytes temporarily or downloads from provided URL.

\- Uploads the audio as a file asset to Sanity:

POST
https://\<projectId\>.api.sanity.io/v2023-01-01/assets/files/\<dataset\>

Sanity responds with an asset document reference that is then stored on
the slide.audio field.

Postman is used during development to:

\- Define and test the TTS request.

\- Store and share the TTS API collection.

\- Mock TTS responses if the real service is unavailable.

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

9\. UI Wireframes (Text Description)

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

9.1 Upload Page

\- Top: App title \"StudyBuddy\".

\- Center card:

\- Text input for topic name.

\- File upload control for PDF or text.

\- Optional URL input.

\- \"Generate Study Package\" button.

\- Bottom: Small list of previously generated packages (titles only) for
quick access.

9.2 Study Package Dashboard

\- Header: Package title and topic.

\- Stats bar: slide count, quiz count, flashcard count.

\- Buttons:

\- \"Start Slides\"

\- \"Take Quiz\"

\- \"Review Flashcards\"

9.3 Slide Viewer

\- Top: Slide title.

\- Middle: slide body text and bullet points.

\- Right side or below: generated diagram image.

\- Bottom:

\- audio player for narration.

\- \"Previous\" and \"Next\" buttons.

\- progress indicator \"Slide 2 of 12\".

9.4 Quiz UI

\- Question text at top.

\- Multiple choice options as buttons or radio group.

\- \"Submit answer\" button.

\- Below: feedback area that shows correct or incorrect and the
explanation once submitted.

\- \"Next question\" button.

9.5 Flashcards UI

\- Single card in center.

\- Front text shown by default.

\- Tap or click to flip to back.

\- Below: buttons \"Known\" and \"Practice again\".

\- Right or bottom: small chip showing card status and total cards
count.

These wireframes can be implemented with simple React components and
Tailwind or any CSS framework.

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

10\. Error Handling and Retry Logic

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

Key failure points and strategies:

1\. LLM request failures

\- Retry a limited number of times with exponential backoff.

\- If failure persists, store an error status on the studyPackage and
return a friendly message to the frontend.

\- Allow user to retry generation later.

2\. TTS failures

\- Retry the request.

\- If audio generation fails, still keep the slide text and mark audio
as unavailable.

\- Optionally generate a placeholder \"Audio unavailable\" flag.

3\. Image generation failures

\- Retry the Sanity agent action once or twice.

\- If image generation fails, leave the image field empty and allow the
slide to render text only.

\- The user still has a usable slide deck.

4\. Sanity API failures

\- If a write fails, queue the operation in memory and attempt a retry.

\- If reads fail, return a clear error message to frontend and suggest
refresh.

\- For the hackathon scope, simple retry logic with clear messages is
sufficient.

5\. Redis failures

\- If Redis is unavailable for RAG, fall back to non RAG generation (LLM
uses only the main text).

\- The system remains functional, simply less precise.

Error reporting:

\- Flask logs all errors to console or a logging service.

\- Optional: create a simple \"system status\" panel in frontend reading
a health endpoint.

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

11\. Performance Considerations

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

Key ideas for good performance:

1\. Parallel generation

\- After slide texts are generated, image generation and TTS can be done
in parallel per slide.

\- Use Python async or simple concurrency to batch external calls.

2\. Batching LLM calls

\- Where possible, send multiple slide requests in a single LLM call by
asking it to output a list of slide objects.

\- This reduces latency and token overhead.

3\. Caching results

\- Cache LLM outputs in Redis when the same input is reused.

\- Cache embeddings so they are not recomputed.

4\. Background processing

\- For larger PDFs, the ingestion pipeline can be run as a background
task.

\- Frontend can show \"Processing\" state and poll for completion.

5\. Progressive loading

\- Slides can be shown as soon as they are available, while images and
audio continue to load.

\- User sees content quickly instead of waiting for all assets.

6\. Asset optimization

\- Use reasonable image sizes when generating diagrams.

\- Use compressed audio formats like mp3.

These optimizations keep the user experience smooth even during heavy
processing.

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--

End of Document

\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\-\--
