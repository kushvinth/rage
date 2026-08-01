from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import models, schemas, auth, database

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/signup", response_model=schemas.UserWithWallet)
def signup(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    """Register a new user with wallet and UPI PIN"""
    # Check existing user
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    db_phone = db.query(models.User).filter(models.User.phone == user.phone).first()
    if db_phone:
        raise HTTPException(status_code=400, detail="Phone number already registered")
    
    # Create User with hashed password and PIN
    hashed_password = auth.get_password_hash(user.password)
    pin_hash = auth.get_password_hash(user.pin)
    
    new_user = models.User(
        email=user.email,
        phone=user.phone,
        full_name=user.full_name,
        hashed_password=hashed_password,
        pin_hash=pin_hash
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create Wallet (Auto-assign UPI ID: phone@rage)
    upi_id = f"{user.phone}@rage"
    new_wallet = models.Wallet(
        user_id=new_user.id,
        upi_id=upi_id,
        balance=1000.0  # Sign-up bonus
    )
    db.add(new_wallet)
    db.commit()
    db.refresh(new_user)
    
    return new_user

@router.post("/token", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    """Login and get JWT access token"""
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = auth.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/verify-pin", response_model=schemas.PINVerifyResponse)
def verify_pin(
    pin_data: schemas.PINVerify,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Verify user's UPI PIN"""
    if not current_user.pin_hash:
        raise HTTPException(status_code=400, detail="PIN not set")
    
    if auth.verify_password(pin_data.pin, current_user.pin_hash):
        return {"valid": True, "message": "PIN verified successfully"}
    else:
        return {"valid": False, "message": "Invalid PIN"}
