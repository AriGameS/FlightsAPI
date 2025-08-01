import requests
from typing import List, Optional
import logging
from datetime import datetime
from models.flight import Flight, FlightStatus, FlightType

logger = logging.getLogger(__name__)

class AviationEdgeClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.base_url = "https://aviation-edge.com/v2/public"
        self.tlv_iata = "TLV"
        self.session = requests.Session()
    
    def _parse_aviation_edge_flight(self, data: dict, flight_type: FlightType) -> Optional[Flight]:
        try:
            flight_number = data.get('flight', {}).get('number', '').strip()
            airline_name = data.get('airline', {}).get('name', '').strip()
            
            if not flight_number:
                return None
            
            scheduled_time_str = data.get('departure', {}).get('scheduledTime') if flight_type == FlightType.DEPARTURE else data.get('arrival', {}).get('scheduledTime')
            actual_time_str = data.get('departure', {}).get('actualTime') if flight_type == FlightType.DEPARTURE else data.get('arrival', {}).get('actualTime')
            estimated_time_str = data.get('departure', {}).get('estimatedTime') if flight_type == FlightType.DEPARTURE else data.get('arrival', {}).get('estimatedTime')
            
            scheduled_time = self._parse_datetime(scheduled_time_str)
            actual_time = self._parse_datetime(actual_time_str)
            estimated_time = self._parse_datetime(estimated_time_str)
            
            status_str = data.get('flight', {}).get('status', 'scheduled')
            status = self._parse_status(status_str)
            
            if flight_type == FlightType.ARRIVAL:
                origin = data.get('departure', {}).get('iataCode', '')
                destination = self.tlv_iata
            else:
                origin = self.tlv_iata
                destination = data.get('arrival', {}).get('iataCode', '')
            
            terminal = data.get('arrival', {}).get('terminal') if flight_type == FlightType.ARRIVAL else data.get('departure', {}).get('terminal')
            gate = data.get('arrival', {}).get('gate') if flight_type == FlightType.ARRIVAL else data.get('departure', {}).get('gate')
            
            aircraft_type = data.get('aircraft', {}).get('modelText', '')
            
            return Flight(
                flight_number=flight_number,
                airline=airline_name,
                flight_type=flight_type,
                scheduled_time=scheduled_time,
                actual_time=actual_time,
                estimated_time=estimated_time,
                status=status,
                origin=origin,
                destination=destination,
                terminal=terminal,
                gate=gate,
                aircraft_type=aircraft_type
            )
            
        except Exception as e:
            logger.error(f"Error parsing Aviation Edge flight data: {e}")
            return None
    
    def _parse_datetime(self, datetime_str: str) -> Optional[datetime]:
        try:
            if not datetime_str:
                return None
            
            formats = [
                '%Y-%m-%dT%H:%M:%S.%fZ',
                '%Y-%m-%dT%H:%M:%SZ',
                '%Y-%m-%d %H:%M:%S',
                '%Y-%m-%dT%H:%M:%S'
            ]
            
            for fmt in formats:
                try:
                    return datetime.strptime(datetime_str, fmt)
                except ValueError:
                    continue
            
            return None
            
        except Exception as e:
            logger.warning(f"Failed to parse datetime '{datetime_str}': {e}")
            return None
    
    def _parse_status(self, status_str: str) -> FlightStatus:
        if not status_str:
            return FlightStatus.UNKNOWN
        
        status_lower = status_str.lower().strip()
        
        status_mapping = {
            'scheduled': FlightStatus.SCHEDULED,
            'active': FlightStatus.SCHEDULED,
            'delayed': FlightStatus.DELAYED,
            'cancelled': FlightStatus.CANCELLED,
            'canceled': FlightStatus.CANCELLED,
            'diverted': FlightStatus.DELAYED,
            'landed': FlightStatus.ARRIVED,
            'arrived': FlightStatus.ARRIVED
        }
        
        for key, status in status_mapping.items():
            if key in status_lower:
                return status
                
        return FlightStatus.UNKNOWN
    
    def get_arrivals(self) -> List[Flight]:
        if not self.api_key:
            logger.warning("No Aviation Edge API key provided")
            return []
        
        try:
            url = f"{self.base_url}/timetable"
            params = {
                'key': self.api_key,
                'iataCode': self.tlv_iata,
                'type': 'arrival'
            }
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            flights = []
            
            for item in data:
                flight = self._parse_aviation_edge_flight(item, FlightType.ARRIVAL)
                if flight:
                    flights.append(flight)
            
            logger.info(f"Fetched {len(flights)} arrivals from Aviation Edge")
            return flights
            
        except Exception as e:
            logger.error(f"Error fetching arrivals from Aviation Edge: {e}")
            return []
    
    def get_departures(self) -> List[Flight]:
        if not self.api_key:
            logger.warning("No Aviation Edge API key provided")
            return []
        
        try:
            url = f"{self.base_url}/timetable"
            params = {
                'key': self.api_key,
                'iataCode': self.tlv_iata,
                'type': 'departure'
            }
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            flights = []
            
            for item in data:
                flight = self._parse_aviation_edge_flight(item, FlightType.DEPARTURE)
                if flight:
                    flights.append(flight)
            
            logger.info(f"Fetched {len(flights)} departures from Aviation Edge")
            return flights
            
        except Exception as e:
            logger.error(f"Error fetching departures from Aviation Edge: {e}")
            return []
    
    def get_flight_by_number(self, flight_number: str) -> Optional[Flight]:
        try:
            arrivals = self.get_arrivals()
            departures = self.get_departures()
            
            all_flights = arrivals + departures
            
            for flight in all_flights:
                if flight.flight_number.upper() == flight_number.upper():
                    return flight
            
            return None
            
        except Exception as e:
            logger.error(f"Error searching for flight {flight_number} in Aviation Edge: {e}")
            return None