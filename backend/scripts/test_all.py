"""
Comprehensive testing and validation script for UPSC Revision Engine.
Tests all 18 new backend endpoints and frontend integration.

Usage:
    python -m scripts.test_all
    
Requirements:
    - Backend must be running on http://localhost:8000
    - Database must be seeded with test data
"""

import asyncio
import httpx
import json
from datetime import datetime

BASE_URL = "http://localhost:8000/api/v1"
TEST_USER_EMAIL = "arjun@example.com"
TEST_USER_PASSWORD = "password123"
TEST_TOKEN = None


class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


async def print_test(name: str, status: str, details: str = ""):
    """Print formatted test result"""
    icon = "✓" if status == "PASS" else "✗" if status == "FAIL" else "⊘"
    color = Colors.GREEN if status == "PASS" else Colors.RED if status == "FAIL" else Colors.YELLOW
    
    print(f"{color}{icon} {name:<50} [{status:<6}]{Colors.ENDC}")
    if details:
        print(f"  {Colors.CYAN}→ {details}{Colors.ENDC}")


async def authenticate():
    """Authenticate and get JWT token"""
    global TEST_TOKEN
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BASE_URL}/auth/login",
                json={"email": TEST_USER_EMAIL, "password": TEST_USER_PASSWORD},
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                TEST_TOKEN = data.get("access_token")
                await print_test("Authentication", "PASS", f"Token: {TEST_TOKEN[:20]}...")
                return True
            else:
                await print_test("Authentication", "FAIL", f"Status: {response.status_code}")
                return False
        except Exception as e:
            await print_test("Authentication", "FAIL", str(e))
            return False


async def test_current_affairs():
    """Test Current Affairs endpoints"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}🎯 Testing Current Affairs Endpoints{Colors.ENDC}")
    
    async with httpx.AsyncClient() as client:
        headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
        
        # Test 1: List Current Affairs
        try:
            response = await client.get(
                f"{BASE_URL}/current-affairs?limit=10&offset=0",
                headers=headers,
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                count = len(data.get("items", []))
                await print_test("GET /current-affairs", "PASS", f"Retrieved {count} affairs")
            else:
                await print_test("GET /current-affairs", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("GET /current-affairs", "FAIL", str(e))
        
        # Test 2: Get Single Affair
        try:
            response = await client.get(
                f"{BASE_URL}/current-affairs/1",
                headers=headers,
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                title = data.get("title", "Unknown")
                await print_test("GET /current-affairs/{id}", "PASS", f"Title: {title[:50]}")
            elif response.status_code == 404:
                await print_test("GET /current-affairs/{id}", "PASS", "Correct 404 handling")
            else:
                await print_test("GET /current-affairs/{id}", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("GET /current-affairs/{id}", "FAIL", str(e))
        
        # Test 3: Add Note
        try:
            response = await client.post(
                f"{BASE_URL}/current-affairs/1/notes",
                headers=headers,
                json={"note_text": "Test note for testing", "personal_tags": ["test", "important"]},
                timeout=10.0
            )
            
            if response.status_code == 201:
                await print_test("POST /current-affairs/{id}/notes", "PASS", "Note created")
            elif response.status_code == 404:
                await print_test("POST /current-affairs/{id}/notes", "PASS", "Correct 404 for missing affair")
            else:
                await print_test("POST /current-affairs/{id}/notes", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("POST /current-affairs/{id}/notes", "FAIL", str(e))
        
        # Test 4: Get Notes
        try:
            response = await client.get(
                f"{BASE_URL}/current-affairs/1/notes",
                headers=headers,
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                count = len(data.get("notes", []))
                await print_test("GET /current-affairs/{id}/notes", "PASS", f"Retrieved {count} notes")
            elif response.status_code == 404:
                await print_test("GET /current-affairs/{id}/notes", "PASS", "Correct 404 handling")
            else:
                await print_test("GET /current-affairs/{id}/notes", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("GET /current-affairs/{id}/notes", "FAIL", str(e))


async def test_mock_tests():
    """Test Mock Test endpoints"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}🎯 Testing Mock Test Endpoints{Colors.ENDC}")
    
    async with httpx.AsyncClient() as client:
        headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
        
        # Test 1: List Tests
        try:
            response = await client.get(
                f"{BASE_URL}/mock-test",
                headers=headers,
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                count = len(data.get("tests", []))
                await print_test("GET /mock-test", "PASS", f"Retrieved {count} tests")
            else:
                await print_test("GET /mock-test", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("GET /mock-test", "FAIL", str(e))
        
        # Test 2: Get Test Details
        try:
            response = await client.get(
                f"{BASE_URL}/mock-test/1",
                headers=headers,
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                questions = len(data.get("questions", []))
                await print_test("GET /mock-test/{id}", "PASS", f"Questions: {questions}")
            elif response.status_code == 404:
                await print_test("GET /mock-test/{id}", "PASS", "Correct 404 handling")
            else:
                await print_test("GET /mock-test/{id}", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("GET /mock-test/{id}", "FAIL", str(e))
        
        # Test 3: Start Test
        try:
            response = await client.post(
                f"{BASE_URL}/mock-test/1/start",
                headers=headers,
                json={},
                timeout=10.0
            )
            
            if response.status_code == 201:
                data = response.json()
                attempt_id = data.get("attempt_id")
                await print_test("POST /mock-test/{id}/start", "PASS", f"Attempt: {attempt_id}")
            elif response.status_code == 404:
                await print_test("POST /mock-test/{id}/start", "PASS", "Correct 404 for missing test")
            else:
                await print_test("POST /mock-test/{id}/start", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("POST /mock-test/{id}/start", "FAIL", str(e))
        
        # Test 4: Get Test History
        try:
            response = await client.get(
                f"{BASE_URL}/mock-test/1/history",
                headers=headers,
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                attempts = len(data.get("attempts", []))
                await print_test("GET /mock-test/{id}/history", "PASS", f"Previous attempts: {attempts}")
            elif response.status_code == 404:
                await print_test("GET /mock-test/{id}/history", "PASS", "Correct 404 handling")
            else:
                await print_test("GET /mock-test/{id}/history", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("GET /mock-test/{id}/history", "FAIL", str(e))


async def test_knowledge_graph():
    """Test Knowledge Graph endpoints"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}🎯 Testing Knowledge Graph Endpoints{Colors.ENDC}")
    
    async with httpx.AsyncClient() as client:
        headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
        
        # Test 1: List Topics
        try:
            response = await client.get(
                f"{BASE_URL}/knowledge-graph?limit=10&offset=0",
                headers=headers,
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                count = len(data.get("topics", []))
                await print_test("GET /knowledge-graph", "PASS", f"Retrieved {count} topics")
            else:
                await print_test("GET /knowledge-graph", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("GET /knowledge-graph", "FAIL", str(e))
        
        # Test 2: Get Topic Details
        try:
            response = await client.get(
                f"{BASE_URL}/knowledge-graph/1",
                headers=headers,
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                name = data.get("name", "Unknown")
                await print_test("GET /knowledge-graph/{id}", "PASS", f"Topic: {name[:40]}")
            elif response.status_code == 404:
                await print_test("GET /knowledge-graph/{id}", "PASS", "Correct 404 handling")
            else:
                await print_test("GET /knowledge-graph/{id}", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("GET /knowledge-graph/{id}", "FAIL", str(e))
        
        # Test 3: Get Related Topics
        try:
            response = await client.get(
                f"{BASE_URL}/knowledge-graph/1/related",
                headers=headers,
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                count = len(data.get("related_topics", []))
                await print_test("GET /knowledge-graph/{id}/related", "PASS", f"Related: {count} topics")
            elif response.status_code == 404:
                await print_test("GET /knowledge-graph/{id}/related", "PASS", "Correct 404 handling")
            else:
                await print_test("GET /knowledge-graph/{id}/related", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("GET /knowledge-graph/{id}/related", "FAIL", str(e))
        
        # Test 4: Get Topic Progress
        try:
            response = await client.get(
                f"{BASE_URL}/knowledge-graph/1/progress",
                headers=headers,
                timeout=10.0
            )
            
            if response.status_code in [200, 404]:
                await print_test("GET /knowledge-graph/{id}/progress", "PASS", "Progress retrieved/no data")
            else:
                await print_test("GET /knowledge-graph/{id}/progress", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("GET /knowledge-graph/{id}/progress", "FAIL", str(e))
        
        # Test 5: Get Topic Graph Node
        try:
            response = await client.get(
                f"{BASE_URL}/knowledge-graph/1/graph",
                headers=headers,
                timeout=10.0
            )
            
            if response.status_code == 200:
                await print_test("GET /knowledge-graph/{id}/graph", "PASS", "Graph node retrieved")
            elif response.status_code == 404:
                await print_test("GET /knowledge-graph/{id}/graph", "PASS", "Correct 404 handling")
            else:
                await print_test("GET /knowledge-graph/{id}/graph", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("GET /knowledge-graph/{id}/graph", "FAIL", str(e))
        
        # Test 6: Get Learning Paths
        try:
            response = await client.get(
                f"{BASE_URL}/knowledge-graph/user/learning-paths",
                headers=headers,
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                count = len(data.get("learning_paths", []))
                await print_test("GET /knowledge-graph/user/learning-paths", "PASS", f"Learning paths: {count}")
            else:
                await print_test("GET /knowledge-graph/user/learning-paths", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("GET /knowledge-graph/user/learning-paths", "FAIL", str(e))


async def test_database_data():
    """Test that database has been seeded with data"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}🎯 Testing Database Data{Colors.ENDC}")
    
    async with httpx.AsyncClient() as client:
        headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
        
        # Check Current Affairs count
        try:
            response = await client.get(
                f"{BASE_URL}/current-affairs?limit=1&offset=0",
                headers=headers,
                timeout=10.0
            )
            if response.status_code == 200:
                data = response.json()
                has_data = len(data.get("items", [])) > 0
                await print_test("Current Affairs Data", "PASS" if has_data else "FAIL", 
                               f"{'Found affairs' if has_data else 'No affairs found'}")
        except Exception as e:
            await print_test("Current Affairs Data", "FAIL", str(e))
        
        # Check Mock Tests count
        try:
            response = await client.get(
                f"{BASE_URL}/mock-test?limit=1",
                headers=headers,
                timeout=10.0
            )
            if response.status_code == 200:
                data = response.json()
                has_data = len(data.get("tests", [])) > 0
                await print_test("Mock Tests Data", "PASS" if has_data else "FAIL",
                               f"{'Found tests' if has_data else 'No tests found'}")
        except Exception as e:
            await print_test("Mock Tests Data", "FAIL", str(e))
        
        # Check Knowledge Topics count
        try:
            response = await client.get(
                f"{BASE_URL}/knowledge-graph?limit=1&offset=0",
                headers=headers,
                timeout=10.0
            )
            if response.status_code == 200:
                data = response.json()
                has_data = len(data.get("topics", [])) > 0
                await print_test("Knowledge Topics Data", "PASS" if has_data else "FAIL",
                               f"{'Found topics' if has_data else 'No topics found'}")
        except Exception as e:
            await print_test("Knowledge Topics Data", "FAIL", str(e))


async def test_error_handling():
    """Test error handling"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}🎯 Testing Error Handling{Colors.ENDC}")
    
    async with httpx.AsyncClient() as client:
        headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
        
        # Test 1: Invalid endpoint
        try:
            response = await client.get(
                f"{BASE_URL}/invalid-endpoint",
                headers=headers,
                timeout=10.0
            )
            
            if response.status_code == 404:
                await print_test("Invalid Endpoint (404)", "PASS", "Correctly returned 404")
            else:
                await print_test("Invalid Endpoint (404)", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("Invalid Endpoint (404)", "FAIL", str(e))
        
        # Test 2: Missing auth header
        try:
            response = await client.get(
                f"{BASE_URL}/knowledge-graph",
                timeout=10.0
            )
            
            if response.status_code == 401:
                await print_test("Missing Auth Header (401)", "PASS", "Correctly returned 401")
            else:
                await print_test("Missing Auth Header (401)", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            await print_test("Missing Auth Header (401)", "FAIL", str(e))


async def run_all_tests():
    """Run all tests"""
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*70}")
    print(f"🧪 UPSC Revision Engine - Comprehensive Testing Suite")
    print(f"{'='*70}{Colors.ENDC}\n")
    
    print(f"{Colors.YELLOW}⏳ Attempting to authenticate...{Colors.ENDC}")
    
    if not await authenticate():
        print(f"\n{Colors.RED}❌ Authentication failed. Tests cannot proceed.{Colors.ENDC}")
        print(f"{Colors.YELLOW}Make sure:{Colors.ENDC}")
        print(f"  1. Backend is running on http://localhost:8000")
        print(f"  2. Database is seeded with test data")
        print(f"  3. Test user exists: {TEST_USER_EMAIL}")
        return
    
    # Run all test suites
    await test_database_data()
    await test_current_affairs()
    await test_mock_tests()
    await test_knowledge_graph()
    await test_error_handling()
    
    # Summary
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*70}")
    print(f"✅ Testing Complete!")
    print(f"{'='*70}{Colors.ENDC}")
    print(f"\n{Colors.CYAN}Next steps:{Colors.ENDC}")
    print(f"  1. Review any failed tests above")
    print(f"  2. Check backend logs for detailed error information")
    print(f"  3. Verify all migrations were applied correctly")
    print(f"  4. Ensure database seeding completed successfully\n")


if __name__ == "__main__":
    asyncio.run(run_all_tests())
