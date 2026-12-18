"""Download the defeatbeta mirror files into data/raw/ and check sha256."""
import hashlib, pathlib, urllib.request
HF = "https://huggingface.co/datasets/defeatbeta/yahoo-finance-data/resolve/main/data/US/"
FILES = {
         "stock_prices.parquet": (HF + "stock_prices.parquet", "ef14bb755dfe"),
         "stock_dividend_events.parquet": (HF + "stock_dividend_events.parquet", "ce90a534d883"),
         "daily_treasury_yield.parquet": (HF + "daily_treasury_yield.parquet", "b6bb1422328a")}
def main():
    raw = pathlib.Path("data/raw"); raw.mkdir(parents=True, exist_ok=True)
    for f, (url, h) in FILES.items():
        if not (raw / f).exists():
            urllib.request.urlretrieve(url, raw / f)
        ok = hashlib.sha256((raw / f).read_bytes()).hexdigest().startswith(h)
        print(f, "ok" if ok else "WARNING: differs from the pinned file (sources update daily); results may differ")
if __name__ == "__main__":
    main()
