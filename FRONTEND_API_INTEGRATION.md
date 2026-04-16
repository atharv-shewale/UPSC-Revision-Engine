# Frontend API Integration Guide

## Overview
This guide explains how to replace mock data with real API calls across all UPSC Revision Engine frontend pages.

## Setup

### 1. Environment Variables
Create `.env.local` in the `frontend/` directory:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 2. Authentication
All API calls automatically include JWT tokens from localStorage:
- Token is retrieved from `localStorage.getItem("token")`
- Set during login and stored for subsequent requests
- Automatically redirects to `/login` on 401 Unauthorized

## API Service Module
Located at: `frontend/src/lib/api-services.ts`

### Available Services:
- `mcqAPI` - MCQ endpoints
- `answerWritingAPI` - Answer Writing endpoints  
- `revisionAPI` - Flashcard endpoints
- `pyqAPI` - PYQ endpoints
- `userAPI` - User profile endpoints
- `gamificationAPI` - Gamification stats

## Page Integration Examples

### 1. MCQ Page Integration

**Before (Mock Data):**
```typescript
const mockQuestions: MCQQuestion[] = [...]
setQuestions(mockQuestions)
```

**After (API Call):**
```typescript
import { mcqAPI } from '@/lib/api-services';

const handleStartQuiz = async () => {
  try {
    const response = await mcqAPI.generateMCQSet(topic, difficulty, 10);
    setQuestions(response.questions || []);
  } catch (err) {
    setError('Failed to load questions');
  }
};
```

**File Location:** `frontend/src/app/mcq/page.tsx`
**Reference Implementation:** `frontend/src/app/mcq/page-api.tsx`

### 2. Answer Writing Page Integration

**Key Changes:**
```typescript
import { answerWritingAPI } from '@/lib/api-services';

// Load questions on mount
useEffect(() => {
  const loadQuestions = async () => {
    const questions = await answerWritingAPI.getQuestions(paper);
    setQuestions(questions);
  };
  loadQuestions();
}, [paper]);

// Submit answer for evaluation
const handleEvaluate = async (answer: string) => {
  const evaluation = await answerWritingAPI.evaluateAnswer(
    selectedQuestion.id,
    answer
  );
  setEvaluation(evaluation);
};

// Save draft
const handleSaveDraft = async (answer: string) => {
  await answerWritingAPI.saveDraft(selectedQuestion.id, answer);
};
```

**File Location:** `frontend/src/app/answer-writing/page.tsx`

### 3. Current Affairs Page Integration

**Key Changes:**
```typescript
// Current Affairs don't have backend yet, but follow same pattern:
// GET /api/v1/current-affairs
// GET /api/v1/current-affairs/{id}
// POST /api/v1/current-affairs/{id}/notes

// Once endpoints are created, integrate using:
import { currentAffairsAPI } from '@/lib/api-services';

const loadAffairs = async () => {
  const affairs = await currentAffairsAPI.getAll(filters);
  setAffairs(affairs);
};
```

**File Location:** `frontend/src/app/current-affairs/page.tsx`

### 4. Mock Test Page Integration

**Key Changes:**
```typescript
// GET /api/v1/mock-tests/{testId}/questions
// POST /api/v1/mock-tests/{testId}/submit

import { mockTestAPI } from '@/lib/api-services';

const loadTest = async (testId: string) => {
  const test = await mockTestAPI.getTest(testId);
  setQuestions(test.questions);
};

const submitTest = async (answers: Record<number, string>) => {
  const result = await mockTestAPI.submitTest(testId, answers);
  setResults(result);
};
```

**File Location:** `frontend/src/app/mock-test/page.tsx`

### 5. Knowledge Graph Page Integration

**Key Changes:**
```typescript
// GET /api/v1/knowledge-graph/topics
// GET /api/v1/knowledge-graph/topics/{topicId}

import { knowledgeGraphAPI } from '@/lib/api-services';

const loadTopics = async () => {
  const topics = await knowledgeGraphAPI.getTopics(category);
  setTopics(topics);
};
```

**File Location:** `frontend/src/app/knowledge-graph/page.tsx`

## Error Handling Pattern

All API methods follow this pattern:
```typescript
try {
  const data = await api.method(params);
  setData(data);
} catch (err) {
  console.error('Error:', err);
  setError('User-friendly error message');
}
```

## Rate Limiting

The API implements rate limiting for:
- MCQ generation: 10 requests/minute per user
- Answer evaluation: 5 requests/minute per user
- Other endpoints: 100 requests/minute per user

Handle 429 (Too Many Requests):
```typescript
if (err.status === 429) {
  setError('Too many requests. Please wait a moment.');
}
```

## Testing

### 1. Local Development
```bash
cd frontend
npm run dev
# Visit http://localhost:3000
```

### 2. Test API Connectivity
```bash
# Test MCQ endpoint
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/api/v1/mcq/performance/stats
```

### 3. Mock Data for Testing
When API is unavailable, pages should fall back to mock data:
```typescript
const data = await api.method(params).catch(() => mockData);
```

## Backend Endpoints Summary

### MCQ Endpoints
- `POST /api/v1/mcq/generate` - Generate 10 adaptive MCQs
- `GET /api/v1/mcq/{id}` - Fetch question (no answer)
- `POST /api/v1/mcq/submit` - Submit answer & get evaluation
- `GET /api/v1/mcq/performance/stats` - Get user performance

### Answer Writing Endpoints
- `GET /api/v1/answer-writing/questions` - List all questions
- `GET /api/v1/answer-writing/questions/{id}/template` - Get template
- `POST /api/v1/answer-writing/save-draft` - Save draft
- `POST /api/v1/answer-writing/evaluate` - Evaluate answer
- `GET /api/v1/answer-writing/performance` - Get performance stats

### Additional Endpoints Needed
These still need to be created:
- Current Affairs endpoints (CRUD)
- Mock Test endpoints (GET tests, POST submit)
- Knowledge Graph endpoints (GET topics)
- Chat/RAG endpoints (integration with existing chat_service)

## Migration Checklist

- [ ] Update MCQ page to use API
- [ ] Update Answer Writing page to use API
- [ ] Update Current Affairs page with new endpoints
- [ ] Update Mock Test page with new endpoints
- [ ] Update Knowledge Graph page with new endpoints
- [ ] Add error handling with fallback mock data
- [ ] Test all API calls in development
- [ ] Deploy to staging environment
- [ ] Run end-to-end tests
- [ ] Deploy to production

## Common Issues & Solutions

### Issue: 401 Unauthorized
**Solution:** Ensure token is stored in localStorage after login

### Issue: CORS errors
**Solution:** Backend must include CORS headers. Check FastAPI CORS middleware configuration.

### Issue: API timeout
**Solution:** Increase timeout in `frontend/src/lib/api.ts`:
```typescript
const response = await fetch(..., { signal: AbortSignal.timeout(30000) });
```

### Issue: Mock data not matching API response
**Solution:** Update mock data interfaces to match actual API response types in `api-services.ts`

## References

- API Service Definitions: `frontend/src/lib/api-services.ts`
- Example Implementation: `frontend/src/app/mcq/page-api.tsx`
- Base API Client: `frontend/src/lib/api.ts`
- Backend Documentation: `backend/README.md`
