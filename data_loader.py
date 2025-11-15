import pandas as pd

def preview_csv(path: str, n: int = 5):
    df = pd.read_csv(path)
    return df.head(n)
