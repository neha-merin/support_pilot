import time

from flask import Flask, request, jsonify, render_template

from classifier import process_ticket

from database import (
    create_table,
    save_ticket,
    get_all_tickets,
    get_ticket_by_id,
    save_resolution,
    record_resolution_run,
    get_resolution_metrics
)

from rag.pipeline import build_context
from rag.generator import generate_resolution


# ==========================================
# 1. INITIALIZE FLASK APPLICATION
# ==========================================

app = Flask(__name__)

create_table()

MIN_RELEVANCE = 0.30


# ==========================================
# 2. HOME ROUTE
# ==========================================

@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


# ==========================================
# 3. SUBMIT AND PROCESS TICKET
# ==========================================

@app.route("/ticket", methods=["POST"])
def create_ticket():

    data = request.get_json(silent=True)

    if data is None:
        data = request.form

    employee_name = data.get("employee_name", "").strip()
    email = data.get("email", "").strip()
    title = data.get("title", "").strip()
    description = data.get("description", "").strip()

    if not all([employee_name, email, title, description]):
        return jsonify({
            "error": "All fields are required"
        }), 400

    try:
        result = process_ticket(description)

        category = result["category"]
        severity = result["severity"]
        business_impact = result["business_impact"]
        priority = result["priority"]

        ticket_id = save_ticket(
            employee_name=employee_name,
            email=email,
            title=title,
            description=description,
            category=category,
            severity=severity,
            business_impact=business_impact,
            priority=priority
        )

        return jsonify({
            "message": "Ticket submitted successfully",
            "ticket_id": ticket_id,
            "employee_name": employee_name,
            "title": title,
            "description": description,
            "category": category,
            "severity": severity,
            "business_impact": business_impact,
            "priority": priority,
            "status": "Open"
        }), 201

    except FileNotFoundError:
        return jsonify({
            "error": "Trained classification model not found. Train the model first."
        }), 500

    except Exception:
        app.logger.exception("Ticket processing failed")

        return jsonify({
            "error": "Unable to process ticket"
        }), 500


# ==========================================
# 4. GET ALL TICKETS
# ==========================================

@app.route("/tickets", methods=["GET"])
def view_tickets():

    tickets = get_all_tickets()

    return jsonify({
        "total_tickets": len(tickets),
        "tickets": tickets
    })


# ==========================================
# 5. GET TICKET BY ID
# ==========================================

@app.route("/ticket/<int:ticket_id>", methods=["GET"])
def view_ticket(ticket_id):

    ticket = get_ticket_by_id(ticket_id)

    if ticket is None:
        return jsonify({
            "error": "Ticket not found"
        }), 404

    return jsonify(ticket)


# ==========================================
# 6. GENERATE AI TICKET RESOLUTION
# ==========================================

@app.route("/ticket/<int:ticket_id>/resolve", methods=["POST"])
def resolve_ticket(ticket_id):

    start_time = time.perf_counter()

    retrieved_articles = []
    generation_success = False
    ticket = None

    try:
        # Step 1: Retrieve ticket
        ticket = get_ticket_by_id(ticket_id)

        if ticket is None:
            return jsonify({
                "error": "Ticket not found"
            }), 404

        # Step 2: Prepare ticket information
        ticket_input = {
            "title": ticket["title"],
            "description": ticket["description"],
            "category": ticket["category"],
            "priority": ticket["priority"]
        }

        # Step 3: Retrieve knowledge and build context
        rag_result = build_context(ticket_input)

        retrieved_articles = rag_result.get(
            "retrieved_articles", []
        )

        relevant_count = sum(
            1
            for article in retrieved_articles
            if float(article.get("similarity_score", 0)) >= MIN_RELEVANCE
        )

        # Step 4: Generate resolution
        resolution_result = generate_resolution(
            ticket_input,
            rag_result
        )

        generation_success = (
            resolution_result.get("status") == "RESOLUTION_GENERATED"
        )

        # Step 5: Save resolution
        save_resolution(
            ticket_id=ticket_id,
            resolution=resolution_result["resolution"],
            resolution_status=resolution_result["status"],
            sources=resolution_result["sources"],
            model=resolution_result["model"]
        )

        # Step 6: Calculate duration and record metrics
        elapsed = time.perf_counter() - start_time

        record_resolution_run(
            ticket_id=ticket_id,
            retrieved_count=len(retrieved_articles),
            relevant_count=relevant_count,
            generation_success=generation_success,
            response_time_seconds=elapsed
        )

        # Step 7: Return complete response for dashboard
        return jsonify({
            "message": "AI resolution process completed",
            "ticket_id": ticket_id,
            "ticket_title": ticket["title"],
            "rag_status": rag_result["status"],
            "resolution_status": resolution_result["status"],
            "resolution": resolution_result["resolution"],
            "sources": resolution_result["sources"],
            "model": resolution_result["model"],
            "search_query": rag_result.get(
                "analysis", {}
            ).get("search_query", ""),
            "retrieved_articles": retrieved_articles,
            "response_time_seconds": round(elapsed, 3)
        }), 200

    except Exception:
        elapsed = time.perf_counter() - start_time

        # Record failed attempts too, so the success rate is meaningful
        if ticket is not None:
            try:
                relevant_count = sum(
                    1
                    for article in retrieved_articles
                    if float(article.get("similarity_score", 0)) >= MIN_RELEVANCE
                )

                record_resolution_run(
                    ticket_id=ticket_id,
                    retrieved_count=len(retrieved_articles),
                    relevant_count=relevant_count,
                    generation_success=False,
                    response_time_seconds=elapsed
                )
            except Exception:
                app.logger.exception("Unable to record failed RAG attempt")

        app.logger.exception(
            "AI resolution generation failed for ticket %s",
            ticket_id
        )

        return jsonify({
            "error": "Unable to generate and save ticket resolution. Please check the application logs."
        }), 500


# ==========================================
# 7. RAG PERFORMANCE METRICS
# ==========================================

@app.route("/metrics", methods=["GET"])
def view_metrics():

    try:
        metrics = get_resolution_metrics()
        return jsonify(metrics), 200

    except Exception:
        app.logger.exception("Unable to retrieve RAG metrics")

        return jsonify({
            "error": "Unable to retrieve performance metrics"
        }), 500


# ==========================================
# 8. RUN FLASK APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(debug=True)