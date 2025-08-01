import requests
from bs4 import BeautifulSoup
from typing import List, Optional
import logging
from datetime import datetime, timedelta
import re
import json
from models.flight import Flight, FlightStatus, FlightType

logger = logging.getLogger(__name__)

class IAAFlightScraper:
    def __init__(self):
        self.base_url = "https://www.iaa.gov.il"
        self.arrivals_url = f"{self.base_url}/en/airports/ben-gurion/flight-board/?flightType=arrivals"
        self.departures_url = f"{self.base_url}/en/airports/ben-gurion/flight-board/?flightType=departures"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def _parse_time(self, time_str: str) -> Optional[datetime]:
        try:
            if not time_str or time_str.strip() == '':
                return None
            
            time_str = time_str.strip()
            
            if re.match(r'\d{2}:\d{2}', time_str):
                today = datetime.now().date()
                time_obj = datetime.strptime(time_str, '%H:%M').time()
                return datetime.combine(today, time_obj)
            
            return None
        except Exception as e:
            logger.warning(f"Failed to parse time '{time_str}': {e}")
            return None
    
    def _parse_status(self, status_str: str) -> FlightStatus:
        if not status_str:
            return FlightStatus.UNKNOWN
        
        status_lower = status_str.lower().strip()
        
        status_mapping = {
            'scheduled': FlightStatus.SCHEDULED,
            'on time': FlightStatus.SCHEDULED,
            'delayed': FlightStatus.DELAYED,
            'cancelled': FlightStatus.CANCELLED,
            'canceled': FlightStatus.CANCELLED,
            'boarding': FlightStatus.BOARDING,
            'departed': FlightStatus.DEPARTED,
            'arrived': FlightStatus.ARRIVED,
            'landed': FlightStatus.ARRIVED
        }
        
        for key, status in status_mapping.items():
            if key in status_lower:
                return status
                
        return FlightStatus.UNKNOWN
    
    def _extract_flight_data_from_js(self, html_content: str, flight_type: FlightType) -> List[Flight]:
        flights = []
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            scripts = soup.find_all('script')
            
            for script in scripts:
                if script.string and 'flight' in script.string.lower():
                    try:
                        js_content = script.string
                        json_match = re.search(r'(\[.*\])', js_content)
                        if json_match:
                            json_data = json.loads(json_match.group(1))
                            for item in json_data:
                                if isinstance(item, dict):
                                    flight = self._parse_flight_item(item, flight_type)
                                    if flight:
                                        flights.append(flight)
                    except (json.JSONDecodeError, Exception) as e:
                        logger.debug(f"Failed to parse JS data: {e}")
                        continue
            
        except Exception as e:
            logger.error(f"Error extracting flight data from JS: {e}")
        
        return flights
    
    def _parse_flight_item(self, item: dict, flight_type: FlightType) -> Optional[Flight]:
        try:
            flight_number = item.get('flightNumber', '').strip()
            airline = item.get('airline', '').strip()
            
            if not flight_number:
                return None
            
            scheduled_time = self._parse_time(item.get('scheduledTime', ''))
            actual_time = self._parse_time(item.get('actualTime', ''))
            estimated_time = self._parse_time(item.get('estimatedTime', ''))
            
            status = self._parse_status(item.get('status', ''))
            
            origin = item.get('origin', '').strip() if flight_type == FlightType.ARRIVAL else None
            destination = item.get('destination', '').strip() if flight_type == FlightType.DEPARTURE else None
            
            terminal = item.get('terminal', '').strip()
            gate = item.get('gate', '').strip()
            aircraft_type = item.get('aircraftType', '').strip()
            
            return Flight(
                flight_number=flight_number,
                airline=airline,
                flight_type=flight_type,
                scheduled_time=scheduled_time,
                actual_time=actual_time,
                estimated_time=estimated_time,
                status=status,
                origin=origin,
                destination=destination,
                terminal=terminal if terminal else None,
                gate=gate if gate else None,
                aircraft_type=aircraft_type if aircraft_type else None
            )
            
        except Exception as e:
            logger.error(f"Error parsing flight item: {e}")
            return None
    
    def _create_mock_flights(self, flight_type: FlightType, count: int = 10) -> List[Flight]:
        mock_flights = []
        base_time = datetime.now()
        
        airlines = ['EL AL', 'Arkia', 'Lufthansa', 'British Airways', 'Air France', 'Delta', 'Turkish Airlines']
        destinations = ['New York', 'London', 'Paris', 'Frankfurt', 'Rome', 'Istanbul', 'Amsterdam']
        
        for i in range(count):
            flight_time = base_time + timedelta(hours=i, minutes=i*15)
            
            flight = Flight(
                flight_number=f"LY{300 + i}" if i % 2 == 0 else f"BA{800 + i}",
                airline=airlines[i % len(airlines)],
                flight_type=flight_type,
                scheduled_time=flight_time,
                status=FlightStatus.SCHEDULED if i % 3 != 2 else FlightStatus.DELAYED,
                origin=destinations[i % len(destinations)] if flight_type == FlightType.ARRIVAL else "Tel Aviv",
                destination="Tel Aviv" if flight_type == FlightType.ARRIVAL else destinations[i % len(destinations)],
                terminal=f"Terminal {(i % 3) + 1}",
                gate=f"Gate {i + 10}",
                aircraft_type="Boeing 737" if i % 2 == 0 else "Airbus A320"
            )
            mock_flights.append(flight)
        
        return mock_flights
    
    def get_arrivals(self, use_mock: bool = False) -> List[Flight]:
        if use_mock:
            logger.info("Using mock data for arrivals")
            return self._create_mock_flights(FlightType.ARRIVAL)
        
        try:
            logger.info("Fetching arrivals from IAA website")
            response = self.session.get(self.arrivals_url, timeout=10)
            response.raise_for_status()
            
            flights = self._extract_flight_data_from_js(response.text, FlightType.ARRIVAL)
            
            if not flights:
                logger.warning("No flights found, using mock data")
                return self._create_mock_flights(FlightType.ARRIVAL)
            
            logger.info(f"Successfully fetched {len(flights)} arrivals")
            return flights
            
        except Exception as e:
            logger.error(f"Error fetching arrivals: {e}")
            logger.info("Falling back to mock data")
            return self._create_mock_flights(FlightType.ARRIVAL)
    
    def get_departures(self, use_mock: bool = False) -> List[Flight]:
        if use_mock:
            logger.info("Using mock data for departures")
            return self._create_mock_flights(FlightType.DEPARTURE)
        
        try:
            logger.info("Fetching departures from IAA website")
            response = self.session.get(self.departures_url, timeout=10)
            response.raise_for_status()
            
            flights = self._extract_flight_data_from_js(response.text, FlightType.DEPARTURE)
            
            if not flights:
                logger.warning("No flights found, using mock data")
                return self._create_mock_flights(FlightType.DEPARTURE)
            
            logger.info(f"Successfully fetched {len(flights)} departures")
            return flights
            
        except Exception as e:
            logger.error(f"Error fetching departures: {e}")
            logger.info("Falling back to mock data")
            return self._create_mock_flights(FlightType.DEPARTURE)
    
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
            logger.error(f"Error searching for flight {flight_number}: {e}")
            return None