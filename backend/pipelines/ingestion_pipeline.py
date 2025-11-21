"""Ingestion pipeline for StudyBuddy packages."""
from __future__ import annotations

import io
import re
import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional, Sequence

import requests
from PyPDF2 import PdfReader

from utils.text_processing import chunk_sentences, split_into_sentences
from services.topic_service import infer_topic
from services.agent_pipeline import agent_pipeline
from services.sanity_service import sanity_service


def extract_text_from_file(file_storage) -> str:
    filename = (file_storage.filename or "").lower()
    data = file_storage.read()
    if filename.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(data))
        pages = [page.extract_text() or "" for page in reader.pages]
        return " ".join(pages)
    return data.decode("utf-8", errors="ignore")


def _clean_html(html: str) -> str:
    text = re.sub(r"<script.*?>.*?</script>", " ", html, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<style.*?>.*?</style>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_text_from_url(url: str) -> str:
    """Fetch URL content directly via HTTP and clean it."""
    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        return _clean_html(response.text)
    except Exception as exc:  # noqa: BLE001
        print(f"[Ingestion] Failed to fetch {url}: {exc}")
        return ""


def generate_slides(chunks: List[str], target: int = 6) -> List[Dict[str, any]]:
    slides = []
    for index, chunk in enumerate(chunks[: target * 2]):
        sentences = split_into_sentences(chunk)
        bullet_points = sentences[:4] if sentences else [chunk]
        slides.append(
            {
                "index": index,
                "title": f"Slide {index + 1}",
                "body": chunk,
                "bulletPoints": bullet_points,
                "keyConcepts": bullet_points[:3],
                "imageUrl": None,
                "audioUrl": None,
            }
        )
    if not slides:
        return []
    while len(slides) < target and len(slides) > 0:
        clone = slides[len(slides) % len(slides)].copy()
        clone["index"] = len(slides)
        clone["title"] = f"{clone['title']} (recap)"
        slides.append(clone)
    return slides[:target]


def generate_quiz(chunks: List[str], target: int = 6) -> List[Dict[str, any]]:
    quiz = []
    for chunk in chunks[: target * 2]:
        sentences = split_into_sentences(chunk)
        prompt = sentences[0] if sentences else chunk
        options = [
            prompt,
            "It introduces the main idea.",
            "It describes an example.",
            "It summarizes the concept.",
        ]
        quiz.append(
            {
                "id": str(uuid.uuid4()),
                "question": f"What is the main idea of: \"{prompt[:80]}\"?",
                "options": options,
                "correctIndex": 0,
                "explanation": f"The statement \"{prompt}\" captures the key idea.",
                "difficulty": "easy",
            }
        )
    if not quiz:
        return []
    while len(quiz) < target:
        clone = quiz[len(quiz) % len(quiz)].copy()
        clone["id"] = str(uuid.uuid4())
        clone["question"] += " (review)"
        quiz.append(clone)
    return quiz[:target]


def generate_flashcards(sentences: List[str], target: int = 6) -> List[Dict[str, str]]:
    flashcards = []
    for sentence in sentences[: target * 2]:
        parts = sentence.split(":", 1)
        if len(parts) == 2:
            front, back = parts[0].strip(), parts[1].strip()
        else:
            midpoint = len(sentence) // 2
            front, back = sentence[:midpoint].strip(), sentence[midpoint:].strip()
        flashcards.append(
            {
                "id": str(uuid.uuid4()),
                "front": front or "Key Concept",
                "back": back or sentence,
                "imageUrl": None,
                "audioUrl": None,
                "tags": [],
            }
        )
    if not flashcards:
        return []
    while len(flashcards) < target:
        clone = flashcards[len(flashcards) % len(flashcards)].copy()
        clone["id"] = str(uuid.uuid4())
        clone["front"] += " (recap)"
        flashcards.append(clone)
    return flashcards[:target]


def build_package(
    *,
    text: str,
    topic: Optional[str] = None,
    source: Optional[Dict[str, str]] = None,
    slide_target: int = 6,
    quiz_target: int = 6,
    card_target: int = 6,
) -> Dict[str, any]:
    sentences = split_into_sentences(text)
    if not sentences:
        sentences = ["No content extracted from the provided source."]
    chunks = chunk_sentences(sentences, chunk_size=3)

    package_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()
    title = topic or sentences[0][:60]
    summary = " ".join(sentences[:5])

    slides = generate_slides(chunks, target=slide_target)
    quiz = generate_quiz(chunks, target=quiz_target)
    flashcards = generate_flashcards(sentences, target=card_target)

    return {
        "id": package_id,
        "title": title or "Untitled Package",
        "topic": topic or "General Topic",
        "summary": summary,
        "createdAt": created_at,
        "slides": slides,
        "quiz": quiz,
        "flashcards": flashcards,
        "progress": {
            "completedSlides": [],
            "quizResults": [],
            "flashcardStats": [],
        },
        "source": source or {},
    }


def process_package(
    file=None,
    urls: Optional[Sequence[str]] = None,
    topic: Optional[str] = None,
    user_id: str = "default_user",
) -> Dict[str, any]:
    text_segments: List[str] = []
    aggregate_source: Dict[str, any] = {"type": "mixed", "original": []}

    if file:
        file_text = extract_text_from_file(file)
        if file_text:
            text_segments.append(file_text)
            aggregate_source["original"].append({"type": "file", "name": file.filename})

    for url in urls or []:
        if not url:
            continue
        try:
            url_text = extract_text_from_url(url)
            text_segments.append(url_text)
            aggregate_source["original"].append({"type": "url", "value": url})
        except Exception as exc:  # noqa: BLE001
            print(f"[Ingestion] Failed to fetch {url}: {exc}")

    if not text_segments:
        raise ValueError("No content extracted. Provide at least one file or URL.")

    combined_text = "\n\n".join(text_segments)
    
    # Initial heuristic build (fallback)
    inferred_topic = infer_topic(topic, text_segments, urls or [])
    
    # --- Notion MCP Integration ---
    print(f"[Ingestion] Fetching Notion data for topic: {inferred_topic}")
    try:
        from services.notion_mcp_service import notion_service
        raw_notion_data = notion_service.get_related_notes(inferred_topic)
        if raw_notion_data:
            print("[Ingestion] Notion data found, cleaning...")
            cleaned_notion_context = agent_pipeline.run_context_agent(raw_notion_data, inferred_topic)
            if cleaned_notion_context:
                print("[Ingestion] Merging cleaned Notion context.")
                combined_text += f"\n\n--- Notion Context ---\n{cleaned_notion_context}"
                aggregate_source["original"].append({"type": "notion", "topic": inferred_topic})
    except Exception as e:
        print(f"[Ingestion] Notion integration failed: {e}")
    # ------------------------------

    package = build_package(
        text=combined_text,
        topic=inferred_topic,
        source=aggregate_source or None,
    )

    try:
        # Run multi-agent pipeline
        agent_outputs = agent_pipeline.run_agents(
            raw_text=combined_text,
            user_id=user_id,
            user_provided_topic=topic if topic and topic.strip() else None,
        )
        
        # Update package with agent results
        if agent_outputs.get("mainTopic"):
            package["topic"] = agent_outputs["mainTopic"]
            package["title"] = agent_outputs["mainTopic"] # Use topic as title for now
            
        if agent_outputs.get("intro"):
            package["summary"] = agent_outputs["intro"]  # Use intro as summary
        elif agent_outputs.get("summary"):
            package["summary"] = agent_outputs["summary"]
            
        if agent_outputs.get("slides"):
            package["slides"] = agent_outputs["slides"]
            
        if agent_outputs.get("quiz"):
            package["quiz"] = agent_outputs["quiz"]
            
        if agent_outputs.get("flashcards"):
            package["flashcards"] = agent_outputs["flashcards"]
            
        package.setdefault("metadata", {})
        package["metadata"]["agents"] = {
            "cleanedContentExcerpt": agent_outputs.get("cleanedContent", "")[:400],
            "keyIdeas": agent_outputs.get("keyIdeas", []),
        }

        try:
            sanity_service.sync_study_package(package)
        except Exception as sanity_exc:  # noqa: BLE001
            print(f"[Sanity] sync failed: {sanity_exc}")
            
    except Exception as exc:  # noqa: BLE001
        print(f"[AgentPipeline] Falling back to heuristic content: {exc}")

    return package

