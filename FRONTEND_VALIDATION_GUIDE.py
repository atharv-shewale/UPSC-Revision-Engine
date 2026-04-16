"""
Frontend Integration Validation Guide
======================================

This guide provides step-by-step instructions to validate that all frontend pages
are correctly integrated with the backend API.

Prerequisites:
- Backend running at http://localhost:8000
- Database seeded with test data
- Frontend running at http://localhost:3000
- Test user created with email: arjun@example.com
"""

VALIDATION_CHECKLIST = {
    "1. Dashboard Page": {
        "url": "http://localhost:3000/dashboard",
        "tests": [
            "✓ Page loads without errors",
            "✓ All 8 feature links appear in sidebar (Dashboard, Flashcards, PYQ, MCQ, Mains, Current Affairs, Mock Test, Knowledge Graph)",
            "✓ Stats display correctly",
            "✓ XP progress bar is visible",
            "✓ Quick Start section shows all 8 features",
        ],
        "expected_api_calls": [
            "GET /api/v1/user/profile (optional - for demo)",
            "GET /api/v1/revision/stats (optional - for demo)",
        ],
    },
    
    "2. Knowledge Graph Page": {
        "url": "http://localhost:3000/knowledge-graph",
        "tests": [
            "✓ Topics list loads from API",
            "✓ Topic count displayed (50+ topics)",
            "✓ Selecting a topic shows details",
            "✓ Related topics appear in visualization",
            "✓ User progress displays (flashcards, accuracy %)",
            "✓ Filter by category works",
            "✓ Error handling shows retry button",
        ],
        "expected_api_calls": [
            "GET /api/v1/knowledge-graph (list topics)",
            "GET /api/v1/knowledge-graph/{id} (topic details)",
            "GET /api/v1/knowledge-graph/{id}/related (related topics)",
            "GET /api/v1/knowledge-graph/{id}/progress (user progress)",
        ],
    },
    
    "3. Profile Page": {
        "url": "http://localhost:3000/profile",
        "tests": [
            "✓ User profile loads",
            "✓ Name, email, join date display",
            "✓ Gamification stats show (Level, XP, Streak)",
            "✓ Achievement badges display",
            "✓ Study statistics visible",
            "✓ All 8 feature links in sidebar",
            "✓ Error state with retry button appears on error",
        ],
        "expected_api_calls": [
            "GET /api/v1/user/profile",
            "GET /api/v1/user/stats",
            "GET /api/v1/gamification/stats",
        ],
    },
    
    "4. Current Affairs Page": {
        "url": "http://localhost:3000/current-affairs",
        "tests": [
            "✓ Affairs list loads from API",
            "✓ Affairs count displayed (100+ affairs)",
            "✓ Selecting an affair shows details",
            "✓ Can add personal notes",
            "✓ Notes persist and display",
            "✓ Filter/search functionality works",
            "✓ Error handling with retry button",
        ],
        "expected_api_calls": [
            "GET /api/v1/current-affairs (list affairs)",
            "GET /api/v1/current-affairs/{id} (affair details)",
            "POST /api/v1/current-affairs/{id}/notes (add note)",
            "GET /api/v1/current-affairs/{id}/notes (get notes)",
        ],
    },
    
    "5. Mock Test Page": {
        "url": "http://localhost:3000/mock-test",
        "tests": [
            "✓ Test list loads from API",
            "✓ Tests count displayed (5+ tests)",
            "✓ Can select and start a test",
            "✓ Questions display with options",
            "✓ Timer functionality works",
            "✓ Can submit answers",
            "✓ Results show marks and accuracy",
            "✓ Test history displays previous attempts",
        ],
        "expected_api_calls": [
            "GET /api/v1/mock-test (list tests)",
            "GET /api/v1/mock-test/{id} (test questions)",
            "POST /api/v1/mock-test/{id}/start (start test)",
            "POST /api/v1/mock-test/{id}/submit (submit answers)",
            "GET /api/v1/mock-test/{id}/history (test history)",
        ],
    },
    
    "6. Revision/Flashcards Page": {
        "url": "http://localhost:3000/revision",
        "tests": [
            "✓ Due cards load from API",
            "✓ Card count displayed",
            "✓ Can flip cards",
            "✓ Timer tracks review time",
            "✓ Can rate card (Easy/Good/Hard)",
            "✓ Stats display correctly",
            "✓ Error handling with retry",
        ],
        "expected_api_calls": [
            "GET /api/v1/revision/cards-due (get due cards)",
            "GET /api/v1/revision/stats (user stats)",
            "POST /api/v1/revision/update (update card progress)",
        ],
    },
    
    "7. PYQ Page": {
        "url": "http://localhost:3000/pyq",
        "tests": [
            "✓ PYQs load from API",
            "✓ Questions count displayed (100+ questions)",
            "✓ Can filter by paper, year, difficulty",
            "✓ Can submit and evaluate answer",
            "✓ Evaluation feedback displays",
            "✓ Error handling with retry",
        ],
        "expected_api_calls": [
            "GET /api/v1/pyq (list questions)",
            "POST /api/v1/pyq/{id}/submit (submit attempt)",
        ],
    },
    
    "8. MCQ Page": {
        "url": "http://localhost:3000/mcq",
        "tests": [
            "✓ MCQ questions load from API",
            "✓ Questions count displayed (150+ questions)",
            "✓ Timer functionality works",
            "✓ Can select options",
            "✓ Can submit answers",
            "✓ Results display correctly",
            "✓ Can flag questions",
            "✓ Error handling with retry",
        ],
        "expected_api_calls": [
            "GET /api/v1/mcq (generate MCQ set)",
            "POST /api/v1/mcq/{id}/answer (submit answer)",
        ],
    },
    
    "9. Answer Writing Page": {
        "url": "http://localhost:3000/answer-writing",
        "tests": [
            "✓ Questions load from API",
            "✓ Questions count displayed",
            "✓ Can select question",
            "✓ Can generate template",
            "✓ Can write answer",
            "✓ Can submit for evaluation",
            "✓ AI feedback displays",
            "✓ Error handling with retry",
        ],
        "expected_api_calls": [
            "GET /api/v1/answer-writing/questions (list questions)",
            "GET /api/v1/answer-writing/{id}/template (get template)",
            "POST /api/v1/answer-writing/{id}/evaluate (evaluate answer)",
        ],
    },
}

COMMON_ISSUES_AND_SOLUTIONS = {
    "Issue: Blank page or 'Loading...' persists": {
        "Possible causes": [
            "Backend not running",
            "CORS not configured",
            "API endpoint returning 500 error",
            "Invalid JWT token",
        ],
        "Solutions": [
            "1. Verify backend is running: curl http://localhost:8000/api/v1/health",
            "2. Check browser console for error messages",
            "3. Check backend logs for detailed error",
            "4. Verify database connection",
            "5. Run database migrations: alembic upgrade head",
        ],
    },
    
    "Issue: '404 Not Found' errors": {
        "Possible causes": [
            "Endpoint not implemented",
            "Wrong URL path",
            "Resource doesn't exist in database",
        ],
        "Solutions": [
            "1. Verify endpoint exists in backend router",
            "2. Check API service imports are correct",
            "3. Seed database with test data",
            "4. Review backend API route configuration",
        ],
    },
    
    "Issue: 'Invalid token' or '401 Unauthorized'": {
        "Possible causes": [
            "JWT token expired",
            "Token not being sent in headers",
            "Invalid user credentials",
        ],
        "Solutions": [
            "1. Log out and log in again",
            "2. Clear browser localStorage",
            "3. Verify apiFetch utility injects token correctly",
            "4. Check login credentials in seed data",
        ],
    },
    
    "Issue: Network errors or timeouts": {
        "Possible causes": [
            "Backend not responding",
            "Database connection issues",
            "Slow network",
        ],
        "Solutions": [
            "1. Check backend status: ps aux | grep uvicorn",
            "2. Verify database connection: psql -U user -d database",
            "3. Check system resources",
            "4. Increase timeout in api-services.ts if needed",
        ],
    },
}

TESTING_STEPS = """
COMPREHENSIVE VALIDATION STEPS:
===============================

1. SETUP
   • Start backend: cd backend && python -m uvicorn app.main:app --reload
   • Run migrations: alembic upgrade head
   • Seed database: python -m scripts.seed_production
   • Start frontend: cd frontend && npm run dev
   • Backend should be at http://localhost:8000
   • Frontend should be at http://localhost:3000

2. AUTHENTICATION
   • Go to http://localhost:3000/login
   • Use credentials: arjun@example.com / password123
   • Verify login succeeds and redirects to dashboard
   • Verify JWT token stored in localStorage
   • Open DevTools > Application > LocalStorage > http://localhost:3000
   • Should see 'token' key with JWT value

3. FEATURE VALIDATION
   For each page listed above:
   a. Navigate to the URL
   b. Verify all tests pass (✓)
   c. Check DevTools > Network tab for API calls
   d. Verify expected API calls are made
   e. Check response status codes (should be 200)
   f. Check response data contains expected fields

4. ERROR SCENARIO TESTING
   a. Stop backend while viewing a page
   b. Verify error message displays
   c. Verify retry button works
   d. Restart backend and test recovery

5. PERFORMANCE TESTING
   • Check Network tab response times
   • All endpoints should respond <500ms
   • Large list endpoints should paginate
   • Images/assets should load quickly

6. DATA CONSISTENCY TESTING
   • Verify same data across multiple views
   • Create data in one page (e.g., add note in Current Affairs)
   • Verify it appears when fetching via API
   • Check user profile updates reflect changes

7. BROWSER COMPATIBILITY
   • Test in Chrome/Chromium
   • Test in Firefox
   • Test in Safari (if available)
   • Verify responsive design on mobile viewport

8. VALIDATION COMMANDS
   
   # Test backend endpoints
   curl -H "Authorization: Bearer <YOUR_TOKEN>" http://localhost:8000/api/v1/current-affairs
   
   # Check database data
   psql -U postgres -d upsc_db -c "SELECT COUNT(*) FROM current_affair;"
   
   # Run automated tests
   python -m scripts.test_all
   
   # Check frontend build
   cd frontend && npm run build

EXPECTED RESULTS:
=================
✓ All 9 pages load without console errors
✓ All API calls return 200 status
✓ Data displays correctly on pages
✓ User interactions work (filters, buttons, forms)
✓ Error states display with retry option
✓ Performance is acceptable (<500ms per API call)
✓ No CORS errors in console
✓ No JWT/Auth errors unless intentionally testing

TROUBLESHOOTING CHECKLIST:
==========================
□ Backend is running on port 8000
□ Frontend is running on port 3000
□ PostgreSQL database is running
□ Database migrations applied (alembic upgrade head)
□ Database seeded with test data
□ Test user created (arjun@example.com)
□ JWT token present in localStorage after login
□ CORS enabled in FastAPI backend
□ No console errors in browser DevTools
□ API endpoints return 200 status
□ Response data has expected structure
□ All feature pages have all 8 sidebar links
"""

if __name__ == "__main__":
    print(TESTING_STEPS)
    print("\n" + "="*70)
    print("VALIDATION CHECKLIST")
    print("="*70 + "\n")
    
    for page, details in VALIDATION_CHECKLIST.items():
        print(f"\n{page}")
        print(f"URL: {details['url']}")
        print(f"\nTests to perform:")
        for test in details['tests']:
            print(f"  {test}")
        print(f"\nExpected API calls:")
        for api_call in details['expected_api_calls']:
            print(f"  • {api_call}")
    
    print("\n" + "="*70)
    print("COMMON ISSUES AND SOLUTIONS")
    print("="*70 + "\n")
    
    for issue, details in COMMON_ISSUES_AND_SOLUTIONS.items():
        print(f"\n{issue}")
        print(f"Possible causes:")
        for cause in details['Possible causes']:
            print(f"  • {cause}")
        print(f"Solutions:")
        for solution in details['Solutions']:
            print(f"  {solution}")
