from sqlalchemy.orm import Session
from .models import Asset, Client, Rental, RentalItem
from datetime import datetime, date, timedelta
import pandas as pd

def create_asset(db: Session, sku: str, name: str, total_stock: int, daily_rate: float, category: str = "General"):
    """Crea un nuevo activo e inicializa stock disponible."""
    new_asset = Asset(
        sku=sku,
        name=name,
        total_stock=total_stock,
        available_stock=total_stock,
        daily_rental_rate=daily_rate,
        category=category
    )
    db.add(new_asset)
    db.commit()
    return new_asset

def get_all_assets(db: Session):
    return db.query(Asset).all()

def get_asset_by_id(db: Session, asset_id: str):
    return db.query(Asset).filter(Asset.id == asset_id).first()

def upload_assets_csv(db: Session, df: pd.DataFrame):
    """Carga masiva con validación SKU único."""
    # Columnas esperadas: SKU, Name, TotalStock, DailyRate, Category
    count_new = 0
    count_update = 0
    for _, row in df.iterrows():
        existing = db.query(Asset).filter(Asset.sku == str(row['SKU'])).first()
        if existing:
            existing.name = row['Name']
            existing.total_stock = int(row['TotalStock'])
            # Recalcular disponible (Stock Total - (Alquilado + Mantenimiento + Perdido))
            existing.available_stock = existing.total_stock - (existing.rented_stock + existing.maintenance_stock + existing.lost_damaged_stock)
            existing.daily_rental_rate = float(row['DailyRate'])
            count_update += 1
        else:
            new_a = Asset(
                sku=str(row['SKU']),
                name=row['Name'],
                total_stock=int(row['TotalStock']),
                available_stock=int(row['TotalStock']),
                daily_rental_rate=float(row['DailyRate']),
                category=row.get('Category', 'General')
            )
            db.add(new_a)
            count_new += 1
    db.commit()
    return count_new, count_update

def create_client(db: Session, fname: str, lname: str, phone: str, address: str, email: str = ""):
    client = Client(first_name=fname, last_name=lname, phone=phone, address=address, email=email)
    db.add(client)
    db.commit()
    db.refresh(client)
    return client

def get_all_clients(db: Session):
    return db.query(Client).all()

def create_rental(db: Session, client_id: str, items: list, start_date: date, rental_days: int, notes: str = ""):
    """
    items: list of dicts [{'asset_id': id, 'quantity': qty}]
    Lógica de Disponibilidad (Overbooking check)
    """
    end_date = start_date + timedelta(days=rental_days)
    
    # 1. Validar disponibilidad de TODOS los items primero
    for item in items:
        asset = db.query(Asset).filter(Asset.id == item['asset_id']).first()
        if not asset or asset.available_stock < item['quantity']:
            raise ValueError(f"Stock insuficiente para {asset.sku}: {asset.available_stock} disponibles, {item['quantity']} solicitados.")

    # 2. Si todo OK, crear Alquiler
    rental = Rental(
        client_id=client_id,
        start_date=start_date,
        end_date=end_date,
        status="ACTIVE",
        notes=notes
    )
    db.add(rental)
    db.flush()

    # 3. Procesar transacciones de inventario
    for item in items:
        asset = db.query(Asset).filter(Asset.id == item['asset_id']).first()
        asset.available_stock -= item['quantity']
        asset.rented_stock += item['quantity']
        
        ri = RentalItem(rental_id=rental.id, asset_id=asset.id, quantity=item['quantity'])
        db.add(ri)
    
    db.commit()
    return rental

def process_detailed_return(db: Session, rental_id: str, return_data: list):
    """
    Procesa la devolución detallada de equipos y calcula el cobro final real.
    """
    rental = db.query(Rental).filter(Rental.id == rental_id).first()
    if not rental or rental.status == "RETURNED":
        return False
    
    # 1. Calcular días reales de alquiler
    hoy = date.today()
    dias_reales = (hoy - rental.start_date).days
    if dias_reales <= 0: dias_reales = 1  # Cobro mínimo 1 día
    
    total_cobrado = 0.0
    
    # 2. Reincorporar stock y calcular valor (solo cobramos lo que regresó OK o Mantenimiento?)
    # Usualmente se cobra por todo el tiempo que estuvo por fuera, incluso si se perdió
    for detail in return_data:
        ri = db.query(RentalItem).filter(RentalItem.id == detail['item_id']).first()
        if not ri: continue
        
        asset = ri.asset
        # Siempre restamos del stock alquilado
        asset.rented_stock -= ri.quantity
        
        # Distribuimos según el estado reportado
        asset.available_stock += detail['ok']
        asset.maintenance_stock += detail['maint']
        asset.lost_damaged_stock += detail['lost']
        
        # El cobro es por la cantidad total que salió
        total_cobrado += (ri.quantity * asset.daily_rental_rate * dias_reales)
    
    rental.status = "RETURNED"
    rental.actual_return_date = hoy
    rental.total_price = total_cobrado
    db.commit()
    return True

def get_analytics_revenue(db: Session):
    """Obtiene ingresos por mes/categoría."""
    return db.query(Rental).filter(Rental.status == "RETURNED").all()

def get_pending_returns(db: Session, target_date: date = None):
    """Consolida materiales para recolección inteligente (Logística de Retorno)."""
    query = db.query(Rental).filter(Rental.status == "ACTIVE")
    if target_date:
        query = query.filter(Rental.end_date <= target_date)
    return query.all()

def reset_database(db: Session):
    from .models import Base
    from .database import engine
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
