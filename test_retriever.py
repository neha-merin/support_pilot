
from rag.retriever import retrieve_documents


def test_vpn_retrieval():

    query = (
        "VPN connection is failing. "
        "Cannot access company network."
    )

    results = retrieve_documents(query)

    print("\nVPN RETRIEVAL TEST")
    print("=" * 40)

    assert len(results) > 0, "No relevant articles retrieved!"

    for article in results:
        print(
            article["id"],
            "-",
            article["title"],
            "- Score:",
            article["similarity_score"]
        )

    assert results[0]["category"].lower() == "vpn", (
        "Expected VPN article to rank first."
    )

    print("\nVPN retrieval test passed!")


def test_unrelated_query():

    query = "How do I bake a chocolate cake?"

    results = retrieve_documents(query)

    print("\nUNRELATED QUERY TEST")
    print("=" * 40)

    assert results == [], (
        "Unrelated query should not retrieve relevant articles."
    )

    print("Insufficient knowledge correctly identified!")


if __name__ == "__main__":
    test_vpn_retrieval()
    test_unrelated_query()
