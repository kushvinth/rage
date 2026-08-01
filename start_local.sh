#!/bin/bash

# ═══════════════════════════════════════════════════════════════════════════════
# rage: ONE-CLICK SETUP & START SCRIPT (v2 - Microservices)
# ═══════════════════════════════════════════════════════════════════════════════
# This script sets up the split environment:
# 1. rage Core (Security Middleware) - Port 8001
# 2. Bank API (Demo Backend) - Port 8000
# 3. MITM Proxy - Port 5000
# 4. PayApp Frontend - Port 3000
# ═══════════════════════════════════════════════════════════════════════════════

set -e
export PYTHONIOENCODING=utf-8

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
rage_CORE_DIR="$PROJECT_DIR/services/rage-core"
BANK_API_DIR="$PROJECT_DIR/services/bank-api"
FRONTEND_DIR="$PROJECT_DIR/payapp"
MITM_DIR="$PROJECT_DIR/mitm"

activate_venv() {
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
    elif [ -f "venv/Scripts/activate" ]; then
        source venv/Scripts/activate
    else
        echo "Error: Cannot find virtual environment activation script."
        exit 1
    fi
}

echo -e "\n${PURPLE}═══════════════════════════════════════════════════════════════════════════════${NC}"
echo -e "${PURPLE}█                                                                             █${NC}"
echo -e "${PURPLE}█   ${CYAN}🔮 rage 2.0 - MICROSERVICES SETUP${NC}                                   ${PURPLE}█${NC}"
echo -e "${PURPLE}█                                                                             █${NC}"
echo -e "${PURPLE}═══════════════════════════════════════════════════════════════════════════════${NC}\n"

# Ensure logs directory exists
mkdir -p "$PROJECT_DIR/logs"

# ═══════════════════════════════════════════════════════════════════════════════
# 1. rage CORE SETUP
# ═══════════════════════════════════════════════════════════════════════════════
echo -e "${BLUE}🔧 Setting up rage Core (Middleware)...${NC}"
cd "$rage_CORE_DIR"
if [ ! -d "venv" ]; then
    echo -e "   Creating virtual environment..."
    python3 -m venv venv
fi
activate_venv
echo -e "   Installing dependencies..."
./venv/bin/pip install -r requirements.txt
echo -e "   ${GREEN}✓ rage Core ready${NC}"

# ═══════════════════════════════════════════════════════════════════════════════
# 2. BANK API SETUP
# ═══════════════════════════════════════════════════════════════════════════════
echo -e "\n${BLUE}🔧 Setting up Bank API (Demo)...${NC}"
cd "$BANK_API_DIR"
if [ ! -d "venv" ]; then
    echo -e "   Creating virtual environment..."
    python3 -m venv venv
fi
activate_venv
echo -e "   Installing dependencies..."
./venv/bin/pip install -r requirements.txt
echo -e "   ${GREEN}✓ Bank API ready${NC}"

# ═══════════════════════════════════════════════════════════════════════════════
# 3. MITM SETUP
# ═══════════════════════════════════════════════════════════════════════════════
echo -e "\n${BLUE}🔧 Setting up MITM Interceptor...${NC}"
cd "$MITM_DIR"
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
activate_venv
echo -e "   Installing mitmproxy..."
./venv/bin/pip install mitmproxy
echo -e "   ${GREEN}✓ MITM ready${NC}"

# ═══════════════════════════════════════════════════════════════════════════════
# 4. FRONTEND SETUP
# ═══════════════════════════════════════════════════════════════════════════════
echo -e "\n${BLUE}🔧 Setting up Frontend...${NC}"
cd "$FRONTEND_DIR"
if [ ! -d "node_modules" ]; then
    echo -e "   Installing Node.js dependencies..."
    npm install
fi
echo -e "   ${GREEN}✓ Frontend ready${NC}"

# ═══════════════════════════════════════════════════════════════════════════════
# 5. DATABASE SETUP
# ═══════════════════════════════════════════════════════════════════════════════
echo -e "\n${BLUE}🗄️  Configuring Database (Docker)...${NC}"
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Error: Docker is not installed.${NC}"
    exit 1
fi

echo -e "   Starting Dockerized Database..."
docker compose up -d db

echo -e "   Waiting for Database to be ready..."
for i in {1..30}; do
    if docker compose exec db pg_isready -U rage -d rage_db > /dev/null 2>&1; then
        echo -e "   ${GREEN}✓ Database is up on port 5433${NC}"
        break
    fi
    echo -n "."
    sleep 1
done

# Seed Data (Using Bank API environment directly)
echo -e "   🌱 Seeding Test Data..."
cd "$BANK_API_DIR"
activate_venv
export DATABASE_URL=postgresql://rage:rage_password@localhost:5433/rage_db
export SECRET_KEY=rage-demo-secret-key
./venv/bin/python seed_data.py
echo -e "   ${GREEN}✓ Database seeded${NC}"

# ═══════════════════════════════════════════════════════════════════════════════
# 6. START SERVICES
# ═══════════════════════════════════════════════════════════════════════════════
echo -e "\n${PURPLE}🚀 STARTING SERVICES...${NC}"

# Stop existing
pkill -f "uvicorn main:app" 2>/dev/null || true
pkill -f "npm run dev" 2>/dev/null || true
pkill -f "mitmdump" 2>/dev/null || true

# Start rage Core (8001)
echo -e "   Starting rage Core (Port 8001)..."
cd "$rage_CORE_DIR"
activate_venv
nohup ./venv/bin/uvicorn main:app --host 0.0.0.0 --port 8001 --reload > "$PROJECT_DIR/logs/rage_core.log" 2>&1 &
CORE_PID=$!

# Start Bank API (8000)
echo -e "   Starting Bank API (Port 8000)..."
cd "$BANK_API_DIR"
activate_venv
nohup ./venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --reload > "$PROJECT_DIR/logs/bank_api.log" 2>&1 &
BANK_PID=$!

# Start MITM
echo -e "   ${RED}Starting MITM Interceptor (Port 5000)...${NC}"
cd "$MITM_DIR"
activate_venv
# Proxies to Bank API (8000)
nohup ./venv/bin/mitmdump -s fraud_intercepter.py -p 5000 --mode upstream:http://localhost:8000 > "$PROJECT_DIR/logs/mitm.log" 2>&1 &
MITM_PID=$!
export VITE_MITM_ENABLED=true

# Start Frontend
echo -e "   Starting Frontend (Port 3000)..."
cd "$FRONTEND_DIR"
export VITE_API_BASE_URL=http://localhost:8000
export VITE_API_BACKEND=http://localhost:8000
nohup npm run dev > "$PROJECT_DIR/logs/frontend.log" 2>&1 &
FRONTEND_PID=$!

sleep 3

echo -e "\n${GREEN}✅ SYSTEM IS LIVE!${NC}"
echo -e "${CYAN}-----------------------------------------------------------------------${NC}"
echo -e "🌐 App URL:        http://localhost:3000"
echo -e "🏦 Bank API:       http://localhost:8000"
echo -e "🛡️  rage Core:    http://localhost:8001"
echo -e "${RED}💀 MITM Proxy:     http://localhost:5000${NC}"
echo -e "${CYAN}-----------------------------------------------------------------------${NC}"
echo -e "📝 Logs: $PROJECT_DIR/logs/"

# Cleanup trap
cleanup() {
    echo -e "\n${RED}🛑 Stopping all services...${NC}"
    kill $CORE_PID $BANK_PID $MITM_PID $FRONTEND_PID 2>/dev/null || true
    echo -e "   Stopping Docker..."
    docker compose down
    exit 0
}
trap cleanup SIGINT SIGTERM

wait