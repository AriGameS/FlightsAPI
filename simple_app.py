from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
import logging
from datetime import datetime, timedelta
import os

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Simple in-memory cache
cache = {}
CACHE_DURATION = 300  # 5 minutes

def get_mock_flights(flight_type="arrival", count=10):
    """Generate mock flight data for demonstration"""
    airlines = ['EL AL', 'Arkia', 'Lufthansa', 'British Airways', 'Air France', 'Delta']
    cities = ['New York', 'London', 'Paris', 'Frankfurt', 'Rome', 'Amsterdam']
    
    flights = []
    base_time = datetime.now()
    
    for i in range(count):
        flight_time = base_time + timedelta(hours=i, minutes=i*15)
        
        if flight_type == "arrival":
            origin = cities[i % len(cities)]
            destination = "Tel Aviv"
        else:
            origin = "Tel Aviv"
            destination = cities[i % len(cities)]
        
        flight = {
            'flight_number': f"LY{300 + i}" if i % 2 == 0 else f"BA{800 + i}",
            'airline': airlines[i % len(airlines)],
            'flight_type': flight_type,
            'scheduled_time': flight_time.strftime('%Y-%m-%d %H:%M'),
            'status': 'scheduled' if i % 3 != 2 else 'delayed',
            'origin': origin,
            'destination': destination,
            'terminal': f"Terminal {(i % 3) + 1}",
            'gate': f"Gate {i + 10}"
        }
        flights.append(flight)
    
    return flights

def is_cache_valid(key):
    """Check if cached data is still valid"""
    if key not in cache:
        return False
    
    cached_time = cache[key]['timestamp']
    current_time = datetime.now()
    
    return (current_time - cached_time).seconds < CACHE_DURATION

def get_cached_data(key):
    """Get data from cache if valid"""
    if is_cache_valid(key):
        return cache[key]['data']
    return None

def set_cache(key, data):
    """Store data in cache"""
    cache[key] = {
        'data': data,
        'timestamp': datetime.now()
    }

@app.route('/', methods=['GET'])
def home():
    """API information endpoint"""
    return jsonify({
        'message': 'Israeli Flight Information API',
        'version': '1.0.0',
        'endpoints': {
            'arrivals': '/flights/arrivals',
            'departures': '/flights/departures',
            'flight_info': '/flights/{flight_number}',
            'health': '/health'
        },
        'author': 'Flight API Developer'
    })

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'service': 'Israeli Flight API',
        'cache_entries': len(cache)
    })

@app.route('/flights/arrivals', methods=['GET'])
def get_arrivals():
    """Get flight arrivals"""
    try:
        # Check cache first
        cached_data = get_cached_data('arrivals')
        if cached_data:
            logger.info("Returning cached arrivals data")
            return jsonify(cached_data)
        
        # For this simplified version, we'll always use mock data
        # In a real implementation, you would scrape the IAA website here
        flights = get_mock_flights("arrival", 15)
        
        response = {
            'flights': flights,
            'total_count': len(flights),
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'data_source': 'mock_data'
        }
        
        # Cache the response
        set_cache('arrivals', response)
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error fetching arrivals: {e}")
        return jsonify({
            'error': 'Failed to fetch arrivals',
            'message': str(e)
        }), 500

@app.route('/flights/departures', methods=['GET'])
def get_departures():
    """Get flight departures"""
    try:
        # Check cache first
        cached_data = get_cached_data('departures')
        if cached_data:
            logger.info("Returning cached departures data")
            return jsonify(cached_data)
        
        # For this simplified version, we'll always use mock data
        flights = get_mock_flights("departure", 15)
        
        response = {
            'flights': flights,
            'total_count': len(flights),
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'data_source': 'mock_data'
        }
        
        # Cache the response
        set_cache('departures', response)
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error fetching departures: {e}")
        return jsonify({
            'error': 'Failed to fetch departures',
            'message': str(e)
        }), 500

@app.route('/flights/<flight_number>', methods=['GET'])
def get_flight_info(flight_number):
    """Get specific flight information"""
    try:
        # Get all flights and search for the specific one
        arrivals = get_mock_flights("arrival", 10)
        departures = get_mock_flights("departure", 10)
        
        all_flights = arrivals + departures
        
        for flight in all_flights:
            if flight['flight_number'].upper() == flight_number.upper():
                return jsonify({
                    'flight': flight,
                    'found': True,
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
        
        return jsonify({
            'error': 'Flight not found',
            'flight_number': flight_number,
            'found': False
        }), 404
        
    except Exception as e:
        logger.error(f"Error fetching flight {flight_number}: {e}")
        return jsonify({
            'error': 'Failed to fetch flight information',
            'message': str(e)
        }), 500

@app.route('/cache/clear', methods=['POST'])
def clear_cache():
    """Clear the cache"""
    try:
        cache.clear()
        return jsonify({
            'message': 'Cache cleared successfully',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
    except Exception as e:
        return jsonify({
            'error': 'Failed to clear cache',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    print(f"Starting Israeli Flight API on port {port}")
    print(f"Debug mode: {debug}")
    print("Available endpoints:")
    print("  GET /")
    print("  GET /health") 
    print("  GET /flights/arrivals")
    print("  GET /flights/departures")
    print("  GET /flights/<flight_number>")
    print("  POST /cache/clear")
    
    app.run(host='0.0.0.0', port=port, debug=debug)