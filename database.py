from sqlalchemy import create_engine
from config import DB_URL

def create_db_engine():
    return create_engine(DB_URL)