import requests
import logging 
import time
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from config import API_KEY
from database import create_db_engine
from sql import (get_companies_sql, insert_daily_prices_sql)
from config import BASE_URL, MAX_RETRIES, SLEEP_TIME

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s"
)

def get_companies(conn) -> list:
    result = conn.execute(text(get_companies_sql))
    return result.mappings().all()

def fetch_daily_price(ticker:str) -> dict:
    params = {
        "symbol": ticker,
        "interval": "1day",
        "apikey": API_KEY
    }

    for attempt in range(1,MAX_RETRIES+1):
        response = requests.get(BASE_URL, params = params)

        if response.status_code == 429:
            if attempt < MAX_RETRIES:
                logging.warning(f'Attempt {attempt}. API request limit has been reached. Trying again in 60 seconds...')
                time.sleep(SLEEP_TIME)
                continue
            else:
                logging.error(f'{MAX_RETRIES} Unsuccessful attempts for {ticker}.')
                response.raise_for_status()
            
        
        response.raise_for_status()
        
        return response.json()
    
def transform_daily_prices(response: dict, company_id: int) -> dict:
    day_price = response['values'][0]

    return {
        "company_id": company_id,
        "trade_date": day_price['datetime'],
        "open_price": day_price['open'],
        "high_price": day_price['high'],
        "low_price": day_price['low'],
        "close_price": day_price['close'],
        "volume": day_price['volume']
    }

def insert_daily_prices(conn, params: dict) -> bool:
    result = conn.execute(text(insert_daily_prices_sql), params)
    return result.scalar() is not None

def main(): 
    logging.info('Starting ETL process...')

    engine = create_db_engine()


    with engine.begin() as conn:
        companies = get_companies(conn)

        total_companies = len(companies)
        successful_inserts = 0
        failed_inserts = 0
        duplicate_observations = 0

        for company in companies:
            try:
                company_id = company['company_id']
                ticker = company['ticker']

                daily_price = fetch_daily_price(ticker)
                
                if not daily_price.get('values'):
                    logging.warning(f"API returned for ticker {ticker} has no values")
                    failed_inserts += 1
                    continue

                daily_price_param = transform_daily_prices(daily_price, company_id)

                insert_result = insert_daily_prices(conn, daily_price_param)

                if insert_result:
                    logging.info(f"{ticker}: Successfully inserted observation for company_id {company_id}")
                    successful_inserts += 1
                else:
                    logging.info(f"{ticker}: Observation already exists for that date. Skipping...")
                    duplicate_observations += 1

            except requests.exceptions.RequestException as e:
                logging.error(f"API request failed for {ticker}: {e}")
                failed_inserts += 1
        
            
            except SQLAlchemyError as e:
                logging.exception(f"Database error for {ticker}: {e}")
                failed_inserts += 1

            except Exception:
                logging.exception(f"Unexpected error for {ticker}")
                failed_inserts += 1


    logging.info(
        f"ETL finished. Processed: {total_companies}, "
        f"Inserted: {successful_inserts}, "
        f"Duplicates: {duplicate_observations}, "
        f"Failed Inserts: {failed_inserts}, "
    )

if __name__ == "__main__":
    main()