from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean, Date
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import uuid

Base = declarative_base()

def generate_uuid():
    return str(uuid.uuid4())

class Asset(Base):
    """Maestro de Inventario de Activos para Alquiler"""
    __tablename__ = 'assets'
    id = Column(String, primary_key=True, default=generate_uuid)
    sku = Column(String, unique=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String)
    category = Column(String, default="General")
    unit_of_measure = Column(String, default="Unidad")
    
    # Estados de Stock (Requerimiento Profesional)
    total_stock = Column(Integer, default=0)
    available_stock = Column(Integer, default=0)
    rented_stock = Column(Integer, default=0)
    maintenance_stock = Column(Integer, default=0)
    lost_damaged_stock = Column(Integer, default=0)
    
    daily_rental_rate = Column(Float, default=0.0) # Precio base por día

class Client(Base):
    """Maestro de Clientes"""
    __tablename__ = 'clients'
    id = Column(String, primary_key=True, default=generate_uuid)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    phone = Column(String)
    address = Column(String)
    email = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class Rental(Base):
    """Módulo de Alquileres (Cabecera)"""
    __tablename__ = 'rentals'
    id = Column(String, primary_key=True, default=generate_uuid)
    client_id = Column(String, ForeignKey('clients.id'))
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False) # Calculada por días
    status = Column(String, default="ACTIVE") # ACTIVE, RETURNED, OVERDUE, CANCELLED
    notes = Column(String)
    total_price = Column(Float, default=0.0) # Valor final facturado
    actual_return_date = Column(Date) # Fecha real de entrega
    created_at = Column(DateTime, default=datetime.utcnow)
    
    client = relationship("Client")
    items = relationship("RentalItem", back_populates="rental")

class RentalItem(Base):
    """Detalle de productos en un alquiler específico"""
    __tablename__ = 'rental_items'
    id = Column(String, primary_key=True, default=generate_uuid)
    rental_id = Column(String, ForeignKey('rentals.id'))
    asset_id = Column(String, ForeignKey('assets.id'))
    quantity = Column(Integer, nullable=False)
    
    rental = relationship("Rental", back_populates="items")
    asset = relationship("Asset")
