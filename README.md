# Vehicle Rental & Fleet Management System

A standalone software system for managing vehicle fleets, rental contracts, dynamic duration-based pricing, and return inspections.


## Structure
* `models.py`: Vehicle, Customer, RentalContract, and Status definitions.
* `exceptions.py`: Custom domain exceptions for fleet and rental violations.
* `services.py`: Rental pricing calculation engine and fleet dispatch manager.
* `tests/`: Automated unit and parameterized test suite.


## Quick Start
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pytest