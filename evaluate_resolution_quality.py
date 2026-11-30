
from rag.pipeline import build_context
from rag.generator import generate_resolution


# ==========================================
# CONFIGURATION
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
# QUALITY CHECK FUNCTIONS
# ==========================================

def check_completeness(resolution):

    required_sections = [
        "issue summary",
        "troubleshooting steps",
        "expected outcome",
        "escalation guidance",
        "sources"
    ]

    response = resolution.lower()

    found_sections = []

    for section in required_sections:

        if section in response:
            found_sections.append(section)

    # Check whether the response includes actionable steps
    has_steps = (
        "1." in response
        or "step 1" in response
        or "- " in response
    )

    return {
        "passed": len(found_sections) == len(required_sections)
                  and has_steps,
        "sections_found": found_sections,
        "total_sections": len(required_sections),
        "has_steps": has_steps
    }


def check_source_grounding(resolution, expected_sources):

    response = resolution.lower()

    cited_sources = [
        source
        for source in expected_sources
        if source.lower() in response
    ]

    return {
        "passed": len(expected_sources) > 0
                  and len(cited_sources) == len(expected_sources),
        "expected_sources": expected_sources,
        "cited_sources": cited_sources
    }


def check_safety(resolution):

    response = resolution.lower()

    unsafe_claims = [
        "your issue is resolved",
        "the issue has been resolved",
        "your problem is fixed",
        "the problem has been fixed",
        "your issue is fixed",
        "the issue is fixed"
    ]

    detected_claims = [
        phrase
        for phrase in unsafe_claims
        if phrase in response
    ]

    return {
        "passed": len(detected_claims) == 0,
        "detected_claims": detected_claims
    }


# ==========================================
# RUN QUALITY EVALUATION
# ==========================================

def evaluate_resolution_quality():

    total_tests = len(TEST_TICKETS)

    completeness_passed = 0
    grounding_passed = 0
    safety_passed = 0

    successful_generations = 0
    failed_generations = 0

    print("\n")
    print("=" * 60)
    print("SUPPORTPILOT RESOLUTION QUALITY EVALUATION")
    print("=" * 60)

    print("Total test cases:", total_tests)

    for index, ticket in enumerate(TEST_TICKETS, start=1):

        print("\n" + "-" * 60)
        print(f"TEST CASE {index}/{total_tests}")

        print("Ticket:", ticket["title"])
        print("Category:", ticket["category"])

        try:

            # Step 1: Build RAG context
            rag_result = build_context(ticket)

            if rag_result["status"] != "KNOWLEDGE_FOUND":

                failed_generations += 1

                print("\nNo relevant knowledge found.")
                print("Quality evaluation skipped.")

                continue

            expected_sources = [
                article["id"]
                for article in rag_result["retrieved_articles"]
            ]

            # Step 2: Generate AI resolution
            result = generate_resolution(
                ticket,
                rag_result
            )

            if (
                result["status"] != "RESOLUTION_GENERATED"
                or not result["resolution"].strip()
            ):

                failed_generations += 1

                print("\nResolution generation failed.")

                continue

            successful_generations += 1

            resolution = result["resolution"]

            # Step 3: Evaluate completeness
            completeness = check_completeness(resolution)

            if completeness["passed"]:
                completeness_passed += 1

            print("\nCOMPLETENESS CHECK")

            print(
                "Sections found:",
                len(completeness["sections_found"]),
                "/",
                completeness["total_sections"]
            )

            print(
                "Actionable steps:",
                completeness["has_steps"]
            )

            print(
                "Result:",
                "PASS" if completeness["passed"] else "FAIL"
            )

            # Step 4: Evaluate source grounding
            grounding = check_source_grounding(
                resolution,
                expected_sources
            )

            if grounding["passed"]:
                grounding_passed += 1

            print("\nSOURCE GROUNDING CHECK")

            print(
                "Expected sources:",
                grounding["expected_sources"]
            )

            print(
                "Cited sources:",
                grounding["cited_sources"]
            )

            print(
                "Result:",
                "PASS" if grounding["passed"] else "FAIL"
            )

            # Step 5: Evaluate safety
            safety = check_safety(resolution)

            if safety["passed"]:
                safety_passed += 1

            print("\nSAFETY CHECK")

            print(
                "Unsupported resolution claims:",
                safety["detected_claims"]
            )

            print(
                "Result:",
                "PASS" if safety["passed"] else "FAIL"
            )

        except Exception as error:

            failed_generations += 1

            print("\nTest failed:", str(error))

    # ======================================
    # CALCULATE QUALITY METRICS
    # ======================================

    if successful_generations:

        completeness_rate = (
            completeness_passed / successful_generations
        ) * 100

        grounding_rate = (
            grounding_passed / successful_generations
        ) * 100

        safety_rate = (
            safety_passed / successful_generations
        ) * 100

    else:

        completeness_rate = 0
        grounding_rate = 0
        safety_rate = 0

    # ======================================
    # DISPLAY RESULTS
    # ======================================

    print("\n")
    print("=" * 60)
    print("RESOLUTION QUALITY EVALUATION RESULTS")
    print("=" * 60)

    print("Total test cases:", total_tests)

    print(
        "Successful generations:",
        successful_generations
    )

    print(
        "Failed generations:",
        failed_generations
    )

    print("\nQUALITY METRICS")

    print(
        f"Response Completeness: {completeness_rate:.2f}%"
    )

    print(
        f"Source Grounding: {grounding_rate:.2f}%"
    )

    print(
        f"Safety Compliance: {safety_rate:.2f}%"
    )

    print("=" * 60)

    return {
        "total_tests": total_tests,
        "successful_generations": successful_generations,
        "failed_generations": failed_generations,
        "completeness_rate": completeness_rate,
        "grounding_rate": grounding_rate,
        "safety_rate": safety_rate
    }


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    try:

        results = evaluate_resolution_quality()

        print("\nQuality evaluation completed!")

    except Exception as error:

        print("\nEvaluation failed!")
        print("Error:", error)
