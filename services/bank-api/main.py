"""
rage Backend Server - Real-World Payment Platform
===================================================
Google Pay-like payment architecture with:
- PostgreSQL Database (SQLAlchemy)
- JWT Authentication
- Atomic Transactions
- Wallet Management
- Admin UI (sqladmin)
- Request/Response Logging

Usage:
    uvicorn main:app --port 8000 --reload
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from sqladmin import Admin, ModelView
from contextlib import asynccontextmanager
import models, database
import logging
import time
from datetime import datetime

# Import routers
# Import routers
from routers import auth_router, user_router, contacts_router, transactions_router
from routers import timelock_router, spend_router, admin_router
from routers.proxy_router import create_proxy_router

# ═══════════════════════════════════════════════════════════════════════════════
# LOGGING SETUP
# ═══════════════════════════════════════════════════════════════════════════════
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("rage")

# ═══════════════════════════════════════════════════════════════════════════════
# LIFESPAN (Startup/Shutdown)
# ═══════════════════════════════════════════════════════════════════════════════
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("=" * 60)
    logger.info("rage Payment Platform Starting...")
    logger.info("=" * 60)
    try:
        models.Base.metadata.create_all(bind=database.engine)
        logger.info("✓ Database tables created/verified")
    except Exception as e:
        logger.warning(f"⚠ Could not create tables: {e}")
    logger.info("✓ API ready at http://localhost:8000")
    logger.info("✓ Admin UI at http://localhost:8000/admin")
    logger.info("✓ API Docs at http://localhost:8000/docs")
    logger.info("=" * 60)
    yield
    # Shutdown
    logger.info("=" * 60)
    logger.info("rage Backend Shutting Down...")
    logger.info("=" * 60)

# ═══════════════════════════════════════════════════════════════════════════════
# APP SETUP
# ═══════════════════════════════════════════════════════════════════════════════
app = FastAPI(
    title="rage Payment Platform",
    description="Real-world payment architecture with atomic transactions.",
    version="2.0.0",
    lifespan=lifespan
)

# ═══════════════════════════════════════════════════════════════════════════════
# REQUEST LOGGING MIDDLEWARE
# ═══════════════════════════════════════════════════════════════════════════════
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    # Log request
    logger.info(f"→ {request.method} {request.url.path}")
    
    # Process request
    response = await call_next(request)
    
    # Calculate duration
    duration = (time.time() - start_time) * 1000
    
    # Log response with color coding
    status = response.status_code
    if status < 300:
        logger.info(f"← {request.method} {request.url.path} | {status} OK | {duration:.2f}ms")
    elif status < 400:
        logger.info(f"← {request.method} {request.url.path} | {status} REDIRECT | {duration:.2f}ms")
    elif status < 500:
        logger.warning(f"← {request.method} {request.url.path} | {status} CLIENT ERROR | {duration:.2f}ms")
    else:
        logger.error(f"← {request.method} {request.url.path} | {status} SERVER ERROR | {duration:.2f}ms")
    
    return response

# Rate Limiting Handler
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS (Allow frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ═══════════════════════════════════════════════════════════════════════════════
# ROUTERS
# ═══════════════════════════════════════════════════════════════════════════════
app.include_router(auth_router.router)
app.include_router(user_router.router)
app.include_router(contacts_router.router)
app.include_router(transactions_router.router)
app.include_router(transactions_router.router)
app.include_router(timelock_router.router)
app.include_router(spend_router.router)
app.include_router(admin_router.router)

# ═══════════════════════════════════════════════════════════════════════════════
# PROXY ROUTERS (rageGuard Core)
# ═══════════════════════════════════════════════════════════════════════════════
app.include_router(create_proxy_router("shadow", tags=["Shadow Transactions"]), prefix="/shadow")
app.include_router(create_proxy_router("poisoning", tags=["Credential Poisoning"]), prefix="/poisoning")
app.include_router(create_proxy_router("scoring", tags=["Fraud Scoring"]), prefix="/scoring")
app.include_router(create_proxy_router("synapse", tags=["Synapse Network"]), prefix="/synapse")
app.include_router(create_proxy_router("graph", tags=["Graph Analysis"]), prefix="/graph")

# ═══════════════════════════════════════════════════════════════════════════════
# ADMIN UI
# ═══════════════════════════════════════════════════════════════════════════════
admin = Admin(app, database.engine, title="rage Admin")

class UserAdmin(ModelView, model=models.User):
    name = "Users"
    name_plural = "Users"
    icon = "fa-solid fa-user"
    column_list = [models.User.id, models.User.email, models.User.phone, models.User.full_name, models.User.is_active]
    column_searchable_list = [models.User.email, models.User.phone, models.User.full_name]
    column_sortable_list = [models.User.email, models.User.full_name]

class WalletAdmin(ModelView, model=models.Wallet):
    name = "Wallets"
    name_plural = "Wallets"
    icon = "fa-solid fa-wallet"
    column_list = [models.Wallet.id, models.Wallet.upi_id, models.Wallet.balance, models.Wallet.currency]
    column_searchable_list = [models.Wallet.upi_id]
    column_sortable_list = [models.Wallet.balance]

class TransactionAdmin(ModelView, model=models.Transaction):
    name = "Transactions"
    name_plural = "Transactions"
    icon = "fa-solid fa-exchange"
    column_list = [models.Transaction.reference_id, models.Transaction.amount, models.Transaction.status, models.Transaction.timestamp, models.Transaction.note]
    column_sortable_list = [models.Transaction.timestamp, models.Transaction.amount]
    column_default_sort = [(models.Transaction.timestamp, True)]

class ContactAdmin(ModelView, model=models.Contact):
    name = "Contacts"
    name_plural = "Contacts"
    icon = "fa-solid fa-address-book"
    column_list = [models.Contact.id, models.Contact.name, models.Contact.upi_id, models.Contact.is_favorite]
    column_searchable_list = [models.Contact.name, models.Contact.upi_id]

admin.add_view(UserAdmin)
admin.add_view(WalletAdmin)
admin.add_view(TransactionAdmin)
admin.add_view(ContactAdmin)

# ═══════════════════════════════════════════════════════════════════════════════
# HEALTH CHECK & DEBUG ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════
@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy", 
        "service": "rage Backend",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/stats", tags=["System"])
def get_stats(db = database.get_db()):
    """Get system statistics"""
    from sqlalchemy import func
    session = next(database.get_db())
    try:
        user_count = session.query(func.count(models.User.id)).scalar()
        wallet_count = session.query(func.count(models.Wallet.id)).scalar()
        tx_count = session.query(func.count(models.Transaction.id)).scalar()
        total_volume = session.query(func.sum(models.Transaction.amount)).scalar() or 0
        
        return {
            "users": user_count,
            "wallets": wallet_count,
            "transactions": tx_count,
            "total_volume": float(total_volume),
            "timestamp": datetime.utcnow().isoformat()
        }
    finally:
        session.close()

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
