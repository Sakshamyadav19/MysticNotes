"""Sanity Content Lake integration utilities."""
from __future__ import annotations

import math
import uuid
from typing import Dict, Iterable, List

import requests

from config import Config


class SanityService:
    """Minimal HTTP client for Sanity mutations."""

    def __init__(self) -> None:
        self.project_id = Config.SANITY_PROJECT_ID
        self.dataset = Config.SANITY_DATASET
        self.api_version = Config.SANITY_API_VERSION
        self.token = Config.SANITY_API_TOKEN
        self.base_url = (
            f"https://{self.project_id}.api.sanity.io/v{self.api_version}/data/mutate/{self.dataset}"
        )
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.token}",
            }
        )

    def upload_image_from_url(self, image_url: str) -> str:
        """Download image from URL and upload to Sanity. Returns asset ID."""
        if not image_url or not self.token:
            return None
            
        try:
            # 1. Download image
            print(f"[Sanity] Downloading image from {image_url[:50]}...")
            img_resp = requests.get(image_url, timeout=30)
            img_resp.raise_for_status()
            content_type = img_resp.headers.get("content-type", "image/jpeg")
            
            # 2. Upload to Sanity
            upload_url = f"https://{self.project_id}.api.sanity.io/v{self.api_version}/assets/images/{self.dataset}"
            
            headers = {
                "Authorization": f"Bearer {self.token}",
                "Content-Type": content_type
            }
            
            print(f"[Sanity] Uploading asset...")
            upload_resp = requests.post(
                upload_url, 
                headers=headers, 
                data=img_resp.content,
                params={"filename": f"generated-{uuid.uuid4()}.jpg"}
            )
            upload_resp.raise_for_status()
            
            asset_doc = upload_resp.json()
            asset_id = asset_doc.get("document", {}).get("_id")
            print(f"[Sanity] Asset uploaded: {asset_id}")
            return asset_id
            
        except Exception as e:
            print(f"[Sanity] Failed to upload image: {e}")
            return None

    def mutate(self, mutations: List[Dict]) -> None:
        """Send mutations in chunks of 100 (Sanity limit)."""
        if not self.token:
            # Skip silently if token not configured.
            print("[Sanity] Missing API token; skipping sync.")
            return

        chunk_size = 100
        total_chunks = math.ceil(len(mutations) / chunk_size) or 1
        for chunk_index in range(total_chunks):
            chunk = mutations[chunk_index * chunk_size : (chunk_index + 1) * chunk_size]
            if not chunk:
                continue
            response = self.session.post(self.base_url, json={"mutations": chunk})
            if not response.ok:
                raise RuntimeError(
                    f"[Sanity] Mutation failed ({response.status_code}): {response.text}"
                )

    def sync_study_package(self, package: Dict) -> None:
        """Create/update Study Package and related docs."""
        package_id = f"studyPackage.{package['id']}"

        delete_query_mutations = [
            {"delete": {"query": f'*[_type == "slide" && package._ref == "{package_id}"]'}},
            {"delete": {"query": f'*[_type == "quizQuestion" && package._ref == "{package_id}"]'}},
            {"delete": {"query": f'*[_type == "flashcard" && package._ref == "{package_id}"]'}},
        ]

        self.mutate(delete_query_mutations)

        slide_refs: List[Dict[str, str]] = []
        slide_mutations: List[Dict] = []
        for idx, slide in enumerate(package.get("slides", [])):
            slide_id = f"slide.{package['id']}.{idx}"
            slide_refs.append({"_type": "reference", "_ref": slide_id, "_key": str(uuid.uuid4())})
            
            # Handle Image Upload
            image_asset_ref = None
            if slide.get("imageUrl"):
                # Check if it's already a Sanity URL to avoid re-uploading
                if "cdn.sanity.io" not in slide["imageUrl"]:
                    asset_id = self.upload_image_from_url(slide["imageUrl"])
                    if asset_id:
                        image_asset_ref = {
                            "_type": "image",
                            "asset": {"_type": "reference", "_ref": asset_id}
                        }
                        
                        # Update the slide's imageUrl to the Sanity CDN URL
                        # Asset ID format: image-<hash>-<width>x<height>-<extension>
                        try:
                            _, _, dimensions, extension = asset_id.split("-")
                            sanity_url = f"https://cdn.sanity.io/images/{self.project_id}/{self.dataset}/{asset_id[6:]}-{dimensions}.{extension}"
                            # The asset_id[6:] removes 'image-' prefix. Wait, the format is:
                            # https://cdn.sanity.io/images/<projectId>/<dataset>/<hash>-<width>x<height>.<extension>
                            # asset_id is like: image-53...-1920x1080-jpg
                            # We need: 53...-1920x1080.jpg
                            
                            filename = f"{asset_id[6:]}".replace(f"-{extension}", f".{extension}")
                            sanity_url = f"https://cdn.sanity.io/images/{self.project_id}/{self.dataset}/{filename}"
                            
                            slide["imageUrl"] = sanity_url
                            print(f"[Sanity] Updated slide image URL to: {sanity_url}")
                        except Exception as e:
                            print(f"[Sanity] Failed to construct CDN URL: {e}")
            
            slide_doc = {
                "_id": slide_id,
                "_type": "slide",
                "title": slide.get("title") or f"Slide {idx + 1}",
                "body": slide.get("body", ""),
                "bulletPoints": slide.get("bulletPoints", []),
                "callout": slide.get("callout"),
                "slideImage": {
                    "promptForImage": slide.get("imagePrompt", "")
                },
                "order": idx,
                "package": {"_type": "reference", "_ref": package_id},
            }
            
            if image_asset_ref:
                slide_doc["slideImage"]["image"] = image_asset_ref
                
            slide_mutations.append({"createOrReplace": slide_doc})

        quiz_refs: List[Dict[str, str]] = []
        quiz_mutations: List[Dict] = []
        for idx, question in enumerate(package.get("quiz", [])):
            question_id = f"quizQuestion.{package['id']}.{idx}"
            quiz_refs.append({"_type": "reference", "_ref": question_id, "_key": str(uuid.uuid4())})
            quiz_mutations.append(
                {
                    "createOrReplace": {
                        "_id": question_id,
                        "_type": "quizQuestion",
                        "question": question.get("question", ""),
                        "options": question.get("options", []),
                        "correctIndex": question.get("correctIndex", 0),
                        "explanation": question.get("explanation", ""),
                        "difficulty": question.get("difficulty", "medium"),
                        "package": {"_type": "reference", "_ref": package_id},
                    }
                }
            )

        flashcard_refs: List[Dict[str, str]] = []
        flashcard_mutations: List[Dict] = []
        for idx, card in enumerate(package.get("flashcards", [])):
            card_id = f"flashcard.{package['id']}.{idx}"
            flashcard_refs.append({"_type": "reference", "_ref": card_id, "_key": str(uuid.uuid4())})
            flashcard_mutations.append(
                {
                    "createOrReplace": {
                        "_id": card_id,
                        "_type": "flashcard",
                        "front": card.get("front", ""),
                        "back": card.get("back", ""),
                        "tags": card.get("tags", []),
                        "package": {"_type": "reference", "_ref": package_id},
                    }
                }
            )

        package_doc = {
            "_id": package_id,
            "_type": "studyPackage",
            "title": package.get("title", "Untitled Package"),
            "topic": package.get("topic"),
            "summary": package.get("summary"),
            "slug": {"_type": "slug", "current": package.get("id")},
            "createdAt": package.get("createdAt"),
            "slides": slide_refs,
            "quizQuestions": quiz_refs,
            "flashcards": flashcard_refs,
            "metadata": package.get("metadata"),
        }

        self.mutate(
            [{"createOrReplace": package_doc}]
            + slide_mutations
            + quiz_mutations
            + flashcard_mutations
        )

    def bootstrap_existing_packages(self) -> None:
        """Sync existing JSON packages to Sanity so Studio shows historical data."""
        if not self.token:
            return
        try:
            from utils import data_store
        except Exception as exc:  # noqa: BLE001
            print(f"[Sanity] Unable to bootstrap packages: {exc}")
            return

        for package in data_store.list_packages():
            try:
                self.sync_study_package(package)
            except Exception as sync_exc:  # noqa: BLE001
                print(f"[Sanity] Failed to sync package {package.get('id')}: {sync_exc}")


sanity_service = SanityService()
try:
    sanity_service.bootstrap_existing_packages()
except Exception as exc:  # noqa: BLE001
    print(f"[Sanity] bootstrap error: {exc}")


