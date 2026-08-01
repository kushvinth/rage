from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import models, schemas, auth, database

router = APIRouter(prefix="/contacts", tags=["Contacts"])

@router.get("", response_model=List[schemas.Contact])
def get_contacts(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get all contacts for the current user"""
    return db.query(models.Contact).filter(
        models.Contact.user_id == current_user.id
    ).order_by(models.Contact.is_favorite.desc(), models.Contact.name).all()

@router.post("", response_model=schemas.Contact)
def add_contact(
    contact: schemas.ContactCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Add a new contact"""
    # Check if contact already exists
    existing = db.query(models.Contact).filter(
        models.Contact.user_id == current_user.id,
        models.Contact.upi_id == contact.upi_id
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Contact with this UPI ID already exists")
    
    new_contact = models.Contact(
        user_id=current_user.id,
        name=contact.name,
        phone=contact.phone,
        upi_id=contact.upi_id,
        is_favorite=contact.is_favorite
    )
    db.add(new_contact)
    db.commit()
    db.refresh(new_contact)
    return new_contact

@router.delete("/{contact_id}")
def delete_contact(
    contact_id: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Delete a contact"""
    contact = db.query(models.Contact).filter(
        models.Contact.id == contact_id,
        models.Contact.user_id == current_user.id
    ).first()
    
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    db.delete(contact)
    db.commit()
    return {"message": "Contact deleted"}

@router.put("/{contact_id}/favorite")
def toggle_favorite(
    contact_id: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Toggle favorite status of a contact"""
    contact = db.query(models.Contact).filter(
        models.Contact.id == contact_id,
        models.Contact.user_id == current_user.id
    ).first()
    
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    contact.is_favorite = not contact.is_favorite
    db.commit()
    return {"is_favorite": contact.is_favorite}
