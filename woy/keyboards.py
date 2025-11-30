from telegram import InlineKeyboardButton, InlineKeyboardMarkup
import languages

# Главное меню
def get_main_menu_keyboard(is_admin=False, user_lang='ru', show_language_btn=False):
    """Получить главное меню с опциональной кнопкой смены языка"""
    lang_dict = languages.get_language(user_lang)
    
    keyboard = [
        [InlineKeyboardButton("👤 " + lang_dict['personal_cabinet_btn'].split()[-2:][0], callback_data='personal_cabinet')],
        [InlineKeyboardButton(lang_dict['application_btn'], callback_data='submit_application')],
        [InlineKeyboardButton(lang_dict['promotions_btn'], callback_data='promotions')],
        [InlineKeyboardButton(lang_dict['payment_btn'], callback_data='payment')],
        [InlineKeyboardButton(lang_dict['contact_manager_btn'], url='https://t.me/karinakroks'),
         InlineKeyboardButton(lang_dict['community_btn'], url='https://t.me/+gl35BSf3cBY0YjUy')],
        [InlineKeyboardButton(lang_dict['referral_btn'], callback_data='referral_menu')]
    ]
    
    # Добавляем кнопку смены языка только в начале (первый раз)
    if show_language_btn:
        keyboard.append([InlineKeyboardButton(lang_dict['language_btn'], callback_data='select_language')])
    
    # Добавляем кнопку админ-панели только для админов
    if is_admin:
        keyboard.append([InlineKeyboardButton(lang_dict['admin_panel_btn'], callback_data='admin_panel')])
    
    return InlineKeyboardMarkup(keyboard)


# Выбор языка
def get_language_selection_keyboard():
    """Клавиатура для выбора языка"""
    keyboard = [
        [InlineKeyboardButton('🇷🇺 Русский', callback_data='lang_ru'),
         InlineKeyboardButton('🇬🇧 English', callback_data='lang_en')]
    ]
    return InlineKeyboardMarkup(keyboard)


# Меню Акции/Бонусы
def get_promotions_keyboard():
    keyboard = [
        [InlineKeyboardButton("🎁 Узнать условия", callback_data='promo_conditions')],
        [InlineKeyboardButton("⬅️ Назад в меню", callback_data='back_to_main')]
    ]
    return InlineKeyboardMarkup(keyboard)


# Меню Акции
def get_actions_keyboard():
    keyboard = [
        [InlineKeyboardButton("⬅️ Назад", callback_data='promotions')]
    ]
    return InlineKeyboardMarkup(keyboard)


# Меню Бонус
def get_bonus_keyboard():
    keyboard = [
        [InlineKeyboardButton("⬅️ Назад", callback_data='promotions')]
    ]
    return InlineKeyboardMarkup(keyboard)


# Меню Оплата
def get_payment_keyboard():
    keyboard = [
        [InlineKeyboardButton("💳 Перейти к оплате", url='https://t.me/sapayobot')],
        [InlineKeyboardButton("⬅️ Назад в меню", callback_data='back_to_main')]
    ]
    return InlineKeyboardMarkup(keyboard)


# Меню Сообщество
def get_community_keyboard():
    keyboard = [
        [InlineKeyboardButton("Вступить в сообщество", url='https://t.me/+gl35BSf3cBY0YjUy')],
        [InlineKeyboardButton("⬅️ Назад в меню", callback_data='back_to_main')]
    ]
    return InlineKeyboardMarkup(keyboard)


# Меню Реферальная программа
def get_referral_menu_keyboard():
    keyboard = [
        [InlineKeyboardButton("📊 Мои рефералы", callback_data='my_referrals')],
        [InlineKeyboardButton("💵 Мои заработки", callback_data='referral_earnings')],
        [InlineKeyboardButton("🔗 Моя ссылка", callback_data='my_referral_link')],
        [InlineKeyboardButton("ℹ️ Условия программы", callback_data='referral_conditions')],
        [InlineKeyboardButton("⬅️ Назад в меню", callback_data='back_to_main')]
    ]
    return InlineKeyboardMarkup(keyboard)


# Кнопка "Добавить кнопку"
def get_add_button_keyboard():
    keyboard = [
        [InlineKeyboardButton("➕ Добавить кнопку", callback_data='add_button')]
    ]
    return InlineKeyboardMarkup(keyboard)


# Кнопка "Назад"
def get_back_keyboard():
    keyboard = [
        [InlineKeyboardButton("⬅️ Назад в меню", callback_data='back_to_main')]
    ]
    return InlineKeyboardMarkup(keyboard)


# Кнопки для подачи заявки
def get_application_buttons_keyboard():
    keyboard = [
        [InlineKeyboardButton("🔗 Перейти по ссылке", url='https://clubgg.app.link/bbCYbP4wWXb')],
        [InlineKeyboardButton("⬅️ Назад в меню", callback_data='back_to_main')]
    ]
    return InlineKeyboardMarkup(keyboard)


# ===== АДМИН-ПАНЕЛЬ =====

def get_admin_panel_keyboard():
    keyboard = [
        [InlineKeyboardButton("🔍 Поиск пользователя", callback_data='admin_search_user')],
        [InlineKeyboardButton("👥 Все пользователи", callback_data='admin_all_users')],
        [InlineKeyboardButton("📊 Статистика", callback_data='admin_stats')],
        [InlineKeyboardButton("⬅️ Назад в меню", callback_data='back_to_main')]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_user_edit_keyboard(user_id):
    keyboard = [
        [InlineKeyboardButton("💰 Баланс", callback_data=f'admin_edit_balance_{user_id}'),
         InlineKeyboardButton("🎁 Бонус", callback_data=f'admin_edit_bonus_{user_id}')],
        [InlineKeyboardButton("👥 Рефералы", callback_data=f'admin_edit_referrals_{user_id}'),
         InlineKeyboardButton("🌍 Язык", callback_data=f'admin_edit_language_{user_id}')],
        [InlineKeyboardButton("💵 Club.gg Баланс", callback_data=f'admin_edit_club_gg_balance_{user_id}'),
         InlineKeyboardButton("📊 Club.gg Статус", callback_data=f'admin_edit_club_gg_status_{user_id}')],
        [InlineKeyboardButton("🎮 Club.gg Игры", callback_data=f'admin_edit_club_gg_games_{user_id}'),
         InlineKeyboardButton("🏆 Club.gg Выигрыши", callback_data=f'admin_edit_club_gg_winnings_{user_id}')],
        [InlineKeyboardButton("🔄 Сбросить первый бонус", callback_data=f'admin_reset_bonus_{user_id}')],
        [InlineKeyboardButton("⬅️ Назад", callback_data='admin_all_users')]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_admin_panel_back_keyboard():
    keyboard = [
        [InlineKeyboardButton("⬅️ Назад в панель", callback_data='admin_panel')]
    ]
    return InlineKeyboardMarkup(keyboard)


# Личный кабинет
def get_personal_cabinet_keyboard():
    keyboard = [
        [InlineKeyboardButton("👤 Мой профиль", callback_data='my_profile')],
        [InlineKeyboardButton("📊 История", callback_data='cabinet_history')],
        [InlineKeyboardButton("⚙️ Настройки", callback_data='cabinet_settings')],
        [InlineKeyboardButton("⬅️ Назад в меню", callback_data='back_to_main')]
    ]
    return InlineKeyboardMarkup(keyboard)
