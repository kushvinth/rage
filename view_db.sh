#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════════════
# rage DATABASE VIEWER
# ═══════════════════════════════════════════════════════════════════════════════
# Simple interface to query PostgreSQL data
# ═══════════════════════════════════════════════════════════════════════════════

PURPLE='\033[0;35m'
CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "\n${PURPLE}═══════════════════════════════════════════════════════════════════════════════${NC}"
echo -e "${PURPLE}█   ${CYAN}💾 rage DATABASE VIEWER${NC}                                                ${PURPLE}█${NC}"
echo -e "${PURPLE}═══════════════════════════════════════════════════════════════════════════════${NC}\n"

# Database connection
DB_HOST="localhost"
DB_PORT="5433"
DB_NAME="rage_db"
DB_USER="rage"
export PGPASSWORD="rage_password"

show_menu() {
    echo -e "\n${CYAN}Select a query:${NC}"
    echo -e "  ${GREEN}1${NC}) View all users"
    echo -e "  ${GREEN}2${NC}) View all wallets with balances"
    echo -e "  ${GREEN}3${NC}) View all transactions"
    echo -e "  ${GREEN}4${NC}) View attacker's stolen funds"
    echo -e "  ${GREEN}5${NC}) View Fraud Score Logs (AI Analysis)"
    echo -e "  ${GREEN}6${NC}) View Shadow Transactions (MITM Logs)"
    echo -e "  ${GREEN}7${NC}) View Time Locks (Medium Risk)"
    echo -e "  ${GREEN}8${NC}) View Spend Limits (Dynamic Control)"
    echo -e "  ${GREEN}9${NC}) View Poisoned Credentials (Honeypot)"
    echo -e "  ${GREEN}10${NC}) View Fraud Patterns (Federated Learning)"
    echo -e "  ${GREEN}11${NC}) Custom SQL query"
    echo -e "  ${GREEN}12${NC}) Refresh (run all queries)"
    echo -e "  ${GREEN}q${NC}) Quit"
    echo -e ""
}

run_query() {
    echo -e "\n${YELLOW}$2${NC}"
    echo -e "${PURPLE}─────────────────────────────────────────────────────────────────────${NC}"
    # Run psql inside the docker container
    docker compose exec db psql -U "$DB_USER" -d "$DB_NAME" -c "$1"
}

while true; do
    show_menu
    read -p "Enter choice: " choice
    
    case $choice in
        1)
            run_query "SELECT id, email, phone, full_name, is_active FROM users ORDER BY id;" "👥 ALL USERS"
            ;;
        2)
            run_query "SELECT w.id, u.full_name, w.upi_id, w.balance, w.currency FROM wallets w JOIN users u ON w.user_id = u.id ORDER BY w.balance DESC;" "💰 ALL WALLETS"
            ;;
        3)
            run_query "SELECT t.reference_id, t.amount, t.status, t.note, t.timestamp FROM transactions t ORDER BY t.timestamp DESC LIMIT 20;" "📜 RECENT TRANSACTIONS"
            ;;
        4)
            run_query "SELECT u.full_name as attacker, w.upi_id, w.balance as stolen_funds FROM wallets w JOIN users u ON w.user_id = u.id WHERE w.upi_id = 'attacker@rage';" "💀 ATTACKER'S STOLEN FUNDS"
            ;;
        5)
            run_query "SELECT total_score, category, recommendation, should_block, should_timelock, created_at FROM fraud_score_logs ORDER BY created_at DESC LIMIT 20;" "🤖 FRAUD SCORE LOGS"
            ;;
        6)
            run_query "SELECT shadow_tx_id, receiver_upi, amount, is_triggered, triggered_at FROM shadow_transactions ORDER BY created_at DESC;" "👻 SHADOW TRANSACTIONS"
            ;;
        7)
            run_query "SELECT transaction_id, lock_until, verification_type, is_verified, is_released, is_blocked FROM time_locks ORDER BY created_at DESC;" "🔒 TIME LOCKS"
            ;;
        8)
            run_query "SELECT u.full_name, s.current_limit, s.risk_multiplier, s.spent_today FROM spend_limits s JOIN users u ON s.user_id = u.id;" "💳 SPEND LIMITS"
            ;;
        9)
            run_query "SELECT credential_type, credential_value, is_used, usage_count, last_used_at FROM poisoned_credentials ORDER BY created_at DESC;" "☠️ POISONED CREDENTIALS"
            ;;
        10)
            run_query "SELECT pattern_type, severity, occurrence_count, institution_hash FROM fraud_patterns ORDER BY created_at DESC;" "🌐 FRAUD PATTERNS (FEDERATED)"
            ;;
        11)
            echo -e "\n${CYAN}Enter SQL query (or 'back' to return):${NC}"
            read -p "SQL> " sql_query
            if [ "$sql_query" != "back" ]; then
                run_query "$sql_query" "📝 CUSTOM QUERY"
            fi
            ;;
        12)
            run_query "SELECT id, email, full_name FROM users ORDER BY id;" "👥 USERS"
            run_query "SELECT u.full_name, w.upi_id, w.balance FROM wallets w JOIN users u ON w.user_id = u.id ORDER BY w.balance DESC;" "💰 WALLETS"
            run_query "SELECT total_score, category FROM fraud_score_logs ORDER BY created_at DESC LIMIT 5;" "🤖 RECENT SCORES"
            ;;
        q|Q)
            echo -e "\n${GREEN}Goodbye!${NC}\n"
            exit 0
            ;;
        *)
            echo -e "${YELLOW}Invalid choice. Try again.${NC}"
            ;;
    esac
done