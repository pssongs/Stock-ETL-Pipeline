# Stock ETL Pipeline

An automated ETL pipeline that retrieves daily stock data from TwelveData API and loads them into a PostgreSQL database for historical analysis. 

# Project Overview

This project automates the extraction of daily stock market data from the Twelve Data API and loads it into a PostgreSQL database for historical analysis. It was built to simulate a production-style ETL pipeline while developing experience with API integration, SQLAlchemy, error handling, testing, and workflow automation.

# Features
- Fetches daily stock market data for 35 companies from Twelve Data API
- Transforms API responses into a relational schema before loading them into a PostgreSQL database hosted on Neon.
- Prevents duplicate observations
- Retries API requests after reaching API limit (Error 429)
- Logs ETL progress and failures
- Unit tests done with pytest

# Tech Stack
- Python: ETL pipeline
- PostgreSQL: Database
- SQLAlchemy: Database Connection
- requests: API calls
- pytest: Unit testing
- GitHub Actions: Scheduled automation
- Twelve Data API: Stock prices

# Project Structure

```text
Stock-ETL-Pipeline/

├── config.py
├── database.py
├── sql.py
├── seed_companies.py
├── daily_price_etl.py
├── data/
│   └── companies.csv
├── tests/
└── README.md
```


## config.py
Stores configuration variables such as API keys and application constants

## database.py
Creates the SQLAlchemy engine used throughout the project

## sql.py
Stores all SQL queries used by the ETL project

## seed_companies.py
Creates the database tables and loads the initial list of companies

## daily_price_etl.py
Runs the daily ETL process by fetching the stock prices, transforming the data, and loading the data into PostgreSQL.

# ETL Workflow

```text
Start
   │
   ▼
Connect to PostgreSQL
   │
   ▼
Retrieve company list
   │
   ▼
For each company
   │
   ├── Fetch API data
   │
   ├── Validate response
   │
   ├── Transform response
   │
   ├── Insert into database
   │
   ├── Database handles duplicates
   │
   ▼
Log summary
   │
   ▼
Finish
```

# Database Schema
```text
companies
---------
company_id (PK)
ticker
company_name
sector


daily_prices
------------
observation_id (PK)
company_id (FK)
trade_date
open_price
high_price
low_price
close_price
volume
```

# Automation

The ETL pipeline is scheduled using GitHub Actions to execute automatically each day. The workflow retrieves the latest stock prices, inserts new observations into PostgreSQL, and logs the execution results.

# Design Decisions

- SQL queries are stored separately in `sql.py` to keep business logic separate from SQL.
- SQLAlchemy is used for database connectivity and transaction management.
- PostgreSQL handles duplicate detection using `ON CONFLICT DO NOTHING` rather than checking for duplicates in Python.
- API retry logic is limited to HTTP 429 responses because these errors are typically temporary.

# Error Handling

- The free tier of Twelve Data API has a limit of 8 requests per minute, so the pipeline retries HTTP 429 responses up to three times with a 60-second delay between attempts.
- Logs failed requests and skips the company after 3 tries
- Raises HTTP errors for unrecoverable API responses
- Duplicate observations are prevented using PostgreSQL's ON CONFLICT DO NOTHING clause. If an observation for the same company and trade date already exists, the insert is skipped without raising an error.
- Catches SQLAlchemy database exceptions during inserts
- Logs errors without terminating the entire ETL process and continues the process for remaining companies when possible

# Testing

Run all unit tests with:
```bash
python -m pytest
```
# Running the Project

1. Clone the repository.
2. Install dependencies from `requirements.txt`.

```bash
pip install -r requirements.txt
```

3. Configure the required environment variables.
4. Run `seed_companies.py` to create the database schema and seed company data.
5. Run `daily_price_etl.py` to execute the daily ETL process.


# Future Improvements

- Load historical stock prices for backfilling data
- Expand unit test coverage.
- Support multiple market data providers.
- Containerize the application using Docker.