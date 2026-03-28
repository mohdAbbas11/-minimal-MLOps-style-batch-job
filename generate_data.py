import pandas as pd
import numpy as np

def generate_mock_data():
    np.random.seed(42)
    dates = pd.date_range(start="2020-01-01", periods=10000, freq="1H")
    base_price = 100.0
    
    # Generate random walk for close price
    rets = np.random.normal(loc=0.0001, scale=0.01, size=10000)
    close = base_price * np.exp(rets.cumsum())

    df = pd.DataFrame({
        "timestamp": dates,
        "open": close * (1 + np.random.normal(0, 0.002, 10000)),
        "high": close * (1 + np.abs(np.random.normal(0, 0.005, 10000))),
        "low": close * (1 - np.abs(np.random.normal(0, 0.005, 10000))),
        "close": close,
        "volume": np.random.randint(100, 10000, size=10000)
    })

    # Ensure valid OHLC properties
    df['high'] = df[['open', 'close', 'high']].max(axis=1)
    df['low'] = df[['open', 'close', 'low']].min(axis=1)

    df.to_csv("data.csv", index=False)
    print("Mock OHLCV data saved to data.csv with 10000 rows.")

if __name__ == "__main__":
    generate_mock_data()
