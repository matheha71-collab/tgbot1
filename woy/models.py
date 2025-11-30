from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from config import DATABASE_URL

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, unique=True, index=True)
    username = Column(String, nullable=True)
    first_name = Column(String)
    balance = Column(Float, default=0)
    bonus = Column(Float, default=0)
    referrer_id = Column(Integer, ForeignKey('users.user_id'), nullable=True)
    referral_code = Column(String, unique=True, index=True)
    referral_count = Column(Integer, default=0)
    referral_bonus_earned = Column(Float, default=0)
    first_deposit_bonus_used = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow)
    
    # Многоязычность
    language = Column(String, default='ru')  # 'ru' или 'en'
    
    # Данные club.gg
    club_gg_balance = Column(Float, default=0)  # Финансы на club.gg
    club_gg_status = Column(String, default='inactive')  # active, inactive, banned
    club_gg_games = Column(Integer, default=0)  # Количество сыгранных игр
    club_gg_winnings = Column(Float, default=0)  # Общие выигрыши
    club_gg_account_id = Column(String, nullable=True)  # ID аккаунта на club.gg
    
    # Отношения
    referrals = relationship('User', backref='referrer', remote_side=[user_id])
    deposits = relationship('Deposit', back_populates='user')
    transactions = relationship('Transaction', back_populates='user')
    
    def __repr__(self):
        return f'<User {self.user_id}>'


class Deposit(Base):
    __tablename__ = 'deposits'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.user_id'), index=True)
    amount = Column(Float)
    bonus_amount = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default='pending')  # pending, confirmed, rejected
    
    user = relationship('User', back_populates='deposits')


class Transaction(Base):
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.user_id'), index=True)
    amount = Column(Float)
    transaction_type = Column(String)  # bet, win, bonus, referral_bonus
    description = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship('User', back_populates='transactions')


class GameSession(Base):
    __tablename__ = 'game_sessions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.user_id'))
    game_type = Column(String)
    bet_amount = Column(Float)
    result = Column(String)  # win, lose, pending
    winnings = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


# Создание таблиц
Base.metadata.create_all(engine)
