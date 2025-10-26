"""
Example: Load sample data into the data warehouse.
"""
import os
from datetime import datetime, timedelta
import random
from dotenv import load_dotenv
from sqlalchemy.orm import Session

from data_warehouse.schemas.star_schema import StarSchema
from data_warehouse.models.dimensions import (
    DateDimension, CustomerDimension, ProductDimension, LocationDimension
)
from data_warehouse.models.facts import SalesFact

load_dotenv()


def generate_sample_data(schema: StarSchema):
    """Generate and load sample data."""
    print("Generating sample data...")

    with schema.Session() as session:
        # Generate date dimension
        print("\nLoading Date Dimension...")
        start_date = datetime(2023, 1, 1)
        for i in range(365):
            current_date = start_date + timedelta(days=i)
            date_dim = DateDimension(
                date_key=int(current_date.strftime('%Y%m%d')),
                full_date=current_date,
                day_of_week=current_date.weekday(),
                day_name=current_date.strftime('%A'),
                day_of_month=current_date.day,
                day_of_year=current_date.timetuple().tm_yday,
                week_of_year=current_date.isocalendar()[1],
                month=current_date.month,
                month_name=current_date.strftime('%B'),
                quarter=(current_date.month - 1) // 3 + 1,
                year=current_date.year,
                is_weekend=current_date.weekday() >= 5,
                is_holiday=False
            )
            session.add(date_dim)
        session.commit()
        print(f"Loaded {365} date records")

        # Generate customer dimension
        print("\nLoading Customer Dimension...")
        cities = ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix']
        states = ['NY', 'CA', 'IL', 'TX', 'AZ']
        segments = ['Retail', 'Corporate', 'Home Office']

        for i in range(100):
            city_idx = i % len(cities)
            customer = CustomerDimension(
                customer_key=f"CUST{i:05d}",
                customer_name=f"Customer {i}",
                email=f"customer{i}@example.com",
                phone=f"555-{i:04d}",
                segment=random.choice(segments),
                country="USA",
                state=states[city_idx],
                city=cities[city_idx],
                postal_code=f"{10000 + i}",
                registration_date=start_date + timedelta(days=random.randint(0, 364))
            )
            session.add(customer)
        session.commit()
        print(f"Loaded 100 customer records")

        # Generate product dimension
        print("\nLoading Product Dimension...")
        categories = ['Electronics', 'Furniture', 'Office Supplies']
        subcategories = {
            'Electronics': ['Phones', 'Computers', 'Accessories'],
            'Furniture': ['Chairs', 'Tables', 'Storage'],
            'Office Supplies': ['Paper', 'Pens', 'Binders']
        }

        for i in range(50):
            category = random.choice(categories)
            product = ProductDimension(
                product_key=f"PROD{i:05d}",
                product_name=f"Product {i}",
                product_category=category,
                product_subcategory=random.choice(subcategories[category]),
                brand=f"Brand {i % 10}",
                supplier=f"Supplier {i % 5}",
                unit_cost=round(random.uniform(10, 500), 2),
                unit_price=round(random.uniform(20, 1000), 2)
            )
            session.add(product)
        session.commit()
        print(f"Loaded 50 product records")

        # Generate location dimension
        print("\nLoading Location Dimension...")
        for i in range(20):
            city_idx = i % len(cities)
            location = LocationDimension(
                location_key=f"LOC{i:05d}",
                location_name=f"Store {i}",
                address=f"{i} Main Street",
                city=cities[city_idx],
                state=states[city_idx],
                country="USA",
                postal_code=f"{10000 + i}",
                region="North" if i < 10 else "South",
                latitude=round(random.uniform(25, 48), 6),
                longitude=round(random.uniform(-120, -70), 6)
            )
            session.add(location)
        session.commit()
        print(f"Loaded 20 location records")

        # Generate sales facts
        print("\nLoading Sales Facts...")
        date_records = session.query(DateDimension).all()
        customer_records = session.query(CustomerDimension).all()
        product_records = session.query(ProductDimension).all()
        location_records = session.query(LocationDimension).all()

        for i in range(1000):
            date_dim = random.choice(date_records)
            customer = random.choice(customer_records)
            product = random.choice(product_records)
            location = random.choice(location_records)

            quantity = random.randint(1, 10)
            unit_price = product.unit_price
            discount = round(random.uniform(0, 0.3), 2)
            tax_rate = 0.08
            subtotal = quantity * unit_price * (1 - discount)
            tax = subtotal * tax_rate
            total = subtotal + tax
            cost = quantity * product.unit_cost
            profit = total - cost

            sale = SalesFact(
                date_key=date_dim.id,
                customer_key=customer.id,
                product_key=product.id,
                location_key=location.id,
                time_key=1,  # Simplified for example
                quantity=quantity,
                unit_price=unit_price,
                discount=discount,
                tax=tax,
                total_amount=total,
                profit=profit,
                cost=cost,
                transaction_id=f"TXN{i:08d}",
                order_id=f"ORD{i:06d}"
            )
            session.add(sale)

        session.commit()
        print(f"Loaded 1000 sales records")

    print("\nSample data loaded successfully!")


def main():
    """Main function."""
    database_url = os.getenv("DW_DATABASE_URL", "duckdb:///data_warehouse.db")
    schema = StarSchema(database_url)

    generate_sample_data(schema)


if __name__ == "__main__":
    main()
