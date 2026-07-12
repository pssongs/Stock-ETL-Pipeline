import pandas as pd
from sqlalchemy import text, create_engine
import logging
from config import DB_URL
from sql import (
    create_daily_prices_table,
    create_companies_table,
    insert_company
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s"
)

def read_companies_csv(path):
    df = pd.read_csv(path)

    required = {"ticker", "company_name", "sector"}

    if not required.issubset(df.columns):
        raise ValueError("CSV missing required columns.")

    return df

def create_db_engine():
    return create_engine(DB_URL)

def create_tables(engine):
    with engine.begin() as conn:
        conn.execute(text(create_companies_table))
        conn.execute(text(create_daily_prices_table))

def insert_company_sql(conn,param):
        result = conn.execute(text(insert_company),param)
        return result.scalar()

def main():
    logging.info("Starting to insert seed companies...")

    companies = read_companies_csv('/workspaces/Stock-ETL-Pipeline/data/companies.csv')
    engine = create_db_engine()

    create_tables(engine)

    with engine.begin() as conn:
        for _,row in companies.iterrows():
            company_id = insert_company_sql(conn,row.to_dict())

            if company_id:
                logging.info(f"ticker {row['ticker']} was added.")
            else:
                logging.info(f"ticker {row['ticker']} already exists.")

    logging.info('Seed companies have been added.')

if __name__ == "__main__":
    main()