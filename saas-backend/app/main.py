from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import Base, engine
from app.api.routes import auth, admin, content, subscription, dashboard, comment
from app.models import user, content as content_model, subscription as subscription_model, comment as comment_model

# from slowapi import Limiter
# from slowapi.util import get_remote_address
from app.core.limiter import limiter
app = FastAPI(title="SaaS Platform")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all for now (dev)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# limiter = Limiter(key_func=get_remote_address)

app.state.limiter = limiter


Base.metadata.create_all(bind=engine)


app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(content.router)
app.include_router(subscription.router)
app.include_router(dashboard.router)
app.include_router(comment.router)