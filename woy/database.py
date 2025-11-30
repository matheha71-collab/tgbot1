from models import SessionLocal, User, Deposit, Transaction
from config import REFERRAL_BONUS_RUB, FIRST_DEPOSIT_BONUS_PERCENT, REFERRAL_COMMISSION_PERCENT
from sqlalchemy import func
import uuid
import logging

logger = logging.getLogger(__name__)


class Database:
    def __init__(self):
        self.db = SessionLocal()
    
    def get_or_create_user(self, user_id, username, first_name):
        """Получить или создать пользователя"""
        user = self.db.query(User).filter(User.user_id == user_id).first()
        if not user:
            # Генерируем реферальный код
            referral_code = f'ref_{user_id}_{uuid.uuid4().hex[:6].upper()}'
            user = User(
                user_id=user_id,
                username=username,
                first_name=first_name,
                balance=0,
                referral_code=referral_code
            )
            self.db.add(user)
            self.db.commit()
        return user
    
    def get_user(self, user_id):
        """Получить пользователя по ID"""
        return self.db.query(User).filter(User.user_id == user_id).first()
    
    def get_user_by_referral_code(self, code):
        """Получить пользователя по реферальному коду"""
        return self.db.query(User).filter(User.referral_code == code).first()
    
    def process_referral(self, user_id, referrer_user_id):
        """Обработать реферальную ссылку"""
        user = self.get_user(user_id)
        referrer = self.get_user(referrer_user_id)
        
        if not user or not referrer or user.referrer_id is not None:
            return False
        
        user.referrer_id = referrer_user_id
        referrer.referral_count += 1
        
        # Начисляем бонус за приглашение
        bonus_amount = REFERRAL_BONUS_RUB
        referrer.balance += bonus_amount
        referrer.referral_bonus_earned += bonus_amount
        
        # Добавляем транзакцию
        transaction = Transaction(
            user_id=referrer_user_id,
            amount=bonus_amount,
            transaction_type='referral_bonus',
            description=f'Бонус за приглашение пользователя {user.first_name}'
        )
        self.db.add(transaction)
        self.db.commit()
        return True
    
    def add_deposit(self, user_id, amount, bonus=0):
        """Добавить депозит"""
        user = self.get_user(user_id)
        if not user:
            return None
        
        bonus = 0  # Инициализируем бонус
        
        # Первый депозит - дополнительный бонус 100%
        if not user.first_deposit_bonus_used:
            bonus = 1  # 100% бонус
            user.first_deposit_bonus_used = True
            
            # Если есть реферер, начисляем комиссию ТОЛЬКО при первом батине
            if user.referrer_id:
                referrer = self.get_user(user.referrer_id)
                commission = amount * (REFERRAL_COMMISSION_PERCENT / 100)
                referrer.balance += commission
                
                transaction = Transaction(
                    user_id=user.referrer_id,
                    amount=commission,
                    transaction_type='referral_bonus',
                    description=f'10% комиссия с первого батина {user.first_name}'
                )
                self.db.add(transaction)
        
        deposit = Deposit(
            user_id=user_id,
            amount=amount,
            bonus_amount=bonus,
            status='confirmed'
        )
        user.balance += amount + bonus
        
        self.db.add(deposit)
        self.db.commit()
        return deposit
    
    def add_transaction(self, user_id, amount, trans_type, description):
        """Добавить транзакцию"""
        user = self.get_user(user_id)
        if not user:
            return None
        
        transaction = Transaction(
            user_id=user_id,
            amount=amount,
            transaction_type=trans_type,
            description=description
        )
        
        if trans_type in ['bet', 'withdrawal']:
            user.balance -= amount
        elif trans_type in ['win', 'bonus']:
            user.balance += amount
        
        self.db.add(transaction)
        self.db.commit()
        return transaction
    
    def get_user_referrals(self, user_id, limit=10):
        """Получить рефералов пользователя"""
        return self.db.query(User).filter(User.referrer_id == user_id).limit(limit).all()
    
    def get_user_stats(self, user_id):
        """Получить статистику пользователя"""
        user = self.get_user(user_id)
        if not user:
            return None
        
        referrals = self.db.query(User).filter(User.referrer_id == user_id).count()
        total_deposits = self.db.query(Deposit).filter(Deposit.user_id == user_id).with_entities(
            func.sum(Deposit.amount)
        ).scalar() or 0
        
        return {
            'balance': user.balance,
            'referral_count': referrals,
            'referral_bonus': user.referral_bonus_earned,
            'total_deposits': total_deposits,
            'first_deposit_bonus_used': user.first_deposit_bonus_used
        }
    
    def close(self):
        """Закрыть сессию"""
        self.db.close()
    
    # ===== АДМИН-ПАНЕЛЬ =====
    
    def search_users(self, query):
        """Поиск пользователей по имени, username или user_id"""
        try:
            # Пытаемся найти по user_id
            user_id = int(query)
            user = self.db.query(User).filter(User.user_id == user_id).first()
            if user:
                return [user]
        except ValueError:
            pass
        
        # Поиск по имени или username
        users = self.db.query(User).filter(
            (User.first_name.ilike(f'%{query}%')) |
            (User.username.ilike(f'%{query}%'))
        ).limit(10).all()
        return users
    
    def update_user_balance(self, user_id, new_balance):
        """Обновить баланс пользователя"""
        user = self.get_user(user_id)
        if user:
            old_balance = user.balance
            user.balance = new_balance
            
            # Логируем изменение
            transaction = Transaction(
                user_id=user_id,
                amount=new_balance - old_balance,
                transaction_type='admin_adjustment',
                description=f'Админ изменил баланс: {old_balance} → {new_balance}'
            )
            self.db.add(transaction)
            self.db.commit()
            return True
        return False
    
    def update_user_referral_bonus(self, user_id, new_bonus):
        """Обновить реферальный бонус пользователя"""
        user = self.get_user(user_id)
        if user:
            user.referral_bonus_earned = new_bonus
            self.db.commit()
            return True
        return False
    
    def update_user_referral_count(self, user_id, new_count):
        """Обновить количество рефералов"""
        user = self.get_user(user_id)
        if user:
            user.referral_count = new_count
            self.db.commit()
            return True
        return False
    
    def reset_first_deposit_bonus(self, user_id):
        """Сбросить флаг первого бонуса"""
        user = self.get_user(user_id)
        if user:
            user.first_deposit_bonus_used = False
            self.db.commit()
            return True
        return False
    
    def get_all_users(self):
        """Получить всех пользователей"""
        try:
            users = self.db.query(User).all()
            return users
        except Exception as e:
            logger.error(f"Ошибка при получении пользователей: {e}")
            return []
    
    def get_all_users_stats(self):
        """Получить статистику всех пользователей"""
        try:
            users = self.db.query(User).all()
            total_users = len(users)
            total_balance = sum(u.balance for u in users)
            total_referrals = sum(u.referral_count for u in users)
            total_bonus_paid = sum(u.referral_bonus_earned for u in users)
            
            # Получаем информацию о депозитах
            deposits = self.db.query(Deposit).all()
            total_deposits = len(deposits)
            total_deposit_amount = sum(d.amount for d in deposits) if deposits else 0
            
            # Пользователи с рефалами
            users_with_referrals = len([u for u in users if u.referral_count > 0])
            
            return {
                'total_users': total_users,
                'total_balance': total_balance,
                'total_referrals': total_referrals,
                'total_bonus_paid': total_bonus_paid,
                'total_deposits': total_deposits,
                'total_deposit_amount': total_deposit_amount,
                'users_with_referrals': users_with_referrals,
                'active_today': total_users,
                'avg_balance': total_balance // total_users if total_users > 0 else 0
            }
        except Exception as e:
            logger.error(f"Ошибка при получении статистики: {e}")
            return {}
    
    def set_user_language(self, user_id: int, language: str) -> bool:
        """Установить язык пользователя"""
        try:
            user = self.get_user(user_id)
            if user:
                user.language = language if language in ['ru', 'en'] else 'ru'
                self.db.commit()
                return True
            return False
        except Exception as e:
            logger.error(f"Ошибка при установке языка: {e}")
            return False
    
    def get_user_language(self, user_id: int) -> str:
        """Получить язык пользователя"""
        try:
            user = self.get_user(user_id)
            return user.language if user else 'ru'
        except:
            return 'ru'
    
    def update_club_gg_data(self, user_id: int, balance: float = None, status: str = None, 
                           games: int = None, winnings: float = None, account_id: str = None) -> bool:
        """Обновить данные club.gg пользователя"""
        try:
            user = self.get_user(user_id)
            if not user:
                return False
            
            if balance is not None:
                user.club_gg_balance = balance
            if status is not None:
                user.club_gg_status = status
            if games is not None:
                user.club_gg_games = games
            if winnings is not None:
                user.club_gg_winnings = winnings
            if account_id is not None:
                user.club_gg_account_id = account_id
            
            self.db.commit()
            return True
        except Exception as e:
            logger.error(f"Ошибка при обновлении данных club.gg: {e}")
            return False
    
    def get_club_gg_data(self, user_id: int) -> dict:
        """Получить данные club.gg пользователя"""
        try:
            user = self.get_user(user_id)
            if not user:
                return {}
            
            return {
                'balance': user.club_gg_balance,
                'status': user.club_gg_status,
                'games': user.club_gg_games,
                'winnings': user.club_gg_winnings,
                'account_id': user.club_gg_account_id
            }
        except Exception as e:
            logger.error(f"Ошибка при получении данных club.gg: {e}")
            return {}
