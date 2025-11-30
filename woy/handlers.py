from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.constants import ChatAction, ParseMode
import keyboards
import messages
import languages
from database import Database
import logging
import os

logger = logging.getLogger(__name__)

class Handlers:
    def __init__(self):
        self.db = None
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        user = update.effective_user
        chat_id = update.effective_chat.id
        
        self.db = Database()
        
        # Импортируем конфиг для проверки админа
        from config import ADMIN_ID
        is_admin = (user.id == ADMIN_ID)
        
        # Создаём или получаем пользователя
        db_user = self.db.get_or_create_user(user.id, user.username, user.first_name)
        user_lang = db_user.language if db_user else 'ru'
        context.user_data['language'] = user_lang
        
        # Если пользователь новый (первый раз), показываем выбор языка
        if db_user and db_user.created_at:
            is_new_user = (user.id == db_user.user_id and db_user.language == 'ru' and not context.user_data.get('language_selected'))
        else:
            is_new_user = False
        
        # Проверяем реферальный код из параметров
        if context.args and len(context.args) > 0:
            referral_code = context.args[0]
            referrer = self.db.get_user_by_referral_code(referral_code)
            if referrer and db_user.referrer_id is None:
                self.db.process_referral(user.id, referrer.user_id)
                await context.bot.send_message(
                    chat_id=chat_id,
                    text=f"✅ <b>Вы успешно активировали реферальный код!</b>\n\n"
                         f"💰 Вы получили бонус <b>50 RUB</b> от {referrer.first_name}!\n\n"
                         f"📈 После первого пополнения баланса вы оба получите дополнительные бонусы.",
                    parse_mode=ParseMode.HTML
                )
                return
        
        # Если новый пользователь, показываем выбор языка
        if is_new_user or not context.user_data.get('language_selected'):
            await context.bot.send_message(
                chat_id=chat_id,
                text=languages.get_text('ru', 'language_select'),
                reply_markup=keyboards.get_language_selection_keyboard(),
                parse_mode=ParseMode.HTML
            )
            context.user_data['language_selected'] = True
            return
        
        # Отправляем приветственное сообщение с фото меню KINGXXX CLUB
        menu_image_path = os.path.join(os.path.dirname(__file__), 'kingxxx_club.png')
        
        try:
            with open(menu_image_path, 'rb') as photo:
                await context.bot.send_photo(
                    chat_id=chat_id,
                    photo=photo,
                    caption=languages.get_text(user_lang, 'welcome'),
                    reply_markup=keyboards.get_main_menu_keyboard(is_admin=is_admin, user_lang=user_lang),
                    parse_mode=ParseMode.HTML
                )
        except FileNotFoundError:
            # Если картинка не найдена, отправляем обычное сообщение
            await context.bot.send_message(
                chat_id=chat_id,
                text=languages.get_text(user_lang, 'welcome'),
                reply_markup=keyboards.get_main_menu_keyboard(is_admin=is_admin, user_lang=user_lang),
                parse_mode=ParseMode.HTML
            )
    
    async def show_main_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать главное меню"""
        query = update.callback_query
        user_id = update.effective_user.id
        self.db = Database()
        
        # Импортируем конфиг для проверки админа
        from config import ADMIN_ID
        
        is_admin = (user_id == ADMIN_ID)
        
        await query.answer()
        
        # Получаем путь к картинке
        image_path = os.path.join(os.path.dirname(__file__), '46cbad37-84e1-404f-9211-d97e8c683f93.png')
        
        try:
            # Проверяем есть ли уже фото в сообщении
            if query.message.photo:
                # Если есть фото, редактируем подпись
                await query.edit_message_caption(
                    caption=messages.MAIN_MENU_MESSAGE,
                    reply_markup=keyboards.get_main_menu_keyboard(is_admin=is_admin),
                    parse_mode=ParseMode.HTML
                )
            else:
                # Если нет фото, удаляем сообщение и отправляем новое с фото
                await query.delete_message()
                with open(image_path, 'rb') as photo:
                    await context.bot.send_photo(
                        chat_id=query.message.chat_id,
                        photo=photo,
                        caption=messages.MAIN_MENU_MESSAGE,
                        reply_markup=keyboards.get_main_menu_keyboard(is_admin=is_admin),
                        parse_mode=ParseMode.HTML
                    )
        except FileNotFoundError:
            # Если картинка не найдена, редактируем текст
            await query.edit_message_text(
                text=messages.MAIN_MENU_MESSAGE,
                reply_markup=keyboards.get_main_menu_keyboard(is_admin=is_admin),
                parse_mode=ParseMode.HTML
            )
        except Exception as e:
            logger.error(f"Ошибка при показе меню с фото: {e}")
            # Fallback на текстовое меню
            await query.edit_message_text(
                text=messages.MAIN_MENU_MESSAGE,
                reply_markup=keyboards.get_main_menu_keyboard(is_admin=is_admin),
                parse_mode=ParseMode.HTML
            )
    
    async def show_promotions(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать акции и бонусы"""
        query = update.callback_query
        
        await query.answer()
        await query.edit_message_text(
            text=messages.PROMOTIONS_MESSAGE,
            reply_markup=keyboards.get_promotions_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def show_bonus(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать информацию о бонусах"""
        query = update.callback_query
        
        await query.answer()
        await query.edit_message_text(
            text=messages.BONUS_MESSAGE,
            reply_markup=keyboards.get_bonus_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def show_actions(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать акции месяца"""
        query = update.callback_query
        
        await query.answer()
        await query.edit_message_text(
            text=messages.ACTIONS_MONTH,
            reply_markup=keyboards.get_back_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def show_application(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать форму подачи заявки"""
        query = update.callback_query
        
        await query.answer()
        await query.edit_message_text(
            text=messages.APPLICATION_MESSAGE,
            reply_markup=keyboards.get_application_buttons_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def show_payment(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать меню оплаты"""
        query = update.callback_query
        
        await query.answer()
        await query.edit_message_text(
            text=messages.PAYMENT_MESSAGE,
            reply_markup=keyboards.get_payment_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def show_referral_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать меню реферальной программы"""
        query = update.callback_query if update.callback_query else None
        message = update.message if update.message else None
        
        self.db = Database()
        
        if query:
            await query.answer()
            chat_id = query.from_user.id
            await context.bot.send_message(
                chat_id=chat_id,
                text=messages.REFERRAL_PROGRAM_MESSAGE,
                reply_markup=keyboards.get_referral_menu_keyboard(),
                parse_mode=ParseMode.HTML
            )
            # Удаляем предыдущее сообщение
            try:
                await query.message.delete()
            except:
                pass
        elif message:
            await message.reply_text(
                text=messages.REFERRAL_PROGRAM_MESSAGE,
                reply_markup=keyboards.get_referral_menu_keyboard(),
                parse_mode=ParseMode.HTML
            )
    
    async def show_my_referrals(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать моих рефералов"""
        query = update.callback_query
        user_id = query.from_user.id
        self.db = Database()
        
        referrals = self.db.get_user_referrals(user_id)
        referrals_text = messages.format_referrals_list(referrals)
        
        text = messages.MY_REFERRALS_MESSAGE.format(
            referrals_list=referrals_text,
            total_count=len(referrals)
        )
        
        await query.answer()
        await query.edit_message_text(
            text=text,
            reply_markup=keyboards.get_referral_menu_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def show_balance(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать баланс пользователя"""
        user_id = update.effective_user.id
        self.db = Database()
        
        user = self.db.get_user(user_id)
        if not user:
            await update.message.reply_text("❌ Пользователь не найден")
            return
        
        balance_text = f"""💰 <b>Ваш баланс</b>

Текущий баланс: <b>{user.balance:.2f} RUB</b>

📊 <b>Статистика:</b>
• Рефералов приглашено: {user.referral_count}
• Заработано на рефералах: {user.referral_bonus_earned:.2f} RUB
• Первый бонус использован: {'✅ Да' if user.first_deposit_bonus_used else '❌ Нет'}"""
        
        await update.message.reply_text(
            balance_text,
            parse_mode=ParseMode.HTML,
            reply_markup=keyboards.get_referral_menu_keyboard()
        )
    
    async def show_referral_earnings(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать заработки от рефералов"""
        query = update.callback_query
        user_id = query.from_user.id
        self.db = Database()
        
        user = self.db.get_user(user_id)
        
        text = messages.REFERRAL_EARNINGS_MESSAGE.format(
            earnings=user.referral_bonus_earned,
            bonus_sum=user.referral_bonus_earned,
            commission_sum=0,
            balance=user.balance
        )
        
        await query.answer()
        await query.edit_message_text(
            text=text,
            reply_markup=keyboards.get_referral_menu_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def show_my_referral_link(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать мою реферальную ссылку"""
        query = update.callback_query
        user_id = query.from_user.id
        self.db = Database()
        
        user = self.db.get_user(user_id)
        bot_username = (await context.bot.get_me()).username
        
        link = f"https://t.me/{bot_username}?start={user.referral_code}"
        
        text = messages.MY_REFERRAL_LINK.format(
            code=user.referral_code,
            link=f"<code>{link}</code>"
        )
        
        await query.answer()
        await query.edit_message_text(
            text=text,
            reply_markup=keyboards.get_referral_menu_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def show_referral_conditions(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать условия реферальной программы"""
        query = update.callback_query
        
        await query.answer()
        await query.edit_message_text(
            text=messages.REFERRAL_CONDITIONS,
            reply_markup=keyboards.get_referral_menu_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def handle_referral_activation(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработать активацию реферального кода"""
        query = update.callback_query
        
        await query.answer()
        await query.edit_message_text(
            text=messages.ACTIVATION_REQUEST,
            reply_markup=keyboards.get_back_keyboard(),
            parse_mode=ParseMode.HTML
        )
        context.user_data['waiting_for_referral_code'] = True
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик текстовых сообщений"""
        message = update.message
        text = message.text
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name
        self.db = Database()
        
        # Импортируем конфиг для проверки админа
        from config import ADMIN_ID
        is_admin = (user_id == ADMIN_ID)
        
        # Если ожидаем реферальный код
        if context.user_data.get('waiting_for_referral_code'):
            referrer = self.db.get_user_by_referral_code(text)
            user = self.db.get_user(user_id)
            
            if referrer and user.referrer_id is None:
                self.db.process_referral(user_id, referrer.user_id)
                await message.reply_text(
                    f"✅ <b>Вы успешно активировали реферальный код!</b>\n\n"
                    f"💰 Вы получили бонус <b>50 RUB</b> от {referrer.first_name}!\n\n"
                    f"📈 После первого пополнения баланса вы оба получите дополнительные бонусы.",
                    reply_markup=keyboards.get_main_menu_keyboard(is_admin=is_admin),
                    parse_mode=ParseMode.HTML
                )
            else:
                await message.reply_text(
                    "❌ <b>Неверный код</b> или вы уже активировали реферальную ссылку",
                    reply_markup=keyboards.get_main_menu_keyboard(is_admin=is_admin),
                    parse_mode=ParseMode.HTML
                )
            
            context.user_data['waiting_for_referral_code'] = False
        
        # Если ожидаем сообщение для менеджера
        elif context.user_data.get('waiting_for_manager_message'):
            # Здесь можно отправить сообщение менеджеру
            await message.reply_text(
                "✅ <b>Ваше сообщение отправлено менеджеру.</b>\n\n"
                "📞 Менеджер ответит вам в ближайшее время.",
                reply_markup=keyboards.get_main_menu_keyboard(is_admin=is_admin),
                parse_mode=ParseMode.HTML
            )
            context.user_data['waiting_for_manager_message'] = False
        
        # Если админ ожидает ввод значения для поля
        elif context.user_data.get('waiting_for_admin_field_value'):
            await self.handle_admin_field_value(update, context)
        
        # Если админ ввел значение для редактирования (старый флаг)
        elif context.user_data.get('editing_field'):
            await self.handle_admin_edit_value(update, context)
        
        # Если админ вводит поиск
        elif context.user_data.get('waiting_for_admin_search'):
            await self.handle_admin_search(update, context)
        
        else:
            await message.reply_text(
                "👋 Выберите действие из меню",
                reply_markup=keyboards.get_main_menu_keyboard(is_admin=is_admin),
                parse_mode=ParseMode.HTML
            )
    
    # ===== АДМИН-ПАНЕЛЬ =====
    
    async def show_admin_panel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать админ-панель (только для админов)"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        # Импортируем конфиг для проверки админа
        from config import ADMIN_ID
        
        # Проверяем, является ли пользователь админом
        if user_id != ADMIN_ID:
            await query.answer("❌ Доступ запрещен", show_alert=True)
            return
        
        await query.answer()
        await query.edit_message_text(
            text=messages.ADMIN_PANEL_MESSAGE,
            reply_markup=keyboards.get_admin_panel_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def admin_search_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Начать поиск пользователя"""
        query = update.callback_query
        
        await query.answer()
        await query.edit_message_text(
            text=messages.ADMIN_SEARCH_PROMPT,
            reply_markup=keyboards.get_admin_panel_back_keyboard(),
            parse_mode=ParseMode.HTML
        )
        context.user_data['waiting_for_admin_search'] = True
    
    async def admin_all_users(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать список всех пользователей с пагинацией"""
        query = update.callback_query
        self.db = Database()
        
        await query.answer()
        
        users = self.db.get_all_users()
        
        # Создаём список пользователей с интерактивными кнопками
        keyboard = []
        for user in users[:20]:  # Показываем первых 20
            keyboard.append([
                InlineKeyboardButton(
                    f"{user.first_name or 'N/A'} (ID:{user.user_id}) - {user.balance}₽",
                    callback_data=f'admin_select_user_{user.user_id}'
                )
            ])
        
        keyboard.append([InlineKeyboardButton("⬅️ Назад", callback_data='admin_panel')])
        
        result = f"👥 **СПИСОК ВСЕХ ПОЛЬЗОВАТЕЛЕЙ ({len(users)} шт)**\n\n"
        result += "Выберите пользователя для управления:"
        
        await query.edit_message_text(
            text=result,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode=ParseMode.HTML
        )
    
    async def admin_stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать глобальную статистику"""
        query = update.callback_query
        self.db = Database()
        
        await query.answer()
        
        stats = self.db.get_all_users_stats()
        
        await query.edit_message_text(
            text=messages.format_admin_stats(stats),
            reply_markup=keyboards.get_admin_panel_back_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def handle_admin_search(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработать поиск пользователя"""
        if not context.user_data.get('waiting_for_admin_search'):
            return
        
        message = update.message
        query = message.text
        self.db = Database()
        
        users = self.db.search_users(query)
        
        if not users:
            await message.reply_text(
                messages.ADMIN_USER_NOT_FOUND,
                reply_markup=keyboards.get_admin_panel_back_keyboard(),
                parse_mode=ParseMode.HTML
            )
        elif len(users) == 1:
            user = users[0]
            referral_count = len(user.referrals) if user.referrals else 0
            
            await message.reply_text(
                messages.format_admin_user_info(user, referral_count),
                reply_markup=keyboards.get_user_edit_keyboard(user.user_id),
                parse_mode=ParseMode.HTML
            )
        else:
            result = messages.format_admin_search_results(users)
            await message.reply_text(
                result,
                reply_markup=keyboards.get_admin_panel_back_keyboard(),
                parse_mode=ParseMode.HTML
            )
        
        context.user_data['waiting_for_admin_search'] = False
    
    async def handle_admin_field_value(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработать введенное значение для поля пользователя"""
        message = update.message
        value = message.text
        self.db = Database()
        
        admin_user_id = update.effective_user.id
        editing_user_id = context.user_data.get('admin_editing_user_id')
        field_type = context.user_data.get('admin_editing_field')
        
        if not editing_user_id or not field_type:
            await message.reply_text(
                "❌ Ошибка: данные сеанса потеряны",
                parse_mode=ParseMode.HTML
            )
            return
        
        try:
            # Обновляем значение в зависимости от типа поля
            if field_type == 'balance':
                new_value = float(value)
                self.db.update_user_balance(editing_user_id, new_value)
                success_msg = f"✅ Баланс обновлен на {new_value} RUB"
            
            elif field_type == 'bonus':
                new_value = float(value)
                self.db.update_user_bonus(editing_user_id, new_value)
                success_msg = f"✅ Бонус обновлен на {new_value} RUB"
            
            elif field_type == 'referrals':
                new_value = int(value)
                # Прямое обновление в БД
                user = self.db.get_user(editing_user_id)
                if user:
                    user.referral_count = new_value
                    self.db.session.commit()
                success_msg = f"✅ Количество рефералов обновлено на {new_value}"
            
            elif field_type == 'club_gg_balance':
                new_value = float(value)
                user = self.db.get_user(editing_user_id)
                if user:
                    user.club_gg_balance = new_value
                    self.db.session.commit()
                success_msg = f"✅ Баланс club.gg обновлен на {new_value} RUB"
            
            elif field_type == 'club_gg_games':
                new_value = int(value)
                user = self.db.get_user(editing_user_id)
                if user:
                    user.club_gg_games = new_value
                    self.db.session.commit()
                success_msg = f"✅ Количество игр в club.gg обновлено на {new_value}"
            
            elif field_type == 'club_gg_winnings':
                new_value = float(value)
                user = self.db.get_user(editing_user_id)
                if user:
                    user.club_gg_winnings = new_value
                    self.db.session.commit()
                success_msg = f"✅ Выигрыши club.gg обновлены на {new_value} RUB"
            
            else:
                success_msg = "✅ Значение обновлено"
            
            await message.reply_text(success_msg, parse_mode=ParseMode.HTML)
            
            # Возвращаем к информации о пользователе
            user = self.db.get_user(editing_user_id)
            referral_count = self.db.get_referral_count(editing_user_id)
            user_info = messages.format_admin_user_info(user, referral_count)
            
            await message.reply_text(
                user_info,
                reply_markup=keyboards.get_user_edit_keyboard(editing_user_id),
                parse_mode=ParseMode.HTML
            )
            
        except ValueError:
            await message.reply_text(
                "❌ Ошибка: введите корректное число",
                parse_mode=ParseMode.HTML
            )
        finally:
            context.user_data.pop('waiting_for_admin_field_value', None)
            context.user_data.pop('admin_editing_field', None)
    
    async def handle_admin_status_change(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработать изменение статуса club.gg"""
        query = update.callback_query
        self.db = Database()
        
        editing_user_id = context.user_data.get('admin_editing_user_id')
        
        if not editing_user_id:
            await query.answer("❌ Ошибка: данные сеанса потеряны", show_alert=True)
            return
        
        await query.answer()
        
        # Извлекаем новый статус из callback_data
        new_status = query.data.split('_')[2]  # 'active', 'inactive', или 'banned'
        
        user = self.db.get_user(editing_user_id)
        if user:
            user.club_gg_status = new_status
            self.db.session.commit()
        
        # Формируем сообщение об успехе
        status_names = {
            'active': '🟢 Active',
            'inactive': '🔴 Inactive', 
            'banned': '⛔ Banned'
        }
        
        success_msg = f"✅ Статус club.gg обновлен на {status_names.get(new_status, new_status)}"
        
        # Возвращаем к информации о пользователе
        user = self.db.get_user(editing_user_id)
        referral_count = self.db.get_referral_count(editing_user_id)
        user_info = messages.format_admin_user_info(user, referral_count)
        
        result_text = f"{success_msg}\n\n{user_info}"
        
        await query.edit_message_text(
            text=result_text,
            reply_markup=keyboards.get_user_edit_keyboard(editing_user_id),
            parse_mode=ParseMode.HTML
        )
        
        context.user_data.pop('admin_editing_field', None)
    
    async def admin_edit_balance(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Редактировать баланс пользователя"""
        query = update.callback_query
        user_id = int(query.data.split('_')[-1])
        
        await query.answer()
        await query.edit_message_text(
            text=messages.ADMIN_EDIT_BALANCE_PROMPT,
            reply_markup=keyboards.get_admin_panel_back_keyboard(),
            parse_mode=ParseMode.HTML
        )
        context.user_data['editing_user_id'] = user_id
        context.user_data['editing_field'] = 'balance'
    
    async def admin_edit_bonus(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Редактировать бонус пользователя"""
        query = update.callback_query
        user_id = int(query.data.split('_')[-1])
        
        await query.answer()
        await query.edit_message_text(
            text=messages.ADMIN_EDIT_BONUS_PROMPT,
            reply_markup=keyboards.get_admin_panel_back_keyboard(),
            parse_mode=ParseMode.HTML
        )
        context.user_data['editing_user_id'] = user_id
        context.user_data['editing_field'] = 'bonus'
    
    async def admin_edit_referrals(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Редактировать количество рефералов"""
        query = update.callback_query
        user_id = int(query.data.split('_')[-1])
        
        await query.answer()
        await query.edit_message_text(
            text=messages.ADMIN_EDIT_REFERRALS_PROMPT,
            reply_markup=keyboards.get_admin_panel_back_keyboard(),
            parse_mode=ParseMode.HTML
        )
        context.user_data['editing_user_id'] = user_id
        context.user_data['editing_field'] = 'referrals'
    
    async def admin_reset_bonus(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Сбросить флаг первого бонуса"""
        query = update.callback_query
        user_id = int(query.data.split('_')[-1])
        self.db = Database()
        
        await query.answer()
        
        if self.db.reset_first_deposit_bonus(user_id):
            await query.edit_message_text(
                text=messages.ADMIN_ACTION_SUCCESS,
                reply_markup=keyboards.get_admin_panel_back_keyboard(),
                parse_mode=ParseMode.HTML
            )
        else:
            await query.edit_message_text(
                text=messages.ADMIN_ACTION_ERROR,
                reply_markup=keyboards.get_admin_panel_back_keyboard(),
                parse_mode=ParseMode.HTML
            )
    
    async def handle_admin_edit_value(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработать ввод нового значения при редактировании"""
        if not context.user_data.get('editing_field'):
            return
        
        message = update.message
        text = message.text
        user_id = context.user_data.get('editing_user_id')
        field = context.user_data.get('editing_field')
        self.db = Database()
        
        try:
            value = int(text)
            
            if field == 'balance':
                success = self.db.update_user_balance(user_id, value)
            elif field == 'bonus':
                success = self.db.update_user_referral_bonus(user_id, value)
            elif field == 'referrals':
                success = self.db.update_user_referral_count(user_id, value)
            else:
                success = False
            
            if success:
                await message.reply_text(
                    messages.ADMIN_ACTION_SUCCESS,
                    reply_markup=keyboards.get_admin_panel_back_keyboard(),
                    parse_mode=ParseMode.HTML
                )
            else:
                await message.reply_text(
                    messages.ADMIN_ACTION_ERROR,
                    reply_markup=keyboards.get_admin_panel_back_keyboard(),
                    parse_mode=ParseMode.HTML
                )
        
        except ValueError:
            await message.reply_text(
                "❌ Пожалуйста, введите число",
                reply_markup=keyboards.get_admin_panel_back_keyboard(),
                parse_mode=ParseMode.HTML
            )
        
        context.user_data['editing_field'] = None
        context.user_data['editing_user_id'] = None
    
    # ===== ЛИЧНЫЙ КАБИНЕТ =====
    
    async def show_personal_cabinet(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать личный кабинет"""
        query = update.callback_query
        user_id = update.effective_user.id
        self.db = Database()
        
        await query.answer()
        await query.edit_message_text(
            text=messages.PERSONAL_CABINET_MESSAGE,
            reply_markup=keyboards.get_personal_cabinet_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def show_my_profile(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать профиль пользователя с данными club.gg"""
        query = update.callback_query
        user_id = update.effective_user.id
        self.db = Database()
        
        user = self.db.get_user(user_id)
        if not user:
            await query.answer("Ошибка: пользователь не найден", show_alert=True)
            return
        
        user_lang = context.user_data.get('language', user.language) if user else 'ru'
        
        # Получаем данные club.gg
        club_gg_data = self.db.get_club_gg_data(user_id)
        
        # Формируем сообщение профиля с данными club.gg
        profile_text = f"""👤 {'МОЙ ПРОФИЛЬ' if user_lang == 'ru' else 'MY PROFILE'}

👤 **{'Ваше имя:' if user_lang == 'ru' else 'Your name:'}** {user.first_name}
🆔 **ID:** {user.user_id}
👤 **{'Ник:' if user_lang == 'ru' else 'Nickname:'}** {user.username if user.username else 'N/A'}

💰 **{'Баланс:' if user_lang == 'ru' else 'Balance:'}** {user.balance} RUB
🎁 **{'Бонусы:' if user_lang == 'ru' else 'Bonuses:'}** {user.bonus} RUB
👥 **{'Ваши рефералы:' if user_lang == 'ru' else 'Your referrals:'}** {user.referral_count}
🔗 **{'Реф-код:' if user_lang == 'ru' else 'Ref code:'}** {user.referral_code}

🏦 **{'КЛУБ.ГГ АККАУНТ:' if user_lang == 'ru' else 'CLUB.GG ACCOUNT:'}**
💵 **{'Финансы клуба:' if user_lang == 'ru' else 'Club balance:'}** {club_gg_data.get('balance', 0)} RUB
📊 **{'Статус:' if user_lang == 'ru' else 'Status:'}** {club_gg_data.get('status', 'inactive')}
🎮 **{'Игры сыграно:' if user_lang == 'ru' else 'Games played:'}** {club_gg_data.get('games', 0)}
🏆 **{'Выигрыши:' if user_lang == 'ru' else 'Winnings:'}** {club_gg_data.get('winnings', 0)} RUB

📈 **{'Статистика:' if user_lang == 'ru' else 'Statistics:'}**
• {'Присоединились:' if user_lang == 'ru' else 'Joined:'} {user.created_at.strftime('%d.%m.%Y') if user.created_at else 'N/A'}
• {'Статус:' if user_lang == 'ru' else 'Status:'} {'🟢 Активный' if user.balance > 0 or user.bonus > 0 else '⚫ Неактивный' if user_lang == 'ru' else '🟢 Active' if user.balance > 0 or user.bonus > 0 else '⚫ Inactive'}
"""
        
        await query.answer()
        await query.edit_message_text(
            text=profile_text,
            reply_markup=keyboards.get_personal_cabinet_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def show_cabinet_history(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать историю операций"""
        query = update.callback_query
        
        await query.answer()
        await query.edit_message_text(
            text=messages.CABINET_HISTORY_MESSAGE,
            reply_markup=keyboards.get_personal_cabinet_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def show_cabinet_settings(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать настройки"""
        query = update.callback_query
        
        await query.answer()
        await query.edit_message_text(
            text=messages.CABINET_SETTINGS_MESSAGE,
            reply_markup=keyboards.get_personal_cabinet_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def admin_select_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать информацию о выбранном пользователе и варианты редактирования"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        # Импортируем конфиг для проверки админа
        from config import ADMIN_ID
        
        # Проверяем, является ли пользователь админом
        if user_id != ADMIN_ID:
            await query.answer("❌ Доступ запрещен", show_alert=True)
            return
        
        await query.answer()
        
        # Извлекаем ID пользователя из callback_data
        # admin_select_user_123 -> selected_user_id = 123
        parts = query.data.split('_')
        if len(parts) >= 4:
            try:
                selected_user_id = int(parts[-1])  # Берем последний элемент
            except (ValueError, IndexError):
                await query.edit_message_text(
                    text="❌ Ошибка: неверный формат ID пользователя",
                    parse_mode=ParseMode.HTML
                )
                return
        else:
            await query.edit_message_text(
                text="❌ Ошибка: ID пользователя не найден",
                parse_mode=ParseMode.HTML
            )
            return
        
        self.db = Database()
        user = self.db.get_user(selected_user_id)
        
        if not user:
            await query.edit_message_text(
                text=messages.ADMIN_USER_NOT_FOUND,
                reply_markup=keyboards.get_admin_panel_back_keyboard(),
                parse_mode=ParseMode.HTML
            )
            return
        
        # Формируем информацию о пользователе
        referral_count = self.db.get_referral_count(selected_user_id)
        user_info = messages.format_admin_user_info(user, referral_count)
        
        # Сохраняем ID выбранного пользователя для редактирования
        context.user_data['admin_editing_user_id'] = selected_user_id
        
        await query.edit_message_text(
            text=user_info,
            reply_markup=keyboards.get_user_edit_keyboard(selected_user_id),
            parse_mode=ParseMode.HTML
        )
    
    async def admin_edit_field(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Начать редактирование поля пользователя"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        # Импортируем конфиг для проверки админа
        from config import ADMIN_ID
        
        # Проверяем, является ли пользователь админом
        if user_id != ADMIN_ID:
            await query.answer("❌ Доступ запрещен", show_alert=True)
            return
        
        await query.answer()
        
        # Извлекаем тип поля из callback_data
        # admin_edit_balance_123 -> field_type = 'balance'
        # admin_edit_club_gg_balance_123 -> field_type = 'club_gg_balance'
        parts = query.data.split('_')
        if len(parts) >= 3:
            # Берем все части после 'admin_edit' и до последней (которая user_id)
            field_type = '_'.join(parts[2:-1])
        else:
            field_type = 'unknown'
        
        # Сохраняем тип поля для обработчика текста
        context.user_data['admin_editing_field'] = field_type
        
        # Показываем подсказку
        prompt_messages = {
            'balance': '💰 Введите новый баланс (число):',
            'bonus': '🎁 Введите новый размер бонуса (число):',
            'referrals': '👥 Введите количество рефералов (число):',
            'language': '🌍 Выберите язык:',
            'club_gg_balance': '💵 Введите баланс club.gg (число):',
            'club_gg_status': '📊 Выберите статус club.gg:',
            'club_gg_games': '🎮 Введите количество игр (число):',
            'club_gg_winnings': '🏆 Введите выигрыши (число):'
        }
        
        if field_type == 'language':
            await query.edit_message_text(
                text=prompt_messages.get(field_type, 'Выберите значение:'),
                reply_markup=keyboards.get_language_selection_keyboard(),
                parse_mode=ParseMode.HTML
            )
        elif field_type == 'club_gg_status':
            keyboard = [
                [InlineKeyboardButton('🟢 Active', callback_data='admin_status_active'),
                 InlineKeyboardButton('🔴 Inactive', callback_data='admin_status_inactive')],
                [InlineKeyboardButton('⛔ Banned', callback_data='admin_status_banned')],
                [InlineKeyboardButton('❌ Отмена', callback_data='admin_panel')]
            ]
            await query.edit_message_text(
                text=prompt_messages.get(field_type, 'Выберите значение:'),
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode=ParseMode.HTML
            )
        else:
            # Для числовых полей показываем подсказку
            await query.edit_message_text(
                text=prompt_messages.get(field_type, 'Введите значение:'),
                reply_markup=keyboards.get_admin_panel_back_keyboard(),
                parse_mode=ParseMode.HTML
            )
            context.user_data['waiting_for_admin_field_value'] = True
    
    # ===== МНОГОЯЗЫЧНОСТЬ =====
    
    async def select_language(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать выбор языка"""
        query = update.callback_query
        
        await query.answer()
        await query.edit_message_text(
            text=languages.get_text(context.user_data.get('language', 'ru'), 'language_select'),
            reply_markup=keyboards.get_language_selection_keyboard(),
            parse_mode=ParseMode.HTML
        )
    
    async def change_language(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Изменить язык пользователя"""
        query = update.callback_query
        user_id = update.effective_user.id
        self.db = Database()
        
        # Извлекаем язык из callback_data (lang_ru или lang_en)
        new_lang = query.data.split('_')[1]
        
        # Проверяем, находимся ли мы в режиме редактирования админом
        if context.user_data.get('admin_editing_field') == 'language':
            # Режим редактирования админом
            admin_editing_user_id = context.user_data.get('admin_editing_user_id')
            if admin_editing_user_id:
                self.db.set_user_language(admin_editing_user_id, new_lang)
                
                # Показываем успех
                await query.answer(f"✅ Язык обновлен на {'Русский' if new_lang == 'ru' else 'English'}")
                
                # Возвращаем к редактированию пользователя
                user = self.db.get_user(admin_editing_user_id)
                referral_count = self.db.get_referral_count(admin_editing_user_id)
                user_info = messages.format_admin_user_info(user, referral_count)
                
                context.user_data.pop('admin_editing_field', None)
                
                await query.edit_message_text(
                    text=user_info,
                    reply_markup=keyboards.get_user_edit_keyboard(admin_editing_user_id),
                    parse_mode=ParseMode.HTML
                )
            return
        
        # Обычное изменение языка пользователем
        # Сохраняем язык в БД
        self.db.set_user_language(user_id, new_lang)
        context.user_data['language'] = new_lang
        
        await query.answer(f"✅ Язык изменен на {'Русский' if new_lang == 'ru' else 'English'}")
        
        # Показываем главное меню с новым языком
        from config import ADMIN_ID
        is_admin = (user_id == ADMIN_ID)
        
        await query.edit_message_text(
            text=languages.get_text(new_lang, 'main_menu'),
            reply_markup=keyboards.get_main_menu_keyboard(is_admin=is_admin, user_lang=new_lang),
            parse_mode=ParseMode.HTML
        )
    
    # ===== ИНТЕГРАЦИЯ CLUB.GG =====
    
    async def sync_club_gg_data(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Синхронизировать данные с club.gg (вспомогательный метод)"""
        user_id = update.effective_user.id
        self.db = Database()
        
        # Здесь можно добавить реальное подключение к API club.gg
        # На данный момент это заглушка с тестовыми данными
        test_data = {
            'balance': 500.50,
            'status': 'active',
            'games': 25,
            'winnings': 1250.00,
            'account_id': f'gg_{user_id}'
        }
        
        self.db.update_club_gg_data(
            user_id,
            balance=test_data['balance'],
            status=test_data['status'],
            games=test_data['games'],
            winnings=test_data['winnings'],
            account_id=test_data['account_id']
        )
        
        return test_data
