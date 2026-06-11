from sqlalchemy import Column, Date, String, Integer, Numeric, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
 
Base = declarative_base()
 
class Customer(Base):
    __tablename__ = "customers"
    cd_customer = Column(String(256), primary_key=True)
    nm_customer = Column(String(135))
    st_email = Column(String(135))
    st_phone = Column(String(135))
    sg_state = Column(String(2))
    dt_birth = Column(Date)
 
class Purchase(Base):
    __tablename__ = "purchases"
    cd_purchase = Column(String(256), primary_key=True)
    cd_customer = Column(String(256), ForeignKey("customers.cd_customer"), nullable=False)
    dt_purchase = Column(Date)
    nm_product = Column(String(255))
    qt_items = Column(Integer)
    vl_unit_price = Column(Numeric(10, 2))
    vl_freight = Column(Numeric(10, 2))
    vl_total = Column(Numeric(10, 2))
 