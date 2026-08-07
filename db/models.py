from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, JSON
from datetime import datetime

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False, index=True)
    wallet_address = Column(String(42), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class LimitOrder(Base):
    __tablename__ = "limit_orders"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, index=True)
    chain = Column(String(20), nullable=False)
    token_in = Column(String(42), nullable=False)
    token_out = Column(String(42), nullable=False)
    amount_in = Column(Float, nullable=False)
    price_trigger = Column(Float, nullable=False)
    status = Column(String(20), default="pending")  # pending, executed, cancelled
    tx_hash = Column(String(66), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    executed_at = Column(DateTime, nullable=True)


class DCAPlan(Base):
    __tablename__ = "dca_plans"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, index=True)
    chain = Column(String(20), nullable=False)
    token_in = Column(String(42), nullable=False)
    token_out = Column(String(42), nullable=False)
    amount_per_purchase = Column(Float, nullable=False)
    interval_hours = Column(Integer, nullable=False)
    total_purchases = Column(Integer, default=0)
    max_purchases = Column(Integer, nullable=True)  # None = unlimited
    status = Column(String(20), default="active")  # active, paused, completed
    last_executed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
