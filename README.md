# Enterprise Support Workflow Automation API

A Python FastAPI backend project for enterprise support ticket management with MySQL database, AI-based ticket analysis, SLA risk detection, audit logs, analytics, dataset import, and bulk AI analysis.

## Project Overview

This project is designed to manage enterprise support tickets through a scalable backend API system. It supports ticket creation, ticket listing, filtering, updating, deleting, AI-based ticket analysis, SLA risk detection, audit log tracking, and analytics reporting.

The system was tested using a synthetic IT/SaaS support ticket dataset imported into MySQL.

## Tech Stack

* Python
* FastAPI
* MySQL
* SQLAlchemy ORM
* PyMySQL
* Pydantic
* OpenAI API
* Pandas
* KaggleHub
* Uvicorn
* Swagger UI
* python-dotenv

## Key Features

* Create, view, update, delete, and filter support tickets
* REST API development using FastAPI
* MySQL database integration using SQLAlchemy and PyMySQL
* Pydantic request and response validation
* AI ticket analysis using OpenAI API
* Ticket summary generation
* Category and priority detection
* SLA risk detection
* Bulk AI analysis for multiple tickets
* Dataset import from Kaggle using Pandas and KaggleHub
* Analytics API for ticket status, priority, SLA risk, category, and team breakdown
* Audit logs for ticket creation, update, AI analysis, dataset import, and delete actions
* Foreign key constraint handling during delete operations
* Swagger UI API documentation

## API Endpoints

### Health Check

```http
GET /health
```

### Root

```http
GET /
```

### Tickets

```http
POST /tickets
GET /tickets
GET /tickets/{ticket_id}
PATCH /tickets/{ticket_id}
DELETE /tickets/{ticket_id}
POST /tickets/{ticket_id}/analyze
POST /tickets/bulk-analyze?limit=10
```

### Analytics

```http
GET /analytics/tickets
```

### Audit Logs

```http
GET /audit-logs
```

## Dataset Testing

The project was tested with a public synthetic IT/SaaS support ticket dataset.

* Total dataset size: 100,000 tickets
* Imported sample size: 1,000 tickets
* Bulk AI analysis tested on selected tickets
* Analytics generated from imported ticket data

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/Soumyadip-crypto/enterprise-support-workflow-api.git
cd enterprise-support-workflow-api
```

### 2. Create virtual environment

```bash
python -m venv .venv
```

### 3. Activate virtual environment

For Windows PowerShell:

```bash
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root.

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4.1-mini
DATABASE_URL=mysql+pymysql://root:1234@localhost:3306/support_workflow
```

### 6. Create MySQL database

```sql
CREATE DATABASE support_workflow;
```

### 7. Run the application

```bash
uvicorn app.main:app --reload
```

### 8. Open Swagger UI

```text
http://127.0.0.1:8000/docs
```

## Dataset Import

To inspect the dataset:

```bash
python inspect_dataset.py
```

To import sample tickets into MySQL:

```bash
python import_dataset.py
```

## Important Notes

* The `.env` file is not pushed to GitHub for security reasons.
* API keys should always be stored in environment variables.
* Bulk AI analysis should be used carefully to control API usage and cost.
* Audit logs are preserved even when tickets are deleted.

## Interview Highlights

* Built a complete backend system using Python FastAPI
* Integrated MySQL with SQLAlchemy ORM
* Used OpenAI API for AI-based ticket analysis
* Imported and tested 1,000 support tickets from a Kaggle dataset
* Implemented analytics and audit log tracking
* Fixed real foreign key constraint issues during delete operation
* Tested APIs using Swagger UI
