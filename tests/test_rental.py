import pytest
from datetime import date
from exceptions import ValidationError, UnderageDriverError, VehicleUnavailableError
from models import VehicleCategory, VehicleStatus, Customer
from services import RentalPricingEngine, RentalFleetManager

@pytest.mark.parametrize("category,base_rate,days,expected", [
    (VehicleCategory.ECONOMY, 40.0, 3, 120.0),
    (VehicleCategory.SEDAN, 40.0, 7, 327.6),   # 10% discount applied
    (VehicleCategory.ECONOMY, 50.0, 30, 1200.0), # 20% discount applied
])
def test_rental_pricing_matrix(category, base_rate, days, expected, economy_car, adult_driver):
    economy_car.category = category
    economy_car.base_daily_rate = base_rate
    price = RentalPricingEngine.calculate_rental_price(economy_car, adult_driver, days)
    assert price == expected

def test_underage_driver_rejection(economy_car):
    teen_customer = Customer(full_name="Minor", birth_date=date(date.today().year - 19, 1, 1))
    manager = RentalFleetManager()
    manager.register_vehicle(economy_car)

    with pytest.raises(UnderageDriverError) as exc:
        manager.dispatch_rental(economy_car.id, teen_customer, 3)
    assert "at least 20 years old" in str(exc.value)

def test_prevent_renting_unavailable_car(economy_car, adult_driver):
    economy_car.status = VehicleStatus.MAINTENANCE
    manager = RentalFleetManager()
    manager.register_vehicle(economy_car)

    with pytest.raises(VehicleUnavailableError):
        manager.dispatch_rental(economy_car.id, adult_driver, 2)

def test_dispatch_and_return_cycle(economy_car, adult_driver):
    manager = RentalFleetManager()
    manager.register_vehicle(economy_car)

    contract = manager.dispatch_rental(economy_car.id, adult_driver, 4)
    assert economy_car.status == VehicleStatus.RENTED
    assert contract.is_active is True

    deposit_refund = manager.return_vehicle(contract.id, excess_damage=False, added_mileage_km=250)
    assert deposit_refund == contract.security_deposit
    assert economy_car.status == VehicleStatus.AVAILABLE
    assert economy_car.mileage_km == 10250

def test_missing_license(fleet_manager):
    driver = Customer(license_number="  ", birth_date=birth_date_for_age(30))
    with pytest.raises(ValidationError):
        fleet_manager.dispatch_rental(next(iter(fleet_manager.fleet)), driver, 1)
