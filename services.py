from typing import Dict, List
from datetime import date
from exceptions import (
    ValidationError, VehicleUnavailableError, 
    UnderageDriverError, ContractViolationError
)
from models import Vehicle, Customer, RentalContract, VehicleCategory, VehicleStatus

class RentalPricingEngine:
    CATEGORY_FACTORS = {
        VehicleCategory.ECONOMY: 1.0,
        VehicleCategory.SEDAN: 1.3,
        VehicleCategory.SUV: 1.7,
        VehicleCategory.LUXURY: 2.5,
        VehicleCategory.ELECTRIC: 1.5
    }

    YOUNG_DRIVER_AGE_THRESHOLD = 25
    YOUNG_DRIVER_SURCHARGE_PER_DAY = 25.0
    MONTHLY_DISCOUNT_FACTOR = 0.75

    @classmethod
    def calculate_rental_price(cls, vehicle: Vehicle, customer: Customer, days: int) -> float:
        if days <= 0:
            raise ValidationError("Rental duration must be at least 1 day.")

        factor = cls.CATEGORY_FACTORS.get(vehicle.category, 1.0)
        daily_rate = vehicle.base_daily_rate * factor

        # Duration-based discount
        if days >= 30:
            daily_rate *= cls.MONTHLY_DISCOUNT_FACTOR  # 25% monthly discount
        elif days >= 7:
            daily_rate *= 0.90  # 10% weekly discount

        subtotal = daily_rate * days

        # Young driver surcharge
        if customer.age < cls.YOUNG_DRIVER_AGE_THRESHOLD:
            subtotal += (cls.YOUNG_DRIVER_SURCHARGE_PER_DAY * days)

        return round(subtotal, 2)


class RentalFleetManager:
    MINIMUM_AGE_LIMIT = 20

    def __init__(self):
        self.fleet: Dict[str, Vehicle] = {}
        self.contracts: List[RentalContract] = []

    def register_vehicle(self, vehicle: Vehicle) -> None:
        plate = vehicle.license_plate.replace(" ", "").upper()
        if not plate:
            raise ValidationError("License plate is required.")
        vehicle.license_plate = plate
        if plate in [v.license_plate for v in self.fleet.values()]:
            raise ValidationError(f"Plate {vehicle.license_plate} already registered.")
        self.fleet[vehicle.id] = vehicle

    def dispatch_rental(self, vehicle_id: str, customer: Customer, days: int) -> RentalContract:
        if customer.age < self.MINIMUM_AGE_LIMIT:
            raise UnderageDriverError(f"Customer must be at least {self.MINIMUM_AGE_LIMIT} years old.")

        if not customer.license_number.strip():
            raise ValidationError("Driver license number is required.!!!!")

        vehicle = self.fleet.get(vehicle_id)
        if not vehicle:
            raise ValidationError("Vehicle not found in fleet.")

        if vehicle.status != VehicleStatus.AVAILABLE:
            raise VehicleUnavailableError(f"Vehicle {vehicle.model_name} is currently {vehicle.status.value}.")

        total_price = RentalPricingEngine.calculate_rental_price(vehicle, customer, days)
        vehicle.status = VehicleStatus.RENTED

        contract = RentalContract(
            vehicle_id=vehicle.id,
            customer_id=customer.id,
            days_count=days,
            daily_price=round(total_price / days, 2),
            total_amount=total_price,
            is_active=True
        )
        self.contracts.append(contract)
        return contract

    def return_vehicle(self, contract_id: str, excess_damage: bool, added_mileage_km: int) -> float:
        contract = next((c for c in self.contracts if c.id == contract_id and c.is_active), None)
        if not contract:
            raise ContractViolationError("Active rental contract not found.")

        vehicle = self.fleet[contract.vehicle_id]
        vehicle.status = VehicleStatus.AVAILABLE
        vehicle.mileage_km += max(0, added_mileage_km)
        contract.is_active = False

        refund = contract.security_deposit
        if excess_damage:
            contract.damage_fee = contract.security_deposit
            vehicle.status = VehicleStatus.MAINTENANCE
            refund = 0.0

        return refund
