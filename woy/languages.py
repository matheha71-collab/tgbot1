"""
Многоязычная поддержка для бота
Поддерживаемые языки: RU (русский), EN (английский)
"""

LANGUAGES = {
    'ru': '🇷🇺 Русский',
    'en': '🇬🇧 English'
}

# ===== РУССКИЙ ЯЗЫК =====
RU = {
    'welcome': "👋 Привет! Рад тебя видеть в нашем клубе 🎰\n\nЗдесь можно узнать о ближайших играх, бонусах и прокачать свой скилл.\n\nГотов начать?",
    'main_menu': "📋 Главное меню\n\nВыберите действие из предложенных ниже:",
    'language_select': "🌍 Выберите язык интерфейса\n\nВыбранный язык будет использоваться во всем интерфейсе.",
    'personal_cabinet': "👤 ЛИЧНЫЙ КАБИНЕТ\n\nЗдесь вы можете просмотреть свою информацию и управлять профилем.\n\nВыберите действие ниже 👇",
    'cabinet_history': "📊 ИСТОРИЯ\n\nЗдесь отображается история ваших операций:\n\n🔄 История загружается...\n\n(Полная история операций скоро будет доступна)",
    'cabinet_settings': "⚙️ НАСТРОЙКИ\n\nДоступные параметры настройки:\n\n🔔 Уведомления: включены\n📱 Язык: Русский\n🌙 Тема: светлая\n\n(Расширенные настройки скоро будут доступны)",
    'personal_cabinet_btn': '👤 Личный кабинет',
    'application_btn': '📝 Подать заявку',
    'promotions_btn': '🎰 Акции/Бонусы',
    'payment_btn': '💳 Оплата',
    'contact_manager_btn': '💬 Общение с менеджером',
    'community_btn': '👥 Сообщество',
    'referral_btn': '🔗 Реферальная программа',
    'admin_panel_btn': '🔧 Админ-панель',
    'language_btn': '🌍 Изменить язык',
    'my_profile_btn': '👤 Мой профиль',
    'history_btn': '📊 История',
    'settings_btn': '⚙️ Настройки',
    'back_btn': '⬅️ Назад в меню',
    'promotions': "🎰 Акции и Бонусы клуба\n\nЗдесь вы найдете информацию о текущих акциях и бонусах:\n\n📌 Новости клуба\n1️⃣ Ближайший турнир – в субботу, 18:00.\n2️⃣ Новый бонус за приглашение друга.\n3️⃣ Теперь у нас регулярные офлайн-игры каждую среду!\n\n🎁 Выбери действие:",
}

# ===== АНГЛИЙСКИЙ ЯЗЫК =====
EN = {
    'welcome': "👋 Hello! Welcome to our club 🎰\n\nHere you can learn about upcoming games, bonuses and improve your skills.\n\nReady to start?",
    'main_menu': "📋 MAIN MENU\n\nPlease select an action from the options below:",
    'language_select': "🌍 Select interface language\n\nThe selected language will be used throughout the interface.",
    'personal_cabinet': "👤 PERSONAL CABINET\n\nHere you can view your information and manage your profile.\n\nChoose an action below 👇",
    'cabinet_history': "📊 HISTORY\n\nYour transaction history is displayed here:\n\n🔄 Loading history...\n\n(Full transaction history will be available soon)",
    'cabinet_settings': "⚙️ SETTINGS\n\nAvailable setting parameters:\n\n🔔 Notifications: enabled\n📱 Language: English\n🌙 Theme: light\n\n(Advanced settings will be available soon)",
    'personal_cabinet_btn': '👤 Personal Cabinet',
    'application_btn': '📝 Submit Application',
    'promotions_btn': '🎰 Promotions/Bonuses',
    'payment_btn': '💳 Payment',
    'contact_manager_btn': '💬 Contact Manager',
    'community_btn': '👥 Community',
    'referral_btn': '🔗 Referral Program',
    'admin_panel_btn': '🔧 Admin Panel',
    'language_btn': '🌍 Change Language',
    'my_profile_btn': '👤 My Profile',
    'history_btn': '📊 History',
    'settings_btn': '⚙️ Settings',
    'back_btn': '⬅️ Back to Menu',
    'promotions': "🎰 Club Promotions and Bonuses\n\nHere you will find information about current promotions and bonuses:\n\n📌 Club News\n1️⃣ Upcoming tournament - Saturday, 18:00.\n2️⃣ New bonus for inviting a friend.\n3️⃣ Now we have regular offline games every Wednesday!\n\n🎁 Choose an action:",
}

def get_language(lang_code: str) -> dict:
    """Получить словарь переводов для языка"""
    if lang_code == 'en':
        return EN
    return RU

def get_text(user_lang: str, key: str, **kwargs) -> str:
    """Получить переведенный текст с форматированием"""
    lang_dict = get_language(user_lang)
    text = lang_dict.get(key, '')
    
    if kwargs:
        try:
            return text.format(**kwargs)
        except KeyError:
            return text
    return text
