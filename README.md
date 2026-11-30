# SupportPilot -- AI Ticket Resolution Agent

SupportPilot is an AI-powered IT support ticket management system
designed to automate ticket classification, assess issue severity and
business impact, and generate contextual troubleshooting recommendations
using Retrieval-Augmented Generation (RAG).

The project is developed in two milestones, progressively extending a
traditional ticket management system into an AI-assisted support
resolution platform.

## Milestone 1 -- Ticket Classification and Prioritization

The first milestone implements the core ticket management workflow.

### Features

-   **Ticket submission:** Employees can submit support requests through
    a web dashboard.
-   **Automatic classification:** TF-IDF and Logistic Regression
    classify tickets into Network, VPN, Password, Software, Hardware and
    System categories.
-   **Severity prediction:** Rule-based logic assigns Critical, High,
    Medium or Low severity.
-   **Business impact assessment:** Estimates the business impact of
    reported issues.
-   **Priority assignment:** Assigns P1, P2, P3 or P4 based on severity
    and business impact.
-   **Database management:** Stores tickets and classification results
    in SQLite.
-   **Dashboard:** Displays ticket statistics, classification results
    and recent support requests.

### Milestone 1 Evaluation

  Component                                         Result
  --------------------------------- ----------------------
  Category classification                           72.92%
  Severity prediction                 100% (20 test cases)
  Priority rule evaluation             100% (6 test cases)
  Ticket submission and retrieval                   Passed

*Note: The classification result is below the initial 90% target.
Severity and priority results are based on their respective prepared
test cases.*

### Milestone 1 -- Dashboard Screenshots

**1. SupportPilot Dashboard**

![SupportPilot Dashboard](screenshots/06-supportpilot-dashboard.png)

**2. Ticket Submission and AI Classification**

![Ticket Submission and AI
Result](screenshots/07-ticket-submission-and-ai-result.png)

**3. Recent Support Tickets**

![Recent Tickets Dashboard](screenshots/08-recent-tickets-dashboard.png)

------------------------------------------------------------------------

## Milestone 2 -- RAG-Based AI Ticket Resolution

The second milestone extends SupportPilot with an AI-powered resolution
pipeline that retrieves relevant knowledge-base information and
generates contextual troubleshooting recommendations.

### Features

-   **Ticket analysis:** Analyses submitted ticket information to
    generate a knowledge retrieval query.
-   **Knowledge base:** Uses a structured knowledge base containing IT
    troubleshooting documentation across different support categories.
-   **Information retrieval:** Uses TF-IDF vectorization and cosine
    similarity to identify relevant knowledge-base articles.
-   **Context augmentation:** Supplies retrieved knowledge to the
    language model as context.
-   **AI resolution generation:** Integrates the Groq API to generate
    contextual troubleshooting recommendations.
-   **Source attribution:** Displays the knowledge-base articles used to
    generate each recommendation.
-   **Insufficient knowledge handling:** Uses a relevance threshold to
    avoid generating unsupported answers when relevant knowledge is
    unavailable.
-   **Performance monitoring:** Records retrieval relevance, AI
    resolution generation success and average response time.

### RAG Workflow

1.  Ticket Analysis and Query Generation
2.  Knowledge Base Retrieval
3.  Context Augmentation
4.  AI Response Generation using Groq

### RAG Performance Metrics

  -----------------------------------------------------------------------
  Metric                              Description
  ----------------------------------- -----------------------------------
  Retrieval Relevance                 Percentage of retrieved articles
                                      meeting the configured relevance
                                      threshold

  AI Resolution Success               Percentage of successful resolution
                                      generations

  Average Response Time               Average time taken for retrieval
                                      and AI response generation
  -----------------------------------------------------------------------

Metrics are calculated from recorded resolution attempts. The retrieval
relevance measure uses the configured similarity threshold and is not a
manually verified accuracy score.

### Milestone 2 -- Dashboard Screenshots

**1. RAG-Based AI Resolution Dashboard**

![RAG Resolution Dashboard](screenshots/12-rag.png)

**2. RAG Performance Metrics**

![RAG Performance Metrics](screenshots/13-metrics-rag.png)

------------------------------------------------------------------------

## Technology Stack

  Area                   Technologies
  ---------------------- ----------------------------------
  Programming Language   Python
  Backend                Flask
  Machine Learning       scikit-learn
  Text Processing        TF-IDF
  Classification         Logistic Regression
  Retrieval              TF-IDF, Cosine Similarity
  Generative AI          Groq API
  Database               SQLite
  Data Processing        pandas, NumPy
  Frontend               HTML, CSS, Bootstrap, JavaScript
  Visualization          Chart.js

## Project Structure

``` text
support_pilot/
├── app.py
├── classifier.py
├── database.py
├── train_model.py
├── evaluation.py
├── evaluate_severity.py
├── rag/
│   ├── __init__.py
│   ├── analyzer.py
│   ├── retriever.py
│   ├── generator.py
│   └── pipeline.py
├── data/
│   ├── tickets.csv
│   ├── severity_test.csv
│   └── knowledge_base.json
├── models/
│   └── ticket_classifier.pkl
├── templates/
│   └── index.html
├── static/
│   └── style.css
├── screenshots/
├── tests/
├── requirements.txt
├── .env
├── .gitignore
└── tickets.db
```

*The structure represents the main project components. Local database
files, virtual environments and API credentials should not be committed
to Git.*

## Setup and Installation

### 1. Clone the repository

``` bash
git clone <your-repository-url>
cd support_pilot
```

### 2. Create a virtual environment

**Windows PowerShell:**

``` powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

### 4. Configure the Groq API key

Create a `.env` file in the project root:

``` env
GROQ_API_KEY=your_groq_api_key
```

Keep `.env` excluded from Git.

### 5. Train the classification model

``` bash
python train_model.py
```

### 6. Run the application

``` bash
python app.py
```

Open the application at:

``` text
http://127.0.0.1:5000/
```

## API Endpoints

  Method   Endpoint                        Purpose
  -------- ------------------------------- -----------------------------------
  GET      `/`                             Loads the dashboard
  POST     `/ticket`                       Submits and classifies a ticket
  GET      `/tickets`                      Retrieves all tickets
  GET      `/ticket/<ticket_id>`           Retrieves an individual ticket
  POST     `/ticket/<ticket_id>/resolve`   Generates an AI resolution
  GET      `/metrics`                      Retrieves RAG performance metrics

## Future Improvements

-   Expand the labelled ticket dataset to improve classification
    performance.
-   Evaluate retrieval quality using a larger manually verified test
    set.
-   Explore embedding-based semantic retrieval.
-   Introduce user feedback to evaluate generated resolutions.
-   Add ticket status management and resolution verification.
-   Improve monitoring and evaluation across different ticket
    categories.

## Project Outcome

SupportPilot evolves from an automated IT ticket classification and
prioritization prototype into an AI-assisted ticket resolution system.

By combining traditional machine learning, rule-based prioritization,
knowledge retrieval and generative AI, the project demonstrates an
end-to-end approach to intelligent IT support management.
