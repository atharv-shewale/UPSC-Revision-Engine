from fastapi import APIRouter
from app.api.v1.endpoints import users, resources, chat, revision, pyq, planner, mcq, answer_writing, current_affairs, mock_test, knowledge_graph

api_router = APIRouter()
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(resources.router, prefix="/resources", tags=["resources"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(revision.router, prefix="/revision", tags=["revision"])
api_router.include_router(pyq.router, prefix="/pyq", tags=["pyq"])
api_router.include_router(planner.router, prefix="/planner", tags=["planner"])
api_router.include_router(mcq.router, prefix="/mcq", tags=["mcq"])
api_router.include_router(answer_writing.router, prefix="/answer-writing", tags=["answer-writing"])
api_router.include_router(current_affairs.router, prefix="/current-affairs", tags=["current-affairs"])
api_router.include_router(mock_test.router, prefix="/mock-test", tags=["mock-test"])
api_router.include_router(knowledge_graph.router, prefix="/knowledge-graph", tags=["knowledge-graph"])
