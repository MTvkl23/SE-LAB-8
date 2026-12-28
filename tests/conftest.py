import pytest
from datetime import date
from models import Vehicle, Customer, VehicleCategory, VehicleStatus

def birth_date_for_age(age: int) -> date:
    return date(date.today().year - age, 1, 1)

@pytest.fixture
def economy_car():
    return Vehicle(
        license_plate="12A345",
        model_name="Toyota Yaris",
        category=VehicleCategory.ECONOMY,
        base_daily_rate=30.0,
        status=VehicleStatus.AVAILABLE
    )

@pytest.fixture
def luxury_suv():
    return Vehicle(
        license_plate="88B999",
        model_name="Range Rover Sport",
        category=VehicleCategory.LUXURY,
        base_daily_rate=100.0,
        status=VehicleStatus.AVAILABLE
    )

@pytest.fixture
def adult_driver():
    return Customer(
        full_name="David Miller",
        license_number="DL-99012",
        birth_date=date(1990, 5, 15)
    )

@pytest.fixture
def young_driver():
    return Customer(
        full_name="Leo Vance",
        license_number="DL-44123",
        birth_date=date(2003, 8, 20)
    )
