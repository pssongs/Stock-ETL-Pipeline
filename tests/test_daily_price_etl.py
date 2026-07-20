from daily_price_etl import transform_daily_prices, fetch_daily_price
import pytest
from unittest.mock import patch, MagicMock
from config import API_KEY, BASE_URL

def test_transform_daily_prices_valid_response():
    response =  {
            "values": [
        {
            "datetime": "2026-07-20",
            "open": "200",
            "high": "210",
            "low": "190",
            "close": "205",
            "volume": "1000"
        }
    ]
    }
    result = transform_daily_prices(response, 7)

    expected = {
        "company_id": 7,
        "trade_date": "2026-07-20",
        "open_price": "200",
        "high_price": "210",
        "low_price": "190",
        "close_price": "205",
        "volume": "1000"
    }

    assert result == expected

def test_transform_daily_prices_empty_values():
    response = {
        'values':[]
    }

    with pytest.raises(IndexError):
        transform_daily_prices(response,7)

def test_transform_daily_prices_empty_response():
    response = {}

    with pytest.raises(KeyError):
        transform_daily_prices(response,7)

def test_fetch_daily_price():

    fake_response = MagicMock()
    fake_response.status_code = 200
    fake_response.json.return_value = {
        "values": [
            {
                "datetime": "2026-07-20",
                "open": "200",
                "high": "210",
                "low": "190",
                "close": "205",
                "volume": "1000"
            }
        ]
    }

    with patch('daily_price_etl.requests.get') as mock_get:
        mock_get.return_value = fake_response

        result = fetch_daily_price("AAPL")

        assert result["values"][0]["close"] == "205"
        mock_get.assert_called_once_with(
            BASE_URL,
            params={
                "symbol": "AAPL",
                "interval": "1day",
                "apikey": API_KEY
            }
        )

    