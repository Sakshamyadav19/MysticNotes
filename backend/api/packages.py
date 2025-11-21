"""Study package endpoints."""
from datetime import datetime

from flask import Blueprint, jsonify, request

from api.auth import get_token_from_request, validate_token
from pipelines.ingestion_pipeline import process_package
from utils import data_store

bp = Blueprint("packages", __name__)


@bp.route("", methods=["POST"])
def create_package():
    """
    Create a new study package.
    
    POST /api/packages
    Multipart body:
    - file: PDF or text file (optional if url is provided)
    - url: string (optional)
    - topic: string (optional display title)
    
    Response: { "packageId": "<id>", "status": "processing_started" }
    """
    # Validate token
    token = get_token_from_request()
    if not validate_token(token):
        return jsonify({"error": "Unauthorized"}), 401
    
    # Get form data
    file = request.files.get("file")
    raw_urls = request.form.get("url", "")
    topic = request.form.get("topic", "")
    urls = []
    if raw_urls:
        for part in raw_urls.replace("\n", ",").split(","):
            cleaned = part.strip()
            if cleaned:
                urls.append(cleaned)
    
    # Validate input
    if not file and not urls:
        return jsonify({"error": "Either file or url must be provided"}), 400
    
    # Use token as user_id for now (can be enhanced later with proper user management)
    user_id = token[:16] if token else "default_user"
    
    try:
        package = process_package(file=file, urls=urls, topic=topic, user_id=user_id)
        data_store.save_package(package)
        return (
            jsonify(
                {
                    "packageId": package["id"],
                    "status": "completed",
                }
            ),
            201,
        )
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@bp.route("", methods=["GET"])
def list_packages():
    token = get_token_from_request()
    if not validate_token(token):
        return jsonify({"error": "Unauthorized"}), 401

    packages = data_store.list_packages()
    metadata = [
        {
            "id": pkg["id"],
            "title": pkg.get("title"),
            "topic": pkg.get("topic"),
            "createdAt": pkg.get("createdAt"),
            "slideCount": len(pkg.get("slides", [])),
            "quizCount": len(pkg.get("quiz", [])),
            "flashcardCount": len(pkg.get("flashcards", [])),
        }
        for pkg in packages
    ]
    return jsonify({"packages": metadata})


@bp.route("/<package_id>", methods=["GET"])
def get_package(package_id: str):
    """
    Get package metadata.
    
    GET /api/packages/<id>
    Response: { "id": "<id>", "title": "...", "topic": "...", ... }
    """
    token = get_token_from_request()
    if not validate_token(token):
        return jsonify({"error": "Unauthorized"}), 401
    
    package = data_store.get_package(package_id)
    if not package:
        return jsonify({"error": "Package not found"}), 404
    return jsonify(package)


@bp.route("/<package_id>/slides", methods=["GET"])
def get_slides(package_id: str):
    """Get all slides for a package."""
    token = get_token_from_request()
    if not validate_token(token):
        return jsonify({"error": "Unauthorized"}), 401
    
    package = data_store.get_package(package_id)
    if not package:
        return jsonify({"error": "Package not found"}), 404
    return jsonify({"slides": package.get("slides", [])})


@bp.route("/<package_id>/quiz", methods=["GET"])
def get_quiz(package_id: str):
    """Get quiz questions for a package."""
    token = get_token_from_request()
    if not validate_token(token):
        return jsonify({"error": "Unauthorized"}), 401
    
    package = data_store.get_package(package_id)
    if not package:
        return jsonify({"error": "Package not found"}), 404
    return jsonify({"questions": package.get("quiz", [])})


@bp.route("/<package_id>/flashcards", methods=["GET"])
def get_flashcards(package_id: str):
    """Get flashcards for a package."""
    token = get_token_from_request()
    if not validate_token(token):
        return jsonify({"error": "Unauthorized"}), 401
    
    package = data_store.get_package(package_id)
    if not package:
        return jsonify({"error": "Package not found"}), 404
    return jsonify({"flashcards": package.get("flashcards", [])})


@bp.route("/<package_id>/quiz/answer", methods=["POST"])
def submit_quiz_answer(package_id: str):
    token = get_token_from_request()
    if not validate_token(token):
        return jsonify({"error": "Unauthorized"}), 401

    package = data_store.get_package(package_id)
    if not package:
        return jsonify({"error": "Package not found"}), 404

    payload = request.get_json(force=True)
    question_id = payload.get("questionId")
    chosen_index = payload.get("chosenIndex")

    question = next((q for q in package.get("quiz", []) if q["id"] == question_id), None)
    if not question:
        return jsonify({"error": "Question not found"}), 404

    correct = chosen_index == question["correctIndex"]
    package["progress"]["quizResults"].append(
        {
            "questionId": question_id,
            "correct": correct,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )
    data_store.update_package(package_id, package)

    return jsonify(
        {
            "correct": correct,
            "correctIndex": question["correctIndex"],
            "explanation": question["explanation"],
        }
    )


@bp.route("/<package_id>/flashcards/progress", methods=["POST"])
def update_flashcard_progress(package_id: str):
    token = get_token_from_request()
    if not validate_token(token):
        return jsonify({"error": "Unauthorized"}), 401

    package = data_store.get_package(package_id)
    if not package:
        return jsonify({"error": "Package not found"}), 404

    payload = request.get_json(force=True)
    card_id = payload.get("cardId")
    status = payload.get("status", "learning")

    stats = package["progress"]["flashcardStats"]
    stats = [stat for stat in stats if stat["cardId"] != card_id]
    stats.append({"cardId": card_id, "status": status})
    package["progress"]["flashcardStats"] = stats
    data_store.update_package(package_id, package)

    return jsonify({"status": "ok"})


@bp.route("/<package_id>/quiz/submit", methods=["POST"])
def submit_quiz_results(package_id: str):
    """
    Submit complete quiz results and update user learning analytics.
    
    POST /api/packages/<id>/quiz/submit
    Body: {
        "userId": "user123",
        "topic": "Binary Trees",
        "results": [
            {"questionId": "q1", "correct": true},
            {"questionId": "q2", "correct": false},
            ...
        ]
    }
    """
    token = get_token_from_request()
    if not validate_token(token):
        return jsonify({"error": "Unauthorized"}), 401

    package = data_store.get_package(package_id)
    if not package:
        return jsonify({"error": "Package not found"}), 404

    payload = request.get_json(force=True)
    user_id = payload.get("userId", "default_user")
    topic = payload.get("topic") or package.get("topic", "General Topic")
    results = payload.get("results", [])
    
    if not results:
        return jsonify({"error": "No quiz results provided"}), 400
    
    # Calculate performance
    correct = sum(1 for r in results if r.get("correct", False))
    total = len(results)
    
    # Store quiz performance in Redis
    from services.redis_memory_service import redis_memory_service
    
    try:
        redis_memory_service.store_quiz_performance(user_id, topic, correct, total)
        
        return jsonify({
            "status": "success",
            "correct": correct,
            "total": total,
            "accuracy": correct / total if total > 0 else 0,
            "message": "Quiz results stored successfully"
        })
    except Exception as e:
        return jsonify({"error": f"Failed to store quiz results: {str(e)}"}), 500

