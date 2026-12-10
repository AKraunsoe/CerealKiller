import os
from contextlib import asynccontextmanager
from typing import Annotated

from bson import ObjectId
from fastapi import APIRouter, FastAPI, HTTPException, Request, Response, Depends, Query
from starlette.middleware.sessions import SessionMiddleware

from .parser import parse_csv
from .mongo.cereal_queries import get_cereal, add_cereal, delete_cereal
from .mongo.account_queries import authenticate, add_account
from .account import CreateAccount, LoginBody
from .cereal import Cereal, RemoveCereal


SESSION_SECONDS = 3600

@asynccontextmanager
async def lifespan(app: FastAPI):
    await parse_csv()
    yield


app = FastAPI(title="Cereal API", lifespan=lifespan)
app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ["SESSION_SECRET"],
    max_age=SESSION_SECONDS,
    same_site="strict",
    https_only=os.environ.get("SESSION_HTTPS_ONLY", "true").lower() != "false",
)
cereal = APIRouter(prefix="/cereal", tags=["Cereal"])
account = APIRouter(prefix="/account", tags=["Account"])

async def require_login(request: Request) -> str:
    user_id = request.session.get("user_id")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Login required")
    return user_id

@cereal.get("/all")
async def get_cereals_endpoint(filters: Annotated[
        list[str] | None,
        Query(alias="filter", description="Repeatable filter: field:operator:value"),
    ] = None,) -> list[dict[str, object]]:
    return await get_cereal(None, filters or [])

@cereal.get("/{id}")
async def get_cereal_endpoint(id: str) -> dict[str, object]:
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=422, detail="Invalid cereal ObjectId")
    cereals = await get_cereal(ObjectId(id))
    if not cereals:
        raise HTTPException(status_code=404, detail="Cereal not found")
    return cereals[0]

@cereal.post("/add", dependencies=[Depends(require_login)])
async def create_cereal_endpoint(body: Cereal) -> dict[str, str]:
    cereal_id = await add_cereal(body)
    return {"_id": cereal_id}

@cereal.delete("/remove", dependencies=[Depends(require_login)])
async def delete_cereal_endpoint(body: RemoveCereal) -> dict[str, bool]:
    deleted = await delete_cereal(body)
    if deleted == 0: raise HTTPException(status_code=404, detail="Cereal not found")
    return {"deleted": True}



@account.post("/login")
async def login_user_endpoint(body: LoginBody, request: Request) -> dict[str, bool]:
    user_id = await authenticate(body)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    request.session.clear()
    request.session["user_id"] = str(user_id)
    return {"logged_in": True}

@account.post("/create")
async def create_user_endpoint(body: CreateAccount, request: Request) -> dict[str, bool]:
    user_id = await add_account(body);
    if user_id is None: raise HTTPException(status_code=401, detail="User already exists")
    request.session.clear()
    request.session["user_id"] = str(user_id)
    return {"logged_in": True}

@account.post("/logout")
async def logout_user_endpoint(request: Request) -> dict[str, bool]:
    request.session.clear()
    return {"logged_out": True}

app.include_router(cereal)
app.include_router(account)
