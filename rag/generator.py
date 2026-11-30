
import os

from dotenv import load_dotenv
from groq import Groq


# Load environment variables from the project root .env file
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

load_dotenv(os.path.join(BASE_DIR, ".env"))


# Groq configuration
MODEL_NAME = "openai/gpt-oss-120b"


def generate_resolution(ticket, rag_result):
    """
    Generate an AI-powered troubleshooting response
    using Groq and the retrieved knowledge-base context.

    Parameters:
        ticket: Original support ticket dictionary.
        rag_result: Output returned by build_context().

    Returns:
        Dictionary containing the generated resolution,
        model name, and source article IDs.
    """

    # Check whether relevant knowledge was retrieved
    if rag_result["status"] != "KNOWLEDGE_FOUND":
        return {
            "status": "INSUFFICIENT_KNOWLEDGE",
            "resolution": (
                "I could not find sufficiently relevant "
                "information in the knowledge base to "
                "provide a reliable resolution. "
                "Please escalate this ticket to the IT support team."
            ),
            "model": None,
            "sources": []
        }

    # Get API key
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY not found. "
            "Please configure it in your .env file."
        )

    # Create Groq client
    client = Groq(api_key=api_key)

    # Extract ticket information
    title = ticket.get("title", "")
    description = ticket.get("description", "")
    category = ticket.get("category", "")

    # Get retrieved context
    context = rag_result["context"]

    # Collect source article IDs
    sources = [
        article["id"]
        for article in rag_result["retrieved_articles"]
    ]

    # System instructions for the AI
    system_prompt = """
You are SupportPilot, an enterprise IT support resolution assistant.

Your task is to help employees resolve technical support issues.

Follow these rules carefully:

1. Use the supplied knowledge-base context as your
   primary source of information.

2. Do not invent company policies, troubleshooting
   procedures, or technical facts.

3. If the context does not contain enough information,
   clearly say that the issue requires escalation to IT support.

4. Provide clear, practical, step-by-step instructions.

5. Use simple and professional language.

6. Include relevant warnings where an action could
   affect company systems or employee data.

7. Do not request passwords, API keys, or other secrets.

8. At the end, include the IDs of the knowledge-base
   articles used under a heading called Sources.

9. Do not claim that the issue is fixed unless the
   employee has confirmed it.

Format your response using:

Issue Summary
Troubleshooting Steps
Expected Outcome
Escalation Guidance
Sources
"""

    # User prompt containing ticket and retrieved context
    user_prompt = f"""
TICKET DETAILS

Title: {title}

Category: {category}

Description:
{description}


RETRIEVED KNOWLEDGE BASE CONTEXT

{context}


Generate a troubleshooting resolution for this ticket
using the instructions and knowledge-base context above.
"""

    # Send request to Groq
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0.2,
        max_completion_tokens=1200
    )

    # Extract generated response
    resolution = response.choices[0].message.content

    return {
        "status": "RESOLUTION_GENERATED",
        "resolution": resolution,
        "model": MODEL_NAME,
        "sources": sources
    }
