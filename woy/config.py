import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_ID = int(os.getenv('ADMIN_ID', '0'))
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///casino_bot.db')

# Connection config (в секундах)
CONNECT_TIMEOUT = 60  # Увеличено для надёжного подключения
READ_TIMEOUT = 60
WRITE_TIMEOUT = 60
GET_UPDATES_TIMEOUT = 45  # Длительное подключение для polling

# Restart config
REQUEST_KWARGS = {
    'connect_timeout': CONNECT_TIMEOUT,
    'read_timeout': READ_TIMEOUT,
    'write_timeout': WRITE_TIMEOUT,
    'pool_connections': 10,
    'pool_maxsize': 10,
}

# Referral system
REFERRAL_BONUS_RUB = 50  # Бонус за приглашение друга
FIRST_DEPOSIT_BONUS_PERCENT = 100  # 100% бонус на первый депозит
MIN_BET_FOR_BONUS = 50000  # Минимальный бет для активации бонуса
REFERRAL_COMMISSION_PERCENT = 10  # 10% комиссия с первого батина реферала

# Game config
GAMES_LIST = {
    'crash': 'Краш',
    'mines': 'Мины',
    'roulette': 'Рулетка',
    'dice': 'Кубики'
}

# Timeouts
MESSAGE_WAIT_TIME = 1  # минута
GLOBAL_SEARCH_ENABLED = True
