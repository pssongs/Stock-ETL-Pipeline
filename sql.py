# Creating table companies and daily_prices
create_companies_table = '''
CREATE TABLE IF NOT EXISTS companies(
    company_id SERIAL PRIMARY KEY,
    ticker VARCHAR(50) UNIQUE NOT NULL,
    company_name VARCHAR(50),
    sector VARCHAR(50)
)
'''

create_daily_prices_table = '''
CREATE TABLE IF NOT EXISTS daily_prices(
    company_id INTEGER NOT NULL 
        REFERENCES companies(company_id),
    trade_date DATE NOT NULL,
    open_price DECIMAL(9,2),
    high_price DECIMAL(9,2),
    low_price DECIMAL(9,2),
    close_price DECIMAL(9,2),
    volume BIGINT,

    PRIMARY KEY (company_id, trade_date)
)
'''

insert_daily_prices_sql = '''
    INSERT INTO daily_prices(
        company_id,
        trade_date,
        open_price,
        high_price,
        low_price,
        close_price,
        volume
    ) VALUES(
        :company_id,
        :trade_date,
        :open_price,
        :high_price,
        :low_price,
        :close_price,
        :volume
        )
    ON CONFLICT (company_id,trade_date) DO NOTHING
    RETURNING (company_id,trade_date)
'''

insert_company_sql = '''
INSERT INTO companies(
    ticker,
    company_name,
    sector
) VALUES (
    :ticker,
    :company_name,
    :sector
)

ON CONFLICT (ticker) DO NOTHING
RETURNING company_id
'''

get_companies_sql = '''
    SELECT company_id, ticker FROM companies
'''