#!/bin/bash
# UPSC Revision Engine - Quick Setup Checklist
# Run this to verify everything is set up correctly

echo "════════════════════════════════════════════════════════════════"
echo "   UPSC REVISION ENGINE - SETUP VERIFICATION CHECKLIST"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to print status
check_status() {
    if [ $1 -eq 0 ]; then
        echo -e "${GREEN}✓${NC} $2"
        return 0
    else
        echo -e "${RED}✗${NC} $2"
        return 1
    fi
}

echo -e "${BLUE}1. SYSTEM DEPENDENCIES${NC}"
echo "─────────────────────────────────────────────────────────────"

# Check Python
if command_exists python3; then
    version=$(python3 --version 2>&1 | awk '{print $2}')
    check_status 0 "Python 3 installed (version: $version)"
else
    check_status 1 "Python 3 not found"
fi

# Check Node
if command_exists node; then
    version=$(node --version)
    check_status 0 "Node.js installed (version: $version)"
else
    check_status 1 "Node.js not found"
fi

# Check npm
if command_exists npm; then
    version=$(npm --version)
    check_status 0 "npm installed (version: $version)"
else
    check_status 1 "npm not found"
fi

# Check PostgreSQL
if command_exists psql; then
    check_status 0 "PostgreSQL client installed"
else
    check_status 1 "PostgreSQL client not found"
fi

echo ""
echo -e "${BLUE}2. PROJECT FILES${NC}"
echo "─────────────────────────────────────────────────────────────"

# Check project structure
[ -d "backend" ] && check_status 0 "Backend directory exists" || check_status 1 "Backend directory missing"
[ -d "frontend" ] && check_status 0 "Frontend directory exists" || check_status 1 "Frontend directory missing"
[ -f "docker-compose.yml" ] && check_status 0 "Docker compose file exists" || check_status 1 "Docker compose file missing"
[ -f "backend/requirements.txt" ] && check_status 0 "Backend requirements.txt exists" || check_status 1 "Requirements.txt missing"
[ -f "frontend/package.json" ] && check_status 0 "Frontend package.json exists" || check_status 1 "Package.json missing"

echo ""
echo -e "${BLUE}3. NEW SCRIPTS CREATED${NC}"
echo "─────────────────────────────────────────────────────────────"

[ -f "backend/scripts/seed_production.py" ] && check_status 0 "Database seeding script created" || check_status 1 "Seeding script missing"
[ -f "backend/scripts/test_all.py" ] && check_status 0 "API testing script created" || check_status 1 "Testing script missing"
[ -f "FRONTEND_VALIDATION_GUIDE.py" ] && check_status 0 "Frontend validation guide created" || check_status 1 "Validation guide missing"
[ -f "QUICK_START_GUIDE.txt" ] && check_status 0 "Quick start guide created" || check_status 1 "Quick start guide missing"

echo ""
echo -e "${BLUE}4. DATABASE SETUP${NC}"
echo "─────────────────────────────────────────────────────────────"

# Try to connect to PostgreSQL
if command_exists psql; then
    psql -U postgres -c "SELECT 1" >/dev/null 2>&1
    if [ $? -eq 0 ]; then
        check_status 0 "PostgreSQL connection OK"
    else
        check_status 1 "PostgreSQL not accessible (not started or no connection)"
    fi
else
    echo -e "${YELLOW}⊘${NC} PostgreSQL client not found - cannot verify"
fi

echo ""
echo -e "${BLUE}5. NEXT STEPS${NC}"
echo "─────────────────────────────────────────────────────────────"

echo ""
echo "To get started:"
echo ""
echo "  Step 1: Start PostgreSQL"
echo "    $ brew services start postgresql  (macOS)"
echo "    $ sudo systemctl start postgresql  (Linux)"
echo ""
echo "  Step 2: Apply database migrations"
echo "    $ cd backend"
echo "    $ alembic upgrade head"
echo ""
echo "  Step 3: Seed database with test data"
echo "    $ python -m scripts.seed_production"
echo ""
echo "  Step 4: Start backend server (in terminal 1)"
echo "    $ cd backend"
echo "    $ python -m uvicorn app.main:app --reload"
echo ""
echo "  Step 5: Start frontend server (in terminal 2)"
echo "    $ cd frontend"
echo "    $ npm run dev"
echo ""
echo "  Step 6: Access application"
echo "    $ Open http://localhost:3000 in browser"
echo "    $ Login with: arjun@example.com / password123"
echo ""
echo "  Step 7: Run tests (optional)"
echo "    $ python -m scripts.test_all  (backend API tests)"
echo "    $ python FRONTEND_VALIDATION_GUIDE.py  (frontend checklist)"
echo ""

echo "════════════════════════════════════════════════════════════════"
echo "   Setup verification complete! Follow steps above to start."
echo "════════════════════════════════════════════════════════════════"
