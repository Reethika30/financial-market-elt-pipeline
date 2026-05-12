import os
import json
import logging
import argparse
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import requests
from dotenv import load_dotenv
from snowflake_utils import SnowflakeUtils

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EquityDataExtractor:
    """Extracts equity data from Alpha Vantage API."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('ALPHA_VANTAGE_API_KEY')
        self.base_url = 'https://www.alphavantage.co/query'
        self.snowflake_utils = SnowflakeUtils()

        if not self.api_key:
            raise ValueError("Alpha Vantage API key is required")

    def fetch_daily_data(self, symbol: str, outputsize: str = 'compact') -> Optional[Dict]:
        """Fetch daily time series data for a symbol."""
        params = {
            'function': 'TIME_SERIES_DAILY',
            'symbol': symbol,
            'outputsize': outputsize,  # 'compact' (100 days) or 'full' (20+ years)
            'apikey': self.api_key
        }

        try:
            logger.info(f"Fetching data for symbol: {symbol}")
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()

            data = response.json()

            # Check for API errors
            if 'Error Message' in data:
                logger.error(f"API Error: {data['Error Message']}")
                return None

            if 'Note' in data:
                logger.warning(f"API Note: {data['Note']}")

            return data

        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for {symbol}: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response for {symbol}: {e}")
            return None

    def parse_daily_data(self, raw_data: Dict, symbol: str) -> List[Dict]:
        """Parse Alpha Vantage response into structured records."""
        parsed_records = []

        if 'Time Series (Daily)' not in raw_data:
            logger.error("No time series data found in response")
            return parsed_records

        time_series = raw_data['Time Series (Daily)']

        for date_str, daily_data in time_series.items():
            try:
                record = {
                    'symbol': symbol,
                    'date': date_str,
                    'open': float(daily_data['1. open']),
                    'high': float(daily_data['2. high']),
                    'low': float(daily_data['3. low']),
                    'close': float(daily_data['4. close']),
                    'volume': int(daily_data['5. volume']),
                    'extracted_at': datetime.now().isoformat()
                }
                parsed_records.append(record)
            except (ValueError, KeyError) as e:
                logger.warning(f"Failed to parse data for {symbol} on {date_str}: {e}")
                continue

        logger.info(f"Parsed {len(parsed_records)} records for {symbol}")
        return parsed_records

    def load_to_snowflake(self, records: List[Dict], table_name: str = 'RAW_EQUITY_DATA'):
        """Load parsed records to Snowflake."""
        if not records:
            logger.warning("No records to load")
            return

        # Create table if not exists
        schema = """
        symbol VARCHAR(10),
        date DATE,
        open FLOAT,
        high FLOAT,
        low FLOAT,
        close FLOAT,
        volume INTEGER,
        extracted_at TIMESTAMP
        """
        self.snowflake_utils.create_table_if_not_exists(table_name, schema)

        # Insert records
        insert_query = f"""
        INSERT INTO {table_name} (symbol, date, open, high, low, close, volume, extracted_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        with self.snowflake_utils:
            for record in records:
                params = (
                    record['symbol'],
                    record['date'],
                    record['open'],
                    record['high'],
                    record['low'],
                    record['close'],
                    record['volume'],
                    record['extracted_at']
                )
                try:
                    self.snowflake_utils.execute_dml(insert_query, params)
                except Exception as e:
                    logger.error(f"Failed to insert record for {record['symbol']} on {record['date']}: {e}")

        logger.info(f"Loaded {len(records)} records to {table_name}")

    def extract_and_load(self, symbol: str, outputsize: str = 'compact'):
        """Complete extract and load process for a symbol."""
        logger.info(f"Starting extract and load for {symbol}")

        # Extract
        raw_data = self.fetch_daily_data(symbol, outputsize)
        if not raw_data:
            return False

        # Transform
        records = self.parse_daily_data(raw_data, symbol)

        # Load
        self.load_to_snowflake(records)

        logger.info(f"Completed extract and load for {symbol}")
        return True

def main():
    parser = argparse.ArgumentParser(description='Extract equity data from Alpha Vantage')
    parser.add_argument('--symbol', required=True, help='Stock symbol (e.g., AAPL)')
    parser.add_argument('--outputsize', default='compact',
                       choices=['compact', 'full'],
                       help='Data size: compact (100 days) or full (20+ years)')
    parser.add_argument('--load-to-snowflake', action='store_true',
                       help='Load data to Snowflake after extraction')

    args = parser.parse_args()

    extractor = EquityDataExtractor()

    if args.load_to_snowflake:
        success = extractor.extract_and_load(args.symbol, args.outputsize)
        if success:
            logger.info("Data extraction and loading completed successfully")
        else:
            logger.error("Data extraction and loading failed")
    else:
        # Just extract and print
        data = extractor.fetch_daily_data(args.symbol, args.outputsize)
        if data:
            print(json.dumps(data, indent=2))
        else:
            logger.error("Failed to fetch data")

if __name__ == '__main__':
    main()