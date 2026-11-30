
import re
from collections import Counter


# Common words that do not contribute much to ticket analysis
STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were",
    "am", "be", "been", "being", "to", "of", "in",
    "on", "at", "for", "from", "with", "and", "or",
    "but", "if", "then", "than", "this", "that",
    "these", "those", "it", "its", "i", "we", "you",
    "he", "she", "they", "my", "our", "your",
    "me", "us", "them", "do", "does", "did",
    "have", "has", "had", "can", "could", "would",
    "should", "will", "not", "no", "please",
    "help", "need", "want", "getting", "get"
}


def clean_text(text):
    """
    Convert text into lowercase words and remove
    unnecessary symbols and extra whitespace.
    """

    text = str(text).lower()

    # Keep letters, numbers, spaces, hyphens and apostrophes
    text = re.sub(r"[^a-z0-9\s'-]", " ", text)

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text


def extract_keywords(text, max_keywords=10):
    """
    Extract important keywords from ticket text.

    Stop words are removed and the remaining words
    are ranked by frequency.
    """

    cleaned_text = clean_text(text)

    words = re.findall(
        r"[a-z0-9]+(?:[-'][a-z0-9]+)*",
        cleaned_text
    )

    meaningful_words = [
        word for word in words
        if word not in STOP_WORDS and len(word) > 1
    ]

    word_counts = Counter(meaningful_words)

    keywords = [
        word
        for word, count in word_counts.most_common(max_keywords)
    ]

    return keywords


def analyze_ticket(ticket):
    """
    Analyse a support ticket and prepare it for
    Knowledge Base retrieval.

    Expected input:
    {
        "title": "...",
        "description": "...",
        "category": "..."
    }

    Returns:
    - original ticket text
    - cleaned text
    - extracted keywords
    - search query
    - ticket category
    """

    if not isinstance(ticket, dict):
        raise TypeError("Ticket must be provided as a dictionary.")

    title = ticket.get("title", "")
    description = ticket.get("description", "")
    category = ticket.get("category", "")

    if not str(title).strip() and not str(description).strip():
        raise ValueError("Ticket title and description cannot both be empty.")

    # Combine title and description for keyword extraction
    ticket_text = f"{title} {description}".strip()

    # Clean the ticket text
    cleaned_text = clean_text(ticket_text)

    # Extract important keywords
    keywords = extract_keywords(ticket_text)

    # Prepare the search query
    search_parts = [
        str(category).strip(),
        str(title).strip(),
        str(description).strip()
    ]

    search_query = clean_text(
        " ".join(part for part in search_parts if part)
    )

    return {
        "ticket_text": ticket_text,
        "cleaned_text": cleaned_text,
        "keywords": keywords,
        "search_query": search_query,
        "category": str(category).strip()
    }
