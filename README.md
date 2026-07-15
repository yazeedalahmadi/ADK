# ADK Database Agent

A minimal agent-powered system for querying an Amazon RDS PostgreSQL database and predicting heart failure outcomes.

## Overview

This repository contains an ADK agent that uses:
- `database_agent.db_tools.execute_sql` for safe read-only PostgreSQL queries
- `database_agent.prediction_tools.predict_death_event` for heart-failure risk predictions

The main agent configuration lives in `database_agent/agent.py`.

## Repository structure

- `database_agent/agent.py` - ADK agent and instruction prompt
- `database_agent/db_tools.py` - safe SQL execution helper
- `database_agent/prediction_tools.py` - prediction API client
- `database_agent/schema.txt` - database schema reference
- `requirements.txt` - Python dependencies
- `Dockerfile` - container image definition
- `.env` - local environment variables (not committed in production)

## Requirements

- Python 3.11
- `pip` for package installation
- PostgreSQL connection access to the configured RDS instance
- A reachable prediction API endpoint

## Environment variables

Copy or create a `.env` file with the following values:

```env
GOOGLE_API_KEY=<your-google-api-key>
DB_HOST=<rds-host>
DB_PORT=5432
DB_NAME=<database-name>
DB_USER=<readonly-user>
DB_PASSWORD=<readonly-password>
PREDICTION_API_URL=<prediction-api-url>
```

## Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Running locally

Run the agent using ADK from the repository root:

```powershell
adk web --host 0.0.0.0 --port 8000
```

If you need a Python entrypoint, ensure the working directory contains `database_agent` and the environment variables are loaded.

## Running with Docker

Build the image:

```powershell
docker build -t adk-database-agent .
```

Run the container:

```powershell
docker run --env-file .env -p 8000:8000 adk-database-agent
```

The container launches the ADK web server on port `8000`.

## Usage

### Database queries

The agent uses `execute_sql` to answer questions about the `patients` table. Only safe read-only `SELECT` queries are allowed.

Example question:
- "How many patients have diabetes and high blood pressure?"

### Prediction requests

The agent uses `predict_death_event` for new patient predictions.

Required prediction inputs:
- `age`
- `anaemia`
- `creatinine_phosphokinase`
- `diabetes`
- `ejection_fraction`
- `high_blood_pressure`
- `platelets`
- `serum_creatinine`
- `serum_sodium`
- `sex`
- `smoking`
- `time`

Example payload:

```json
{
  "age": 60,
  "anaemia": 0,
  "creatinine_phosphokinase": 580,
  "diabetes": 0,
  "ejection_fraction": 25,
  "high_blood_pressure": 1,
  "platelets": 265000.0,
  "serum_creatinine": 1.9,
  "serum_sodium": 130,
  "sex": 1,
  "smoking": 0,
  "time": 4
}
```

## Database schema

`patients`
- `patient_id` integer primary key
- `age` integer
- `anaemia` integer, 0 = no, 1 = yes
- `creatinine_phosphokinase` integer
- `diabetes` integer, 0 = no, 1 = yes
- `ejection_fraction` integer
- `high_blood_pressure` integer, 0 = no, 1 = yes
- `platelets` double precision
- `serum_creatinine` double precision
- `serum_sodium` integer
- `sex` integer, 0 = female, 1 = male
- `smoking` integer, 0 = no, 1 = yes
- `time` integer
- `"DEATH_EVENT"` integer, 0 = survived, 1 = died

`predictions`
- `id` integer primary key
- `input_data` character varying
- `prediction_result` character varying

## Notes

- `execute_sql` only permits a single read-only `SELECT` statement and rejects mutation or administration commands.
- `predict_death_event` requires `PREDICTION_API_URL` to be configured.
- Do not store sensitive credentials in source control.
