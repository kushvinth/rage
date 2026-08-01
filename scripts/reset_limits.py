from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import models
from database import DATABASE_URL

# Setup DB connection
engine = create_engine("postgresql://rage:rage_password@localhost:5432/rage_db")
Session = sessionmaker(bind=engine)
session = Session()

try:
    print("🔄 Resetting spend limits...")
    limits = session.query(models.SpendLimit).all()
    for l in limits:
        l.spent_today = 0.0
    session.commit()
    print("✅ All spend limits reset to 0.")
except Exception as e:
    print(f"❌ Error: {e}")
    session.rollback()
finally:
    session.close()
