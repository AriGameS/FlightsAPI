import redis
import json
import logging
from typing import List, Optional, Any
from datetime import datetime, timedelta
import os
from models.flight import Flight

logger = logging.getLogger(__name__)

class CacheService:
    def __init__(self, redis_host: str = 'localhost', redis_port: int = 6379, redis_db: int = 0):
        self.redis_host = redis_host
        self.redis_port = redis_port
        self.redis_db = redis_db
        self.redis_client = None
        self.default_ttl = 300  # 5 minutes
        self.memory_cache = {}  # In-memory fallback cache
        
        self._connect()
    
    def _connect(self):
        try:
            self.redis_client = redis.Redis(
                host=self.redis_host,
                port=self.redis_port,
                db=self.redis_db,
                decode_responses=True,
                socket_timeout=5,
                socket_connect_timeout=5
            )
            # Test connection
            self.redis_client.ping()
            logger.info("Connected to Redis cache")
        except Exception as e:
            logger.warning(f"Failed to connect to Redis: {e}. Using in-memory cache as fallback.")
            self.redis_client = None
    
    def _serialize_flights(self, flights: List[Flight]) -> str:
        try:
            flight_dicts = [flight.to_dict() for flight in flights]
            return json.dumps({
                'data': flight_dicts,
                'timestamp': datetime.utcnow().isoformat()
            })
        except Exception as e:
            logger.error(f"Error serializing flights: {e}")
            return ""
    
    def _deserialize_flights(self, data: str) -> Optional[List[Flight]]:
        try:
            parsed_data = json.loads(data)
            flight_dicts = parsed_data.get('data', [])
            
            flights = []
            for flight_dict in flight_dicts:
                try:
                    flight = Flight.from_dict(flight_dict)
                    flights.append(flight)
                except Exception as e:
                    logger.warning(f"Error deserializing flight: {e}")
                    continue
            
            return flights
        except Exception as e:
            logger.error(f"Error deserializing flights: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        try:
            ttl = ttl or self.default_ttl
            
            if isinstance(value, list) and value and isinstance(value[0], Flight):
                serialized_value = self._serialize_flights(value)
            else:
                serialized_value = json.dumps(value) if not isinstance(value, str) else value
            
            # Try Redis first
            if self.redis_client:
                try:
                    self.redis_client.setex(key, ttl, serialized_value)
                    logger.debug(f"Cached data in Redis with key: {key}")
                    return True
                except Exception as e:
                    logger.warning(f"Redis cache failed, using memory cache: {e}")
            
            # Fallback to memory cache
            expire_time = datetime.utcnow() + timedelta(seconds=ttl)
            self.memory_cache[key] = {
                'value': serialized_value,
                'expires': expire_time
            }
            logger.debug(f"Cached data in memory with key: {key}")
            return True
            
        except Exception as e:
            logger.error(f"Error caching data: {e}")
            return False
    
    def get(self, key: str) -> Optional[Any]:
        try:
            # Try Redis first
            if self.redis_client:
                try:
                    data = self.redis_client.get(key)
                    if data:
                        logger.debug(f"Retrieved data from Redis with key: {key}")
                        return self._process_cached_data(data)
                except Exception as e:
                    logger.warning(f"Redis get failed: {e}")
            
            # Fallback to memory cache
            cached_item = self.memory_cache.get(key)
            if cached_item:
                if datetime.utcnow() < cached_item['expires']:
                    logger.debug(f"Retrieved data from memory cache with key: {key}")
                    return self._process_cached_data(cached_item['value'])
                else:
                    # Expired, remove from memory cache
                    del self.memory_cache[key]
            
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving cached data: {e}")
            return None
    
    def _process_cached_data(self, data: str) -> Any:
        try:
            parsed_data = json.loads(data)
            
            # Check if it's flight data
            if isinstance(parsed_data, dict) and 'data' in parsed_data and 'timestamp' in parsed_data:
                return self._deserialize_flights(data)
            
            return parsed_data
            
        except json.JSONDecodeError:
            # If it's not JSON, return as string
            return data
        except Exception as e:
            logger.error(f"Error processing cached data: {e}")
            return None
    
    def delete(self, key: str) -> bool:
        try:
            deleted = False
            
            # Delete from Redis
            if self.redis_client:
                try:
                    result = self.redis_client.delete(key)
                    deleted = bool(result)
                except Exception as e:
                    logger.warning(f"Redis delete failed: {e}")
            
            # Delete from memory cache
            if key in self.memory_cache:
                del self.memory_cache[key]
                deleted = True
            
            if deleted:
                logger.debug(f"Deleted cache key: {key}")
            
            return deleted
            
        except Exception as e:
            logger.error(f"Error deleting cached data: {e}")
            return False
    
    def clear_all(self) -> bool:
        try:
            cleared = False
            
            # Clear Redis
            if self.redis_client:
                try:
                    self.redis_client.flushdb()
                    cleared = True
                    logger.info("Cleared Redis cache")
                except Exception as e:
                    logger.warning(f"Redis clear failed: {e}")
            
            # Clear memory cache
            self.memory_cache.clear()
            cleared = True
            logger.info("Cleared memory cache")
            
            return cleared
            
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
            return False
    
    def get_cache_info(self) -> dict:
        info = {
            'redis_connected': self.redis_client is not None,
            'memory_cache_size': len(self.memory_cache),
            'default_ttl': self.default_ttl
        }
        
        if self.redis_client:
            try:
                redis_info = self.redis_client.info()
                info['redis_info'] = {
                    'connected_clients': redis_info.get('connected_clients', 0),
                    'used_memory_human': redis_info.get('used_memory_human', 'N/A'),
                    'keyspace_hits': redis_info.get('keyspace_hits', 0),
                    'keyspace_misses': redis_info.get('keyspace_misses', 0)
                }
            except Exception as e:
                logger.warning(f"Failed to get Redis info: {e}")
        
        return info