from fastapi import FastAPI
from api.endpoints import router as book_router
from api.auth import router as auth_router 

app = FastAPI(
    title="Library API (MongoDB + Auth Edition)",
    description="API для бібліотеки з авторизацією через Access та Refresh токени",
    version="2.0.0"
)

app.include_router(auth_router)

app.include_router(book_router, prefix="/books", tags=["books"])

@app.get("/")
async def root():
    return {
        "message": "Welcome to the Secure MongoDB Library API",
        "docs": "/docs",
        "auth_status": "Token-based authentication enabled"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)