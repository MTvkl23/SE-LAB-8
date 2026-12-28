class CarRentalException(Exception):
    """Base domain exception for car rental system."""
    pass

class ValidationError(CarRentalException):
    pass

class VehicleUnavailableError(CarRentalException):
    pass

class UnderageDriverError(CarRentalException):
    pass

class ContractViolationError(CarRentalException):
    pass
