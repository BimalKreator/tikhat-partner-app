import time, logging, requests

# Arbitrage cache
arbitrage_cache = {
    'data': None,
    'timestamp': 0
}

def fetch_arbitrage_data():
    current_time = time.time()
    cache_duration = 10
    if arbitrage_cache['data'] and (current_time - arbitrage_cache['timestamp'] < cache_duration):
        return arbitrage_cache['data']

    try:
        response = requests.get('http://localhost:8000/api/current-opportunities', timeout=5)
        if response.status_code == 200:
            data = response.json()
            arbitrage_cache['data'] = data
            arbitrage_cache['timestamp'] = current_time
            return data
    except Exception as e:
        logging.error(f"Arbitrage API error: {e}")

    return arbitrage_cache['data'] if arbitrage_cache['data'] else []
