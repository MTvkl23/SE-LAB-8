from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, date
from typing import Optional
import uuid

class VehicleCategory(Enum):
    ECONOMY = "economy"
    SEDAN = "sedan"
    SUV = "suv"
    LUXURY = "luxury"
    ELECTRIC = "electric"

class VehicleStatus(Enum):
    AVAILABLE = "available"
    RENTED = "rented"
    MAINTENANCE = "maintenance"

@dataclass
class Vehicle:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    license_plate: str = ""
    model_name: str = ""
    category: VehicleCategory = VehicleCategory.ECONOMY
    base_daily_rate: float = 40.0
    mileage_km: int = 10000
    status: VehicleStatus = VehicleStatus.AVAILABLE

@dataclass
class Customer:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    full_name: str = ""
    license_number: str = ""
    birth_date: date = field(default_factory=lambda: date(2000, 1, 1))

    @property
    def age(self) -> int:
        today = date.today()
        return today.year - self.birth_date.year - (
            (today.month, today.day) < (self.birth_date.month, self.birth_date.day)
        )

@dataclass
class RentalContract:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    vehicle_id: str = ""
    customer_id: str = ""
    days_count: int = 1
    daily_price: float = 0.0
    total_amount: float = 0.0
    security_deposit: float = 200.0
    damage_fee: float = 0.0
    is_active: bool = True
    start_time: datetime = field(default_factory=datetime.utcnow)
