import pytest
from datetime import date
from models import Vehicle, Customer, VehicleCategory, VehicleStatus
from services import RentalFleetManager


def birth_date_for_age(age: int) -> date:
    return date(date.today().year - age, 1, 1)


@pytest.fixture
def economy_car():
    return Vehicle(license_plate="12A345", model_name="Toyota Yaris",
                   category=VehicleCategory.ECONOMY, base_daily_rate=30.0)


@pytest.fixture
def adult_driver():
    return Customer(full_name="David Miller", license_number="DL-99012",
                    birth_date=birth_date_for_age(35))


@pytest.fixture
def fleet_manager():
    manager = RentalFleetManager()
    vehicles = [
        Vehicle(license_plate="11A111", model_name="Yaris", category=VehicleCategory.ECONOMY),
        Vehicle(license_plate="22B222", model_name="RAV4", category=VehicleCategory.SUV),
        Vehicle(license_plate="33C333", model_name="BMW 7", category=VehicleCategory.LUXURY),
    ]
    for v in vehicles:
        manager.register_vehicle(v)
    initial = {v.id: (v.mileage_km, v.status) for v in vehicles}

    yield manager

    for v in vehicles:
        v.mileage_km, v.status = initial[v.id]