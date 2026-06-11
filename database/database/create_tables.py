from sqlalchemy import create_engine, MetaData, Table, Column, String, Date, Integer, Numeric, ForeignKey

engine = create_engine(
    "postgresql://postgres:password@localhost:5432/fakedata"
)

metadata = MetaData()

customers_table = Table(
    "customers",
    metadata,
    Column("cd_customer", String(256), primary_key=True),
    Column("nm_customer", String(135), nullable=False),
    Column("st_email", String(135), nullable=False),
    Column("st_phone", String(135), nullable=False),
    Column("sg_state", String(2), nullable=False),
    Column("dt_birth", Date, nullable=False)
)

purchases_table = Table(
    "purchases",
    metadata,
    Column("cd_purchase", String(256), primary_key=True),
    Column("cd_customer", String(256), ForeignKey("customers.cd_customer"), nullable=False),
    Column("dt_purchase", Date, nullable=False),
    Column("nm_product", String(255), nullable=False),
    Column("qt_items", Integer, nullable=False),
    Column("vl_unit_price", Numeric(10, 2), nullable=False),
    Column("vl_freight", Numeric(10, 2), nullable=False),
    Column("vl_total", Numeric(10, 2), nullable=False),
)

with engine.begin() as conn:
    metadata.create_all(conn)
    for table in metadata.tables.keys():
        print(f"{table} sucessfully created!")