import enum
from datetime import date

from sqlalchemy import Date, Enum, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

class Status(str, enum.Enum):
    applied = "applied"
    oa = "oa"
    interview = "interview"
    offer = "offer"
    rejected = "rejected"


class User(Base):
    __tablename__="users"
    id : Mapped[int]= mapped_column(primary_key=True)
    email : Mapped[str] = mapped_column(String(255) , unique = True , index = True)
    hashed_password : Mapped[str] = mapped_column(String(255))

    applications : Mapped[list["Application"]] = relationship(back_populates="owner", cascade="all, delete-orphan")


class Application(Base):
    __tablename__ ="applications"
    __table_args__ = (Index("ix_applications_user_status", "user_id", "status"),)
    id : Mapped[int] = mapped_column(primary_key= True)
    user_id : Mapped[int] = mapped_column(ForeignKey("users.id"))
    company : Mapped[str] = mapped_column(String(200))
    role : Mapped[str] = mapped_column(String(200))
    link : Mapped[str| None] = mapped_column(String(500))
    status : Mapped[Status] = mapped_column(Enum(Status), default=Status.applied)
    date_applied : Mapped[date] = mapped_column(Date)
    notes : Mapped[str| None] = mapped_column(Text)
    owner : Mapped["User"] = relationship(back_populates="applications")