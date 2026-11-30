
import csv
import os

from rag.retriever import retrieve_documents


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TEST_FILE = os.path.join(
    BASE_DIR,
    "data",
    "retrieval_test.csv"
)

RELEVANCE_THRESHOLD = 0.30
TOP_K = 3


# ==========================================
# LOAD TEST DATA
# ==========================================

def load_test_data():

    test_cases = []

    if not os.path.exists(TEST_FILE):
        raise FileNotFoundError(
            f"Dataset not found: {TEST_FILE}"
        )

    with open(
        TEST_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file, delimiter=",")

        if not reader.fieldnames:
            raise ValueError(
                "CSV has no header. Check retrieval_test.csv."
            )

        # Normalize headers
        reader.fieldnames = [
            name.strip().lower()
            for name in reader.fieldnames
        ]

        print("CSV columns detected:", reader.fieldnames)

        required = [
            "query",
            "expected_document_id"
        ]

        if not all(column in reader.fieldnames for column in required):
            raise ValueError(
                f"Expected columns: {required}. "
                f"Found: {reader.fieldnames}"
            )

        for row in reader:

            query = (row.get("query") or "").strip()

            expected_id = (
                row.get("expected_document_id") or ""
            ).strip()

            if query and expected_id:
                test_cases.append({
                    "query": query,
                    "expected_document_id": expected_id
                })

    if not test_cases:
        raise ValueError(
            "No valid test rows found in the CSV."
        )

    return test_cases


# ==========================================
# GET DOCUMENT SCORE
# ==========================================

def get_score(document):

    score = document.get(
        "similarity_score",
        document.get("score", 0)
    )

    try:
        return float(score)
    except (TypeError, ValueError):
        return 0.0


# ==========================================
# RUN RETRIEVAL EVALUATION
# ==========================================

def evaluate_retrieval():

    test_cases = load_test_data()

    total_queries = len(test_cases)

    relevant_queries = 0
    unrelated_queries = 0

    top1_correct = 0
    hit_at_3 = 0
    correctly_rejected = 0

    print("\n" + "=" * 60)
    print("SUPPORTPILOT RAG EVALUATION")
    print("=" * 60)

    print("Total test cases:", total_queries)

    for index, test_case in enumerate(test_cases, start=1):

        query = test_case["query"]
        expected_id = test_case["expected_document_id"]

        print("\n" + "-" * 60)
        print(f"TEST CASE {index}/{total_queries}")
        print("Query:", query)
        print("Expected:", expected_id)

        # Retrieve documents
        results = retrieve_documents(
            query,
            top_k=TOP_K
        )

        if results is None:
            results = []

        # Apply relevance threshold
        relevant_results = [
            document
            for document in results
            if get_score(document) >= RELEVANCE_THRESHOLD
        ]

        retrieved_ids = [
            document["id"]
            for document in relevant_results
        ]

        print("Retrieved:", retrieved_ids)

        # Unrelated query
        if expected_id.upper() == "NONE":

            unrelated_queries += 1

            if not relevant_results:

                correctly_rejected += 1
                print("Result: CORRECTLY REJECTED")

            else:

                print("Result: INCORRECT RETRIEVAL")

        # Relevant query
        else:

            relevant_queries += 1

            if retrieved_ids and retrieved_ids[0] == expected_id:

                top1_correct += 1
                print("Top-1: CORRECT")

            else:

                print("Top-1: INCORRECT")

            if expected_id in retrieved_ids:

                hit_at_3 += 1
                print("Hit@3: YES")

            else:

                print("Hit@3: NO")

        # Display scores
        for document in relevant_results:

            print(
                f"{document['id']} - "
                f"{document['title']} "
                f"(Score: {get_score(document):.4f})"
            )

    # ======================================
    # CALCULATE METRICS
    # ======================================

    top1_accuracy = (
        top1_correct / relevant_queries * 100
        if relevant_queries else 0
    )

    hit_at_3_accuracy = (
        hit_at_3 / relevant_queries * 100
        if relevant_queries else 0
    )

    rejection_accuracy = (
        correctly_rejected / unrelated_queries * 100
        if unrelated_queries else 0
    )

    overall_accuracy = (
        (top1_correct + correctly_rejected)
        / total_queries * 100
        if total_queries else 0
    )

    # ======================================
    # DISPLAY RESULTS
    # ======================================

    print("\n")
    print("=" * 60)
    print("RAG EVALUATION RESULTS")
    print("=" * 60)

    print("Total Queries:", total_queries)
    print("Relevant Queries:", relevant_queries)
    print("Unrelated Queries:", unrelated_queries)

    print("\nRETRIEVAL METRICS")

    print(f"Top-1 Accuracy: {top1_accuracy:.2f}%")
    print(f"Hit@3: {hit_at_3_accuracy:.2f}%")
    print(f"Rejection Accuracy: {rejection_accuracy:.2f}%")
    print(f"Overall Accuracy: {overall_accuracy:.2f}%")

    print("\nMinimum Relevance Threshold:", RELEVANCE_THRESHOLD)

    print("=" * 60)

    return {
        "total_queries": total_queries,
        "top1_accuracy": top1_accuracy,
        "hit_at_3": hit_at_3_accuracy,
        "rejection_accuracy": rejection_accuracy,
        "overall_accuracy": overall_accuracy
    }


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    try:
        evaluate_retrieval()
        print("\nEvaluation completed successfully!")

    except Exception as error:
        print("\nRAG evaluation failed!")
        print("Error:", error)
