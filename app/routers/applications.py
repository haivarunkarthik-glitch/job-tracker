from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app import schemas
from app.database import get_db
from app.deps import get_current_user
from app.models import Application, Status, User


router = APIRouter(prefix="/applications", tags=["applications"])

def get_owned(db: Session, app_id: int, user: User) -> Application:
    obj = db.scalar(
        select(Application).where(Application.id == app_id, Application.user_id == user.id)
    )
    if obj is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return obj

@router.post("", response_model=schemas.ApplicationOut, status_code=201)

def create_application(
    data: schemas.ApplicationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    obj = Application(**data.model_dump(), user_id=user.id)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("", response_model=schemas.Page)

def list_applications(
    status: Status | None = None,
    search: str | None = Query(None, description="Matches company or role"),
    applied_from: date | None = None,
    applied_to: date | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    filters = [Application.user_id == user.id]
    if status:
        filters.append(Application.status == status)
    if search:
        like = f"%{search}%"
        filters.append(or_(Application.company.ilike(like), Application.role.ilike(like)))
    if applied_from:
        filters.append(Application.date_applied >= applied_from)
    if applied_to:
        filters.append(Application.date_applied <= applied_to)

    total = db.scalar(select(func.count()).select_from(Application).where(*filters))
    items = db.scalars(
        select(Application)
        .where(*filters)
        .order_by(Application.date_applied.desc(), Application.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return {"items": items, "total": total, "page": page, "page_size": page_size}

@router.get("/stats/summary", response_model=schemas.Stats)

def stats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.execute(
        select(Application.status, func.count())
        .where(Application.user_id == user.id)
        .group_by(Application.status)
    ).all()
    by_status = {s.value: 0 for s in Status}
    for s, count in rows:
        by_status[s.value] = count
    total = sum(by_status.values())
    responded = total - by_status["applied"]  # anything that moved past "applied"
    return {
        "total": total,
        "by_status": by_status,
        "response_rate": round(responded / total, 2) if total else 0.0,
    }

@router.get("/{app_id}", response_model=schemas.ApplicationOut)
def get_application(
    app_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return get_owned(db, app_id, user)


@router.patch("/{app_id}", response_model=schemas.ApplicationOut)
def update_application(
    app_id: int,
    data: schemas.ApplicationUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    obj = get_owned(db, app_id, user)
    for key, value in data.model_dump(exclude_none=True).items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{app_id}", status_code=204)
def delete_application(
    app_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    db.delete(get_owned(db, app_id, user))
    db.commit()