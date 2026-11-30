
import time
import statistics

from rag.pipeline import build_context
from rag.generator import generate_resolution


# ==========================================
# CONFIGURATION
# ==========================================

NUMBER_OF_TESTS = 3


# ==========================================
# SAMPLE SUPPORT TICKETS
# ==========================================

TEST_TICKETS = [
    {
        "title": "VPN Connection Failure",
        "description": (
            "I cannot connect to the company VPN. "
            "The connection keeps failing when I try "
            "to access the company network."
        ),
        "category": "VPN"
    },
    {
        "title": "Password Reset Issue",
        "description": (
            "I forgot my account password and cannot "
            "log in to my company account."
        ),
        "category": "Password"
    },
    {
        "title": "Software Application Crashing",
        "description": (
            "The software application crashes whenever "
            "I try to open it."
        ),
        "category": "Software"
    }
]


# ==========================================
# RESPONSE TIME EVALUATION
# ==========================================

def evaluate_response_time():

    response_times = []

    successful_generations = 0
    failed_generations = 0

    print("\n")
    print("=" * 60)
    print("SUPPORTPILOT GROQ RESPONSE TIME EVALUATION")
    print("=" * 60)

    print("Model: openai/gpt-oss-120b")
    print("Number of test cases:", NUMBER_OF_TESTS)

    for index in range(NUMBER_OF_TESTS):

        ticket = TEST_TICKETS[index]

        print("\n" + "-" * 60)
        print(f"TEST CASE {index + 1}/{NUMBER_OF_TESTS}")

        print("Ticket:", ticket["title"])
        print("Category:", ticket["category"])

        try:

            # Step 1: Build RAG context
            print("\nBuilding RAG context...")

            rag_result = build_context(ticket)

            if rag_result["status"] != "KNOWLEDGE_FOUND":

                failed_generations += 1

                print(
                    "Skipped: No relevant knowledge found."
                )

                continue

            print("Knowledge retrieval successful.")

            print(
                "Retrieved articles:",
                [
                    article["id"]
                    for article in rag_result["retrieved_articles"]
                ]
            )

            # Step 2: Measure Groq generation time only
            print("\nGenerating AI resolution...")

            start_time = time.perf_counter()

            result = generate_resolution(
                ticket,
                rag_result
            )

            end_time = time.perf_counter()

            elapsed_time = end_time - start_time

            # Step 3: Validate response
            if (
                result["status"] == "RESOLUTION_GENERATED"
                and result["resolution"].strip()
            ):

                successful_generations += 1

                response_times.append(elapsed_time)

                print("Generation successful!")

                print(
                    f"Response time: {elapsed_time:.2f} seconds"
                )

                print("Model:", result["model"])

                print("Sources:", result["sources"])

            else:

                failed_generations += 1

                print("Generation was not successful.")

                print("Status:", result["status"])

        except Exception as error:

            failed_generations += 1

            print("Test failed:", str(error))

    # ==========================================
    # CALCULATE METRICS
    # ==========================================

    if response_times:

        average_time = statistics.mean(response_times)

        minimum_time = min(response_times)

        maximum_time = max(response_times)

        median_time = statistics.median(response_times)

    else:

        average_time = 0
        minimum_time = 0
        maximum_time = 0
        median_time = 0

    # ==========================================
    # DISPLAY RESULTS
    # ==========================================

    print("\n")
    print("=" * 60)
    print("GROQ RESPONSE TIME RESULTS")
    print("=" * 60)

    print("Total test cases:", NUMBER_OF_TESTS)

    print(
        "Successful generations:",
        successful_generations
    )

    print(
        "Failed generations:",
        failed_generations
    )

    print("\nRESPONSE TIME METRICS")

    print(
        f"Average Response Time: {average_time:.2f} seconds"
    )

    print(
        f"Minimum Response Time: {minimum_time:.2f} seconds"
    )

    print(
        f"Maximum Response Time: {maximum_time:.2f} seconds"
    )

    print(
        f"Median Response Time: {median_time:.2f} seconds"
    )

    print("=" * 60)

    return {
        "total_tests": NUMBER_OF_TESTS,
        "successful_generations": successful_generations,
        "failed_generations": failed_generations,
        "average_response_time": average_time,
        "minimum_response_time": minimum_time,
        "maximum_response_time": maximum_time,
        "median_response_time": median_time
    }


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    try:

        results = evaluate_response_time()

        print("\nResponse time evaluation completed!")

    except Exception as error:

        print("\nEvaluation failed!")
        print("Error:", error)
