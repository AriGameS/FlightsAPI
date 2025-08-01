from flask import Flask, jsonify, request
from flask_cors import CORS
import logging
import os
from datetime import datetime
from typing import Optional

from services.flight_scraper import IAAFlightScraper
from services.aviation_api import AviationEdgeClient
from services.cache import CacheService
from models.flight import FlightResponse
from config import Config

app = Flask(__name__)
CORS(app)

# Configure logging
log_level = getattr(logging, Config.LOG_LEVEL, logging.INFO)
logging.basicConfig(
    level=log_level,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('app.log') if not Config.DEBUG else logging.NullHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize services
cache = CacheService(
    redis_host=Config.REDIS_HOST,
    redis_port=Config.REDIS_PORT
)

scraper = IAAFlightScraper()
aviation_api = AviationEdgeClient(api_key=Config.AVIATION_EDGE_API_KEY)

@app.route('/health', methods=['GET'])
def health_check():
    cache_info = cache.get_cache_info()
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'service': 'Israeli Flight API',
        'cache': cache_info
    }), 200

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        'message': 'Israeli Flight Information API',
        'version': '1.0.0',
        'endpoints': {
            'arrivals': '/flights/arrivals',
            'departures': '/flights/departures',
            'flight_info': '/flights/{flight_number}',
            'cache_info': '/cache/info',
            'health': '/health'
        }
    }), 200

@app.route('/flights/arrivals', methods=['GET'])
def get_arrivals():
    try:
        page = int(request.args.get('page', 1))
        per_page = min(int(request.args.get('per_page', Config.DEFAULT_PER_PAGE)), Config.MAX_PER_PAGE)
        use_mock = request.args.get('mock', 'false').lower() == 'true'
        
        cache_key = f"arrivals:{page}:{per_page}:{use_mock}"
        
        # Try cache first
        cached_flights = cache.get(cache_key)
        if cached_flights:
            logger.info(f"Returning cached arrivals data")
            response = FlightResponse(
                flights=cached_flights,
                total_count=len(cached_flights),
                page=page,
                per_page=per_page,
                last_updated=datetime.utcnow()
            )
            return jsonify(response.to_dict()), 200
        
        # Fetch from primary source (scraper)
        flights = scraper.get_arrivals(use_mock=use_mock)
        
        # If scraper fails and we have Aviation Edge API, try that
        if not flights and aviation_api.api_key:
            logger.info("Trying Aviation Edge API as backup")
            flights = aviation_api.get_arrivals()
        
        # Apply pagination
        start_idx = (page - 1) * per_page
        end_idx = start_idx + per_page
        paginated_flights = flights[start_idx:end_idx]
        
        # Cache the results
        cache.set(cache_key, flights, ttl=Config.CACHE_DEFAULT_TTL)
        
        response = FlightResponse(
            flights=paginated_flights,
            total_count=len(flights),
            page=page,
            per_page=per_page,
            last_updated=datetime.utcnow()
        )
        
        return jsonify(response.to_dict()), 200
        
    except Exception as e:
        logger.error(f"Error fetching arrivals: {e}")
        return jsonify({
            'error': 'Failed to fetch arrivals',
            'message': str(e)
        }), 500

@app.route('/flights/departures', methods=['GET'])
def get_departures():
    try:
        page = int(request.args.get('page', 1))
        per_page = min(int(request.args.get('per_page', Config.DEFAULT_PER_PAGE)), Config.MAX_PER_PAGE)
        use_mock = request.args.get('mock', 'false').lower() == 'true'
        
        cache_key = f"departures:{page}:{per_page}:{use_mock}"
        
        # Try cache first
        cached_flights = cache.get(cache_key)
        if cached_flights:
            logger.info(f"Returning cached departures data")
            response = FlightResponse(
                flights=cached_flights,
                total_count=len(cached_flights),
                page=page,
                per_page=per_page,
                last_updated=datetime.utcnow()
            )
            return jsonify(response.to_dict()), 200
        
        # Fetch from primary source (scraper)
        flights = scraper.get_departures(use_mock=use_mock)
        
        # If scraper fails and we have Aviation Edge API, try that
        if not flights and aviation_api.api_key:
            logger.info("Trying Aviation Edge API as backup")
            flights = aviation_api.get_departures()
        
        # Apply pagination
        start_idx = (page - 1) * per_page
        end_idx = start_idx + per_page
        paginated_flights = flights[start_idx:end_idx]
        
        # Cache the results
        cache.set(cache_key, flights, ttl=Config.CACHE_DEFAULT_TTL)
        
        response = FlightResponse(
            flights=paginated_flights,
            total_count=len(flights),
            page=page,
            per_page=per_page,
            last_updated=datetime.utcnow()
        )
        
        return jsonify(response.to_dict()), 200
        
    except Exception as e:
        logger.error(f"Error fetching departures: {e}")
        return jsonify({
            'error': 'Failed to fetch departures',
            'message': str(e)
        }), 500

@app.route('/flights/<flight_number>', methods=['GET'])
def get_flight_info(flight_number: str):
    try:
        cache_key = f"flight:{flight_number.upper()}"
        
        # Try cache first
        cached_flight = cache.get(cache_key)
        if cached_flight and len(cached_flight) > 0:
            logger.info(f"Returning cached flight data for {flight_number}")
            return jsonify(cached_flight[0].to_dict()), 200
        
        # Search in scraper first
        flight = scraper.get_flight_by_number(flight_number)
        
        # If not found in scraper and we have Aviation Edge API, try that
        if not flight and aviation_api.api_key:
            logger.info(f"Searching Aviation Edge API for flight {flight_number}")
            flight = aviation_api.get_flight_by_number(flight_number)
        
        if not flight:
            return jsonify({
                'error': 'Flight not found',
                'flight_number': flight_number
            }), 404
        
        # Cache the result
        cache.set(cache_key, [flight], ttl=Config.FLIGHT_CACHE_TTL)
        
        return jsonify(flight.to_dict()), 200
        
    except Exception as e:
        logger.error(f"Error fetching flight {flight_number}: {e}")
        return jsonify({
            'error': 'Failed to fetch flight information',
            'message': str(e)
        }), 500

@app.route('/cache/info', methods=['GET'])
def get_cache_info():
    try:
        info = cache.get_cache_info()
        return jsonify(info), 200
    except Exception as e:
        logger.error(f"Error getting cache info: {e}")
        return jsonify({
            'error': 'Failed to get cache information',
            'message': str(e)
        }), 500

@app.route('/cache/clear', methods=['POST'])
def clear_cache():
    try:
        success = cache.clear_all()
        if success:
            return jsonify({
                'message': 'Cache cleared successfully'
            }), 200
        else:
            return jsonify({
                'error': 'Failed to clear cache'
            }), 500
    except Exception as e:
        logger.error(f"Error clearing cache: {e}")
        return jsonify({
            'error': 'Failed to clear cache',
            'message': str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Endpoint not found',
        'message': 'The requested endpoint does not exist'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'error': 'Internal server error',
        'message': 'An unexpected error occurred'
    }), 500

@app.route('/config', methods=['GET'])
def get_config():
    try:
        config_info = Config.get_config_dict()
        return jsonify(config_info), 200
    except Exception as e:
        logger.error(f"Error getting config info: {e}")
        return jsonify({
            'error': 'Failed to get configuration information',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    logger.info(f"Starting Israeli Flight API on {Config.HOST}:{Config.PORT}")
    logger.info(f"Debug mode: {Config.DEBUG}")
    logger.info(f"Redis host: {Config.REDIS_HOST}:{Config.REDIS_PORT}")
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)