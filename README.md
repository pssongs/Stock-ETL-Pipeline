# Stock-ETL-Pipeline

An automated ETL pipeline that retrieves daily stock data from TwelveData API and loads them into a PostgreSQL database for historical analysis. 

# Project Overview

This ETL provides daily stock market data collection for historical stock analysis. I built this ETL project with the ultimate goal of replicating a production style ETL pipeline while mastering API integration and SQLAlchemy usage.

# Features
- Fetches daily stock market data for 35 companies from Twelve Data API
- Transforms and loads the returned data into PostgreSQL (Neon)
- Prevents duplicate observations
- Retries API requests after reaching API limit (Error 429)
- Logs ETL progress and failures
- Unit tests done with pytest

# Tech Stack
- Python: ETL pipeline
- PostgreSQL: Database
- SQLAlchemy: Database Connection
- requrests: API calls
- pytest: Unit testing
- Github Actions: Scheduled automation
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
   ├── Transform response
   │
   ├── Check duplicate
   │
   └── Insert into database
   │
   ▼
Log summary
   │
   ▼
Finish
```


# Database Schema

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

# Error Handling

- The free tier of Twelve Data API has a limit of 8 requests per min, so this project contains retries on HTTP Error 429 to retry the request after 60 seconds with time.sleep() up to 3 times
- Logs failed requrest and skips the company after 3 tries
- Raises HTTP errors for unrecoverable API responses
- In our daily_prices table in our database, we created a primary key with the date and ticker variables. And in the case, duplicate observations are inserted with the same primary key, this project has an ON CONFLICT DO NOTHING within the SQL query to prevent duplicate observations.
- Catches SQLAlchemy database exceptions during inserts
- Logs errors without terminating the entire ETL process and continues the process for remaining companies when possible
