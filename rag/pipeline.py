
from rag.analyzer import analyze_ticket
from rag.retriever import retrieve_documents


def build_context(ticket, top_k=3):
    """
    Analyse a support ticket, retrieve relevant
    knowledge-base articles, and build context
    for the LLM.

    Returns:
        A dictionary containing ticket analysis,
        retrieved articles, context, and status.
    """

    # Step 1: Analyse the ticket
    analysis = analyze_ticket(ticket)

    # Step 2: Retrieve relevant knowledge-base articles
    retrieved_articles = retrieve_documents(
        analysis["search_query"],
        top_k=top_k
    )

    # Step 3: Check whether relevant knowledge exists
    if not retrieved_articles:
        return {
            "status": "INSUFFICIENT_KNOWLEDGE",
            "analysis": analysis,
            "retrieved_articles": [],
            "context": ""
        }

    # Step 4: Build context from retrieved articles
    context_parts = []

    for article in retrieved_articles:

        article_context = f"""
Article ID: {article['id']}
Title: {article['title']}
Category: {article['category']}
Relevance Score: {article['similarity_score']}

Content:
{article['content']}
"""

        context_parts.append(article_context.strip())

    combined_context = "\n\n".join(context_parts)

    # Step 5: Return all information
    return {
        "status": "KNOWLEDGE_FOUND",
        "analysis": analysis,
        "retrieved_articles": retrieved_articles,
        "context": combined_context
    }


if __name__ == "__main__":

    sample_ticket = {
        "title": "VPN Connection Failure",
        "description": (
            "I cannot connect to the company VPN. "
            "The connection keeps failing when I try "
            "to access the company network."
        ),
        "category": "VPN"
    }

    result = build_context(sample_ticket)

    print("\nSUPPORTPILOT RAG PIPELINE")
    print("=" * 50)

    print("\nStatus:", result["status"])

    print("\nExtracted Keywords:")
    print(result["analysis"]["keywords"])

    print("\nRetrieved Articles:")

    for article in result["retrieved_articles"]:
        print(
            article["id"],
            "-",
            article["title"],
            "- Score:",
            article["similarity_score"]
        )

    print("\nGENERATED CONTEXT")
    print("=" * 50)
    print(result["context"])
