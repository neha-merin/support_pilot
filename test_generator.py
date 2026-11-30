
from rag.pipeline import build_context
from rag.generator import generate_resolution


def test_groq_generator():

    ticket = {
        "title": "VPN Connection Failure",
        "description": (
            "I cannot connect to the company VPN. "
            "The connection keeps failing when I try "
            "to access the company network."
        ),
        "category": "VPN"
    }

    # Build RAG context
    rag_result = build_context(ticket)

    print("\nGROQ GENERATOR TEST")
    print("=" * 50)

    print("RAG Status:", rag_result["status"])

    # Generate AI resolution
    result = generate_resolution(ticket, rag_result)

    print("\nGeneration Status:", result["status"])
    print("Model:", result["model"])

    print("\nSources:", result["sources"])

    print("\nAI GENERATED RESOLUTION")
    print("=" * 50)

    print(result["resolution"])

    assert result["status"] == "RESOLUTION_GENERATED"
    assert result["resolution"].strip()

    print("\nGroq integration test passed!")


if __name__ == "__main__":
    test_groq_generator()
