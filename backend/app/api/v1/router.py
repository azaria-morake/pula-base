from fastapi import APIRouter

from app.api.v1 import ai, auth, courses, learner, ops, submissions, uploads, verify

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(learner.router)
api_router.include_router(courses.router)
api_router.include_router(uploads.router)
api_router.include_router(submissions.router)
api_router.include_router(ops.router)
api_router.include_router(ai.router)
api_router.include_router(verify.router)

