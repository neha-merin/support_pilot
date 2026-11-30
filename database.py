import sqlite3
import json

DATABASE_NAME = "tickets.db"


# ==========================================
# 1. DATABASE CONNECTION
# ==========================================

def get_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# ==========================================
# 2. DATABASE MIGRATION
# ==========================================

def migrate_database(cursor):
    cursor.execute("PRAGMA table_info(tickets)")

    existing_columns = {
        column["name"] for column in cursor.fetchall()
    }

    new_columns = {
        "resolution": "TEXT",
        "resolution_status": "TEXT DEFAULT 'Not generated'",
        "resolution_sources": "TEXT",
        "resolution_model": "TEXT",
        "resolution_generated_at": "TIMESTAMP"
    }

    for column_name, column_definition in new_columns.items():
        if column_name not in existing_columns:
            cursor.execute(
                f"ALTER TABLE tickets ADD COLUMN "
                f"{column_name} {column_definition}"
            )
            print(f"Added database column: {column_name}")


# ==========================================
# 3. CREATE DATABASE TABLES
# ==========================================

def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_name TEXT NOT NULL,
            email TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT,
            severity TEXT,
            business_impact TEXT,
            priority TEXT,
            confidence REAL,
            status TEXT DEFAULT 'Open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    migrate_database(cursor)

    # Store individual RAG performance attempts
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resolution_runs (
            run_id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id INTEGER,
            retrieved_count INTEGER DEFAULT 0,
            relevant_count INTEGER DEFAULT 0,
            generation_success INTEGER DEFAULT 0,
            response_time_seconds REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(ticket_id) REFERENCES tickets(ticket_id)
        )
    """)

    conn.commit()
    conn.close()

    print("Tickets and resolution metrics tables initialized!")


# ==========================================
# 4. INSERT A NEW TICKET
# ==========================================

def save_ticket(
    employee_name,
    email,
    title,
    description,
    category,
    severity,
    business_impact,
    priority,
    confidence=None
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO tickets (
            employee_name,
            email,
            title,
            description,
            category,
            severity,
            business_impact,
            priority,
            confidence,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        employee_name,
        email,
        title,
        description,
        category,
        severity,
        business_impact,
        priority,
        confidence,
        "Open"
    ))

    ticket_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return ticket_id


# ==========================================
# 5. SAVE AI-GENERATED RESOLUTION
# ==========================================

def save_resolution(
    ticket_id,
    resolution,
    resolution_status,
    sources,
    model
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE tickets
        SET
            resolution = ?,
            resolution_status = ?,
            resolution_sources = ?,
            resolution_model = ?,
            resolution_generated_at = CURRENT_TIMESTAMP
        WHERE ticket_id = ?
    """, (
        resolution,
        resolution_status,
        json.dumps(sources),
        model,
        ticket_id
    ))

    updated_rows = cursor.rowcount

    conn.commit()
    conn.close()

    if updated_rows == 0:
        raise ValueError(f"Ticket {ticket_id} was not found.")

    return True


# ==========================================
# 6. RECORD RAG PERFORMANCE
# ==========================================

def record_resolution_run(
    ticket_id,
    retrieved_count,
    relevant_count,
    generation_success,
    response_time_seconds
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO resolution_runs (
            ticket_id,
            retrieved_count,
            relevant_count,
            generation_success,
            response_time_seconds
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        ticket_id,
        retrieved_count,
        relevant_count,
        int(bool(generation_success)),
        max(0, float(response_time_seconds))
    ))

    conn.commit()
    conn.close()


# ==========================================
# 7. GET RAG PERFORMANCE METRICS
# ==========================================

def get_resolution_metrics():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*) AS total_attempts,
            COALESCE(SUM(retrieved_count), 0) AS total_retrieved,
            COALESCE(SUM(relevant_count), 0) AS total_relevant,
            COALESCE(SUM(generation_success), 0) AS successful_generations,
            COALESCE(AVG(response_time_seconds), 0) AS average_response_time
        FROM resolution_runs
    """)

    result = dict(cursor.fetchone())
    conn.close()

    attempts = result["total_attempts"]
    retrieved = result["total_retrieved"]
    relevant = result["total_relevant"]
    successful = result["successful_generations"]

    retrieval_relevance_rate = (
        (relevant / retrieved) * 100 if retrieved else None
    )

    resolution_success_rate = (
        (successful / attempts) * 100 if attempts else None
    )

    average_response_time = (
        result["average_response_time"] if attempts else None
    )

    return {
        "total_attempts": attempts,
        "retrieval_relevance_rate": retrieval_relevance_rate,
        "resolution_success_rate": resolution_success_rate,
        "average_response_time": average_response_time
    }


# ==========================================
# 8. RETRIEVE ALL TICKETS
# ==========================================

def get_all_tickets():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM tickets
        ORDER BY created_at DESC
    """)

    tickets = cursor.fetchall()
    conn.close()

    return [dict(ticket) for ticket in tickets]


# ==========================================
# 9. RETRIEVE TICKET BY ID
# ==========================================

def get_ticket_by_id(ticket_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM tickets WHERE ticket_id = ?",
        (ticket_id,)
    )

    ticket = cursor.fetchone()
    conn.close()

    return dict(ticket) if ticket else None


# ==========================================
# 10. TEST DATABASE
# ==========================================

if __name__ == "__main__":
    create_table()
    print("\nDatabase initialized successfully!")