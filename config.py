from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv('API_KEY')
DB_URL = os.getenv('DB_URL')
BASE_URL = "https://api.twelvedata.com/time_series"
MAX_RETRIES = 3
SLEEP_TIME = 60