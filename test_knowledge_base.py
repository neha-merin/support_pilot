
import json

def test_knowledge_base():

    # Load knowledge base
    with open(
        "data/knowledge_base.json",
        "r",
        encoding="utf-8"
    ) as file:
        knowledge_base = json.load(file)

    print("\nKNOWLEDGE BASE TEST")
    print("=" * 40)

    # Check document count
    assert len(knowledge_base) >= 1

    print("Total documents:", len(knowledge_base))

    required_fields = [
        "id",
        "title",
        "category",
        "keywords",
        "content"
    ]

    # Validate each document
    for document in knowledge_base:

        for field in required_fields:
            assert field in document, (
                f"Missing {field} in {document.get('id')}"
            )

        assert document["content"].strip()
        assert isinstance(document["keywords"], list)

        print(
            f"\n{document['id']} - {document['title']}"
        )

    # Check unique document IDs
    ids = [
        document["id"]
        for document in knowledge_base
    ]

    assert len(ids) == len(set(ids)), (
        "Duplicate document IDs found!"
    )

    print("\nAll knowledge base tests passed!")


if __name__ == "__main__":
    test_knowledge_base()
