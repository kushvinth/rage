#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════════════
# rage DEMO - RUN EACH SERVICE IN SEPARATE TERMINAL
# ═══════════════════════════════════════════════════════════════════════════════
# Run these commands in SEPARATE terminal windows to see all logs clearly
# ═══════════════════════════════════════════════════════════════════════════════

cat << 'EOF'

═══════════════════════════════════════════════════════════════════════════════
🔮 rage PAYMENT PLATFORM - DEMO SETUP
═══════════════════════════════════════════════════════════════════════════════

Run each of these in a SEPARATE terminal window:

┌─────────────────────────────────────────────────────────────────────────────┐
│ TERMINAL 1: Backend API (Port 8000)                                         │
└─────────────────────────────────────────────────────────────────────────────┘
cd /media/mohana/New\ Volume5/vortex/rage/backend && \
source venv/bin/activate && \
export DATABASE_URL=postgresql://rage:rage_password@localhost:5432/rage_db && \
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

┌─────────────────────────────────────────────────────────────────────────────┐
│ TERMINAL 2: MITM Fraud Interceptor (Port 5000)                              │
└─────────────────────────────────────────────────────────────────────────────┘
cd /media/mohana/New\ Volume5/vortex/rage/mitm && \
source venv/bin/activate && \
mitmdump -s fraud_intercepter.py -p 5000 --mode upstream:http://localhost:8000

┌─────────────────────────────────────────────────────────────────────────────┐
│ TERMINAL 3: Frontend (Port 3000)                                            │
└─────────────────────────────────────────────────────────────────────────────┘
cd /media/mohana/New\ Volume5/vortex/rage/payapp && \
npm run dev

┌─────────────────────────────────────────────────────────────────────────────┐
│ TERMINAL 4: Database Viewer (Optional)                                      │
└─────────────────────────────────────────────────────────────────────────────┘
cd /media/mohana/New\ Volume5/vortex/rage && \
./view_db.sh

═══════════════════════════════════════════════════════════════════════════════
📋 DEMO FLOW:
═══════════════════════════════════════════════════════════════════════════════

1. Open http://localhost:3000 in browser
2. Login as Alice (alice@rage.com / password123)
3. Send money to Bob (bob@rage)
4. Enter PIN: 1234
5. Watch TERMINAL 2 - MITM intercepts and changes recipient to attacker@rage!
6. Run ./view_db.sh → Option 4 to see attacker's stolen funds

═══════════════════════════════════════════════════════════════════════════════
EOF
