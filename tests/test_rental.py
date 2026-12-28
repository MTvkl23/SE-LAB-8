import pytest
from conftest import birth_date_for_age
from exceptions import (ValidationError, UnderageDriverError,
                        VehicleUnavailableError, ContractViolationError)
from models import Vehicle, Customer, VehicleCategory, VehicleStatus
from services import RentalPricingEngine


@pytest.mark.parametrize("category,days,age,expected", [
    (VehicleCategory.ECONOMY, 1, 35, 100.0),
    (VehicleCategory.ECONOMY, 7, 35, 630.0),
    (VehicleCategory.ECONOMY, 30, 35, 2250.0),
    (VehicleCategory.SUV, 1, 22, 195.0),
    (VehicleCategory.SUV, 7, 22, 1246.0),
    (VehicleCategory.SUV, 30, 35, 3825.0),
    (VehicleCategory.LUXURY, 1, 35, 250.0),
    (VehicleCategory.LUXURY, 7, 35, 1575.0),
    (VehicleCategory.LUXURY, 30, 22, 6375.0),
    (VehicleCategory.ELECTRIC, 1, 35, 150.0),
])
def test_rental_pricing_matrix(category, days, age, expected):
    car = Vehicle(category=category, base_daily_rate=100.0)
    driver = Customer(birth_date=birth_date_for_age(age))
    price = RentalPricingEngine.calculate_rental_price(car, driver, days)
    assert price == pytest.approx(expected)


def test_underage_driver_rejection(fleet_manager):
    teen = Customer(full_name="Minor", license_number="DL-1",
                    birth_date=birth_date_for_age(19))
    car_id = next(iter(fleet_manager.fleet))
    with pytest.raises(UnderageDriverError, match="at least 20"):
        fleet_manager.dispatch_rental(car_id, teen, 3)


def test_prevent_renting_car_in_maintenance(fleet_manager, adult_driver):
    car = next(iter(fleet_manager.fleet.values()))
    car.status = VehicleStatus.MAINTENANCE
    with pytest.raises(VehicleUnavailableError):
        fleet_manager.dispatch_rental(car.id, adult_driver, 2)


@pytest.mark.parametrize("damaged,refund,status", [
    (False, 200.0, VehicleStatus.AVAILABLE),
    (True, 0.0, VehicleStatus.MAINTENANCE),
])
def test_dispatch_and_return_cycle(fleet_manager, adult_driver, damaged, refund, status):
    car = next(iter(fleet_manager.fleet.values()))
    contract = fleet_manager.dispatch_rental(car.id, adult_driver, 4)
    assert car.status == VehicleStatus.RENTED

    assert fleet_manager.return_vehicle(contract.id, damaged, 250) == refund
    assert contract.damage_fee == (200.0 if damaged else 0.0)
    assert contract.is_active is False
    assert car.status == status
    assert car.mileage_km == 10250


@pytest.mark.parametrize("plate", ["11a111", " 11 A 111 ", "   "])
def test_invalid_or_duplicate_plate(fleet_manager, plate):
    with pytest.raises(ValidationError):
        fleet_manager.register_vehicle(Vehicle(license_plate=plate))


def test_missing_license(fleet_manager):
    driver = Customer(license_number="  ", birth_date=birth_date_for_age(30))
    with pytest.raises(ValidationError):
        fleet_manager.dispatch_rental(next(iter(fleet_manager.fleet)), driver, 1)


def test_unknown_vehicle(fleet_manager, adult_driver):
    with pytest.raises(ValidationError):
        fleet_manager.dispatch_rental("nope", adult_driver, 1)


def test_zero_days(economy_car, adult_driver):
    with pytest.raises(ValidationError):
        RentalPricingEngine.calculate_rental_price(economy_car, adult_driver, 0)


def test_unknown_contract(fleet_manager):
    with pytest.raises(ContractViolationError):
        fleet_manager.return_vehicle("nope", False, 0)