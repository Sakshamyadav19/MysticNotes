"""Topic analysis utilities."""
from __future__ import annotations

import re
from typing import Iterable, Optional


def infer_topic(
    provided_topic: Optional[str],
    text_segments: Iterable[str],
    urls: Iterable[str],
) -> str:
    """
    Combine all inputs to guess the topic the user cares about.

    Priority:
        1. Explicit topic from user
        2. First significant heading/line from uploaded text
        3. Keywords derived from URL slugs/hosts
    """
    if provided_topic and provided_topic.strip():
        return provided_topic.strip()

    for segment in text_segments:
        if not segment:
            continue
        first_line = segment.strip().split("\n")[0]
        first_line = re.sub(r"[^a-zA-Z0-9\s\-|:&]", "", first_line).strip()
        if first_line:
            return first_line[:80]

    for url in urls:
        if not url:
            continue
        slug = url.split("//")[-1]
        slug = slug.replace("www.", "")
        slug = re.sub(r"[^\w\s-]", " ", slug)
        if slug:
            return slug[:80]

    return "General Topic"
