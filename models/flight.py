from dataclasses import dataclass
from typing import Optional, List
from datetime import datetime
from enum import Enum

class FlightStatus(Enum):
    SCHEDULED = "scheduled"
    DELAYED = "delayed"
    CANCELLED = "cancelled"
    BOARDING = "boarding"
    DEPARTED = "departed"
    ARRIVED = "arrived"
    UNKNOWN = "unknown"

class FlightType(Enum):
    ARRIVAL = "arrival"
    DEPARTURE = "departure"

@dataclass
class Flight:
    flight_number: str
    airline: str
    flight_type: FlightType
    scheduled_time: datetime
    actual_time: Optional[datetime] = None
    estimated_time: Optional[datetime] = None
    status: FlightStatus = FlightStatus.SCHEDULED
    origin: Optional[str] = None
    destination: Optional[str] = None
    terminal: Optional[str] = None
    gate: Optional[str] = None
    aircraft_type: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            'flight_number': self.flight_number,
            'airline': self.airline,
            'flight_type': self.flight_type.value,
            'scheduled_time': self.scheduled_time.isoformat() if self.scheduled_time else None,
            'actual_time': self.actual_time.isoformat() if self.actual_time else None,
            'estimated_time': self.estimated_time.isoformat() if self.estimated_time else None,
            'status': self.status.value,
            'origin': self.origin,
            'destination': self.destination,
            'terminal': self.terminal,
            'gate': self.gate,
            'aircraft_type': self.aircraft_type
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Flight':
        return cls(
            flight_number=data['flight_number'],
            airline=data['airline'],
            flight_type=FlightType(data['flight_type']),
            scheduled_time=datetime.fromisoformat(data['scheduled_time']) if data.get('scheduled_time') else None,
            actual_time=datetime.fromisoformat(data['actual_time']) if data.get('actual_time') else None,
            estimated_time=datetime.fromisoformat(data['estimated_time']) if data.get('estimated_time') else None,
            status=FlightStatus(data.get('status', 'scheduled')),
            origin=data.get('origin'),
            destination=data.get('destination'),
            terminal=data.get('terminal'),
            gate=data.get('gate'),
            aircraft_type=data.get('aircraft_type')
        )

@dataclass
class FlightResponse:
    flights: List[Flight]
    total_count: int
    page: int = 1
    per_page: int = 50
    last_updated: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        return {
            'flights': [flight.to_dict() for flight in self.flights],
            'total_count': self.total_count,
            'page': self.page,
            'per_page': self.per_page,
            'last_updated': self.last_updated.isoformat() if self.last_updated else None
        }