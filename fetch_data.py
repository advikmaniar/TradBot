from alpaca_client import alpaca
from datetime import datetime, timedelta, timezone
import pandas as pd
import os


symbols = ["AMZN", "AAPL", "MSFT", "TSLA"]
end_date = datetime.now(timezone.utc)
start_date = end_date - timedelta(days=30)

start_str = start_date.isoformat(timespec='seconds').replace('+00:00', 'Z')
end_str = end_date.isoformat(timespec='seconds').replace('+00:00', 'Z')

os.makedirs("data", exist_ok=True)
for symbol in symbols:
    df = alpaca.get_4h_data(symbol)
    filename = f"data/{symbol}_4h_last1000Days.csv"
    df.to_csv(filename, index=False)
    print(f"Saved: {filename}")
