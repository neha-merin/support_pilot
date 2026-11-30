
from rag.pipeline import build_context


def test_pipeline():

    ticket = {
        "title": "VPN Connection Failure",
        "description": (
            "I cannot connect to the company VPN. "
            "The VPN connection keeps failing."
        ),
        "category": "VPN"
    }

    result = build_context(ticket)

    print("\nRAG PIPELINE TEST")
    print("=" * 45)

    print("Status:", result["status"])

    assert result["status"] == "KNOWLEDGE_FOUND"
    assert len(result["retrieved_articles"]) > 0
    assert result["context"].strip()

    print("\nRetrieved Articles:")

    for article in result["retrieved_articles"]:
        print("-", article["title"])

    print("\nContext successfully generated!")
    print("\nPipeline test passed!")


if __name__ == "__main__":
    test_pipeline()
