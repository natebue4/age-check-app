from flask import Flask, render_template, jsonify, request
import threading
from metar_fetcher import fetch_metar_kbwi
import time
from datetime import datetime
from collections import deque

app = Flask(__name__)

# Global state
metar_state = {
    'fetching': False,
    'interval': 300,
    'output': deque(maxlen=500),  # Keep last 500 messages
    'worker_thread': None
}

def fetch_loop():
    """Background thread for fetching METAR data"""
    while metar_state['fetching']:
        metar_data = fetch_metar_kbwi()
        if metar_data:
            now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
            message = f"[{now}] METAR for KBWI: {metar_data}"
        else:
            now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
            message = f"[{now}] Failed to fetch METAR data"
        
        metar_state['output'].append(message)
        
        # Sleep in small increments to allow quick stopping
        remaining = metar_state['interval']
        while remaining > 0 and metar_state['fetching']:
            time.sleep(min(1, remaining))
            remaining -= 1

@app.route('/')
def index():
    """Serve the main HTML page"""
    return render_template('index.html')

@app.route('/api/status')
def get_status():
    """Get current status"""
    return jsonify({
        'fetching': metar_state['fetching'],
        'interval': metar_state['interval']
    })

@app.route('/api/output')
def get_output():
    """Get all output messages"""
    return jsonify({
        'messages': list(metar_state['output'])
    })

@app.route('/api/start', methods=['POST'])
def start_fetching():
    """Start fetching METAR data"""
    if not metar_state['fetching']:
        metar_state['fetching'] = True
        metar_state['interval'] = request.json.get('interval', 300)
        metar_state['output'].append("[SYSTEM] METAR fetching started")
        
        metar_state['worker_thread'] = threading.Thread(target=fetch_loop, daemon=True)
        metar_state['worker_thread'].start()
    
    return jsonify({'status': 'started'})

@app.route('/api/stop', methods=['POST'])
def stop_fetching():
    """Stop fetching METAR data"""
    metar_state['fetching'] = False
    metar_state['output'].append("[SYSTEM] METAR fetching stopped")
    return jsonify({'status': 'stopped'})

@app.route('/api/fetch-once', methods=['POST'])
def fetch_once():
    """Fetch METAR data once"""
    def fetch_in_thread():
        metar_data = fetch_metar_kbwi()
        if metar_data:
            now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
            message = f"[{now}] METAR for KBWI: {metar_data}"
        else:
            now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
            message = f"[{now}] Failed to fetch METAR data"
        
        metar_state['output'].append(message)
    
    thread = threading.Thread(target=fetch_in_thread, daemon=True)
    thread.start()
    
    return jsonify({'status': 'fetching'})

@app.route('/api/clear', methods=['POST'])
def clear_output():
    """Clear all output messages"""
    metar_state['output'].clear()
    return jsonify({'status': 'cleared'})

if __name__ == '__main__':
    print("Starting KBWI METAR Fetcher GUI on http://127.0.0.1:5000")
    print("Open your browser and navigate to http://127.0.0.1:5000")
    app.run(debug=False, host='127.0.0.1', port=5000)
