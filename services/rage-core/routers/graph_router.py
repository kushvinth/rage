"""
rage Graph Fraud API Router
==============================
API endpoints for graph-based fraud analysis.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
import logging

import database
import models
import auth
from graph_fraud import get_fraud_graph_analyzer

logger = logging.getLogger("rage.router.graph")
router = APIRouter(prefix="/graph", tags=["graph-fraud"])


@router.post("/analyze")
def run_graph_analysis(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Run full graph fraud analysis on all transactions.
    Admin endpoint - analyzes fraud rings and synthetic identities.
    """
    # Fetch all transactions with device/IP data
    transactions = db.query(models.Transaction).all()
    
    # Also get shadow transactions
    shadow_txs = db.query(models.ShadowTransaction).all()
    
    # Convert to dict format
    tx_list = []
    for tx in transactions:
        # Get sender info
        sender_wallet = db.query(models.Wallet).filter(models.Wallet.id == tx.sender_wallet_id).first()
        sender = sender_wallet.owner if sender_wallet else None
        
        receiver_wallet = db.query(models.Wallet).filter(models.Wallet.id == tx.receiver_wallet_id).first()
        receiver = receiver_wallet.owner if receiver_wallet else None
        
        tx_list.append({
            'user_id': sender.email if sender else f"user_{tx.sender_wallet_id}",
            'transaction_id': f"tx_{tx.id}",
            'amount': tx.amount,
            'receiver_upi_id': receiver_wallet.upi_id if receiver_wallet else 'unknown',
            'timestamp': tx.timestamp.isoformat() if tx.timestamp else None,
            # Note: device_fingerprint and ip_address would need to be stored on transactions
            # For now, we'll use shadow transactions which have more data
        })
    
    for shadow in shadow_txs:
        sender_user = db.query(models.User).filter(models.User.id == shadow.user_id).first()
        sender_id = sender_user.email if sender_user else f"user_{shadow.user_id}"
        
        tx_list.append({
            'user_id': sender_id,
            'transaction_id': shadow.shadow_tx_id,
            'amount': shadow.amount,
            'receiver_upi_id': shadow.receiver_upi,
            'device_fingerprint': shadow.session_fingerprint,
            'ip_address': None, # Not in model currently
            'timestamp': shadow.created_at.isoformat() if shadow.created_at else None,
        })
    
    if len(tx_list) == 0:
        return {
            'status': 'no_data',
            'message': 'No transactions to analyze',
            'fraud_rings': [],
            'synthetic_identities': [],
            'high_risk_users': []
        }
    
    # Run analysis
    analyzer = get_fraud_graph_analyzer()
    result = analyzer.run_full_analysis(tx_list)
    
    logger.info(f"📊 Graph analysis complete: {len(result['fraud_rings'])} rings, "
                f"{len(result['synthetic_identities'])} synthetic IDs")
    
    return {
        'status': 'success',
        **result
    }


@router.get("/user/{user_identifier}/risk")
def get_user_graph_risk(
    user_identifier: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Get graph-based risk score for a specific user.
    """
    analyzer = get_fraud_graph_analyzer()
    
    # Check if analysis has been run
    if analyzer.last_analysis_time is None:
        raise HTTPException(
            status_code=400,
            detail="Graph analysis has not been run yet. Call POST /graph/analyze first."
        )
    
    risk = analyzer.get_user_risk(user_identifier)
    
    return {
        'status': 'success',
        **risk
    }


@router.get("/rings")
def get_fraud_rings(
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Get all detected fraud rings.
    """
    analyzer = get_fraud_graph_analyzer()
    
    if not analyzer.fraud_rings:
        return {
            'status': 'no_analysis',
            'fraud_rings': [],
            'message': 'No analysis run or no rings detected'
        }
    
    return {
        'status': 'success',
        'fraud_rings': [list(ring) for ring in analyzer.fraud_rings],
        'total_rings': len(analyzer.fraud_rings),
        'last_analysis': analyzer.last_analysis_time.isoformat() if analyzer.last_analysis_time else None
    }


@router.get("/synthetic-identities")
def get_synthetic_identities(
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Get all detected synthetic identities.
    """
    analyzer = get_fraud_graph_analyzer()
    
    return {
        'status': 'success',
        'synthetic_identities': analyzer.synthetic_identities,
        'total': len(analyzer.synthetic_identities),
        'last_analysis': analyzer.last_analysis_time.isoformat() if analyzer.last_analysis_time else None
    }


@router.get("/stats")
def get_graph_stats(
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Get graph statistics.
    """
    analyzer = get_fraud_graph_analyzer()
    
    if analyzer.G.number_of_nodes() == 0:
        return {
            'status': 'empty',
            'message': 'Graph is empty. Run analysis first.',
            'nodes': 0,
            'edges': 0
        }
    
    # Count node types
    node_counts = {}
    for node, data in analyzer.G.nodes(data=True):
        node_type = data.get('type', 'unknown')
        node_counts[node_type] = node_counts.get(node_type, 0) + 1
    
    return {
        'status': 'success',
        'nodes': analyzer.G.number_of_nodes(),
        'edges': analyzer.G.number_of_edges(),
        'node_types': node_counts,
        'fraud_rings': len(analyzer.fraud_rings),
        'synthetic_identities': len(analyzer.synthetic_identities),
        'high_risk_users': len([u for u, s in analyzer.user_risk_scores.items() if s >= 50]),
        'last_analysis': analyzer.last_analysis_time.isoformat() if analyzer.last_analysis_time else None
    }
