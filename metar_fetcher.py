import requests
import time
from datetime import datetime

def fetch_metar_kbwi():
    # Updated URL (official METAR API endpoint)
    url = "https://aviationweather.gov/api/data/metar?ids=KBWI&format=raw"
    try:
        response = requests.get(url)
        response.raise_for_status()
        metar_data = response.text.strip()

        # Timestamp and print
        now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
        print(f"[{now}] METAR for KBWI: {metar_data}")
        
        # Save to file
        with open("kbwi_metar_log.txt", "a") as f:
            f.write(f"[{now}] {metar_data}\n")
        
        return metar_data
    
    except requests.RequestException as e:
        error_msg = f"Error fetching METAR: {e}"
        print(error_msg)
        return None

# Run every 5 minutes
if __name__ == "__main__":
    print("Starting KBWI METAR fetcher. Press Ctrl+C to stop.")
    while True:
        fetch_metar_kbwi()
        time.sleep(300)  # 5 minutes
