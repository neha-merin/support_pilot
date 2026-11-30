
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Knowledge base file
KNOWLEDGE_BASE_PATH = BASE_DIR / "data" / "knowledge_base.json"

# Minimum relevance score
MIN_RELEVANCE_SCORE = 0.30


def load_knowledge_base():
    """
    Load knowledge-base articles from the JSON file.
    """

    with open(
        KNOWLEDGE_BASE_PATH,
        "r",
        encoding="utf-8"
    ) as file:
        knowledge_base = json.load(file)

    if not isinstance(knowledge_base, list):
        raise ValueError("Knowledge base must contain a list of articles.")

    return knowledge_base


def prepare_document_text(document):
    """
    Combine article title, category, keywords,
    and content into searchable text.
    """

    keywords = document.get("keywords", [])

    if not isinstance(keywords, list):
        keywords = []

    return " ".join([
        str(document.get("title", "")),
        str(document.get("category", "")),
        " ".join(str(keyword) for keyword in keywords),
        str(document.get("content", ""))
    ])


def retrieve_documents(query, top_k=3, min_score=MIN_RELEVANCE_SCORE):
    """
    Retrieve the most relevant knowledge-base articles
    using TF-IDF and cosine similarity.

    Parameters:
        query: Ticket search query.
        top_k: Maximum number of articles to return.
        min_score: Minimum cosine similarity score.

    Returns:
        A list of relevant articles with similarity scores.
        Returns an empty list if no relevant article is found.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    if not 0 <= min_score <= 1:
        raise ValueError("min_score must be between 0 and 1.")

    # Load articles
    documents = load_knowledge_base()

    if not documents:
        return []

    # Prepare searchable text for every article
    document_texts = [
        prepare_document_text(document)
        for document in documents
    ]

    # Create TF-IDF vectors
    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    document_vectors = vectorizer.fit_transform(document_texts)

    # Convert ticket query into a TF-IDF vector
    query_vector = vectorizer.transform([query])

    # Calculate cosine similarity
    similarity_scores = cosine_similarity(
        query_vector,
        document_vectors
    ).flatten()

    # Rank articles by similarity score
    ranked_indices = similarity_scores.argsort()[::-1]

    results = []

    for index in ranked_indices:

        score = float(similarity_scores[index])

        # Ignore articles below the relevance threshold
        if score < min_score:
            continue

        article = documents[index].copy()

        article["similarity_score"] = round(score, 4)

        results.append(article)

        if len(results) >= top_k:
            break

    return results


if __name__ == "__main__":

    sample_query = (
        "VPN connection failing. "
        "Unable to access company network."
    )

    retrieved_articles = retrieve_documents(sample_query)

    print("\nKNOWLEDGE RETRIEVAL RESULTS")
    print("=" * 45)

    if not retrieved_articles:
        print("INSUFFICIENT_KNOWLEDGE")

    for article in retrieved_articles:
        print("\nArticle ID:", article["id"])
        print("Title:", article["title"])
        print("Category:", article["category"])
        print("Similarity:", article["similarity_score"])
