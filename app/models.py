from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Link(Base):
    __tablename__ = "links"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(32), unique=True, index=True, nullable=False)
    original_url = Column(Text, nullable=False)
    total_clicks = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    clicks = relationship(
        "ClickEvent",
        back_populates="link",
        cascade="all, delete-orphan",
        order_by="ClickEvent.clicked_at.desc()",
    )


class ClickEvent(Base):
    __tablename__ = "click_events"

    id = Column(Integer, primary_key=True, index=True)
    link_id = Column(Integer, ForeignKey("links.id", ondelete="CASCADE"), nullable=False, index=True)
    clicked_at = Column(DateTime, default=utc_now, nullable=False, index=True)
    user_agent = Column(Text, nullable=True)
    referrer = Column(Text, nullable=True)

    link = relationship("Link", back_populates="clicks")