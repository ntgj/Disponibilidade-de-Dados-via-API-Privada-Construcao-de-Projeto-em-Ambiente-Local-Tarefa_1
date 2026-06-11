from sqlalchemy import create_engine, MetaData, select
from faker import Faker
from hashlib import sha256
from decimal import Decimal
import random
import uuid

metadata = MetaData()

engine = create_engine(
    "postgresql://postgres:password@localhost:5432/fakedata"
)

with engine.begin() as conn:
    metadata.reflect(conn)

PRODUCTS = [
    "Notebook", "Smartphone", "Tablet", "Monitor", "Teclado Mecânico",
    "Mouse Gamer", "Headset", "Webcam", "SSD 1TB", "Memória RAM 16GB",
    "Impressora", "Roteador Wi-Fi", "HD Externo", "Placa de Vídeo",
    "Fonte ATX", "Gabinete Gamer", "Processador", "Placa-Mãe",
    "Smart TV 55\"", "Caixa de Som Bluetooth",
]


def insert_data(table_name, n_records):
    faker = Faker("pt_BR")
    if table_name not in metadata.tables.keys():
        raise Exception(f"Table {table_name} not exists")

    with engine.begin() as conn:
        for _ in range(n_records):
            table = metadata.tables[table_name]

            if table_name == "customers":
                insert_command = table.insert().values(
                    cd_customer=sha256(faker.cpf().encode("utf-8")).hexdigest(),
                    nm_customer=faker.name(),
                    st_email=faker.email(),
                    st_phone=faker.phone_number(),
                    sg_state=faker.state_abbr(),
                    dt_birth=faker.date_of_birth(minimum_age=18, maximum_age=80)
                )
                conn.execute(insert_command)

            elif table_name == "purchases":
                # Fetch all existing customer codes to ensure referential integrity
                customers_table = metadata.tables["customers"]
                result = conn.execute(select(customers_table.c.cd_customer))
                customer_ids = [row[0] for row in result.fetchall()]

                if not customer_ids:
                    raise Exception(
                        "No customers found. Populate the 'customers' table first."
                    )

                for _ in range(n_records):
                    qt_items = random.randint(1, 10)
                    vl_unit_price = Decimal(str(round(random.uniform(29.90, 4999.90), 2)))
                    vl_freight = Decimal(str(round(random.uniform(0.00, 199.90), 2)))
                    vl_total = (qt_items * vl_unit_price) + vl_freight

                    insert_command = table.insert().values(
                        cd_purchase=str(uuid.uuid4()),
                        cd_customer=random.choice(customer_ids),
                        dt_purchase=faker.date_between(start_date="-2y", end_date="today"),
                        nm_product=random.choice(PRODUCTS),
                        qt_items=qt_items,
                        vl_unit_price=vl_unit_price,
                        vl_freight=vl_freight,
                        vl_total=vl_total,
                    )
                    conn.execute(insert_command)


if __name__ == "__main__":
    insert_data("customers", 100)
    insert_data("purchases", 300)