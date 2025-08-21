from typing import TYPE_CHECKING
from datetime import datetime

from sqlalchemy import String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from . import Base, OnDelete

if TYPE_CHECKING:
    from . import User


class Post(Base):
    title: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text, default="Without a description")
    time_created: Mapped[datetime] = mapped_column(
        default=datetime.now, server_default=func.now()
    )
    time_updated: Mapped[datetime] = mapped_column(
        default=datetime.now, onupdate=datetime.now, server_default=func.now()
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete=OnDelete.CASCADE))
    user: Mapped['User'] = relationship(back_populates='posts')
