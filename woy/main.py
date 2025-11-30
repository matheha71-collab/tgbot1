import logging
import sys
import time
import asyncio
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ConversationHandler
from telegram.error import Conflict, TimedOut, NetworkError
from telegram import Update
from telegram.ext import ContextTypes
from config import BOT_TOKEN, CONNECT_TIMEOUT, READ_TIMEOUT, WRITE_TIMEOUT, GET_UPDATES_TIMEOUT, REQUEST_KWARGS
from handlers import Handlers

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Подавляем лишние логи от telegram библиотеки
logging.getLogger('telegram').setLevel(logging.WARNING)
logging.getLogger('httpx').setLevel(logging.WARNING)

# Состояния для ConversationHandler
WAITING_FOR_REFERRAL_CODE = 1
WAITING_FOR_DEPOSIT = 2
WAITING_FOR_MESSAGE = 3


def main():
    """Главная функция запуска бота"""
    # Создаём приложение с увеличенными таймаутами
    application = Application.builder()\
        .token(BOT_TOKEN)\
        .connect_timeout(CONNECT_TIMEOUT)\
        .read_timeout(READ_TIMEOUT)\
        .write_timeout(WRITE_TIMEOUT)\
        .get_updates_read_timeout(GET_UPDATES_TIMEOUT)\
        .build()
    
    # Инициализируем обработчики
    handlers = Handlers()
    
    # Добавляем обработчики команд
    application.add_handler(CommandHandler("start", handlers.start))
    application.add_handler(CommandHandler("menu", handlers.show_main_menu))
    application.add_handler(CommandHandler("referral", handlers.show_referral_menu))
    application.add_handler(CommandHandler("balance", handlers.show_balance))
    
    # Callback обработчики
    callback_handlers = [
        ('^back_to_main$', handlers.show_main_menu),
        ('^promotions$', handlers.show_promotions),
        ('^promo_conditions$', handlers.show_actions),
        ('^submit_application$', handlers.show_application),
        ('^payment$', handlers.show_payment),
        ('^referral_menu$', handlers.show_referral_menu),
        ('^my_referrals$', handlers.show_my_referrals),
        ('^referral_earnings$', handlers.show_referral_earnings),
        ('^my_referral_link$', handlers.show_my_referral_link),
        ('^referral_conditions$', handlers.show_referral_conditions),
        ('^activate_referral_code$', handlers.handle_referral_activation),
        ('^bonus$', handlers.show_bonus),
        ('^actions_conditions$', handlers.show_actions),
        # Личный кабинет
        ('^personal_cabinet$', handlers.show_personal_cabinet),
        ('^my_profile$', handlers.show_my_profile),
        ('^cabinet_history$', handlers.show_cabinet_history),
        ('^cabinet_settings$', handlers.show_cabinet_settings),
        # Многоязычность
        ('^select_language$', handlers.select_language),
        ('^lang_(ru|en)$', handlers.change_language),
        # Админ-панель
        ('^admin_panel$', handlers.show_admin_panel),
        ('^admin_search_user$', handlers.admin_search_user),
        ('^admin_all_users$', handlers.admin_all_users),
        ('^admin_select_user_', handlers.admin_select_user),
        ('^admin_stats$', handlers.admin_stats),
        ('^admin_edit_', handlers.admin_edit_field),
        ('^admin_status_', handlers.handle_admin_status_change),
    ]
    
    for pattern, handler in callback_handlers:
        application.add_handler(CallbackQueryHandler(handler, pattern=pattern))
    
    # Обработчик текстовых сообщений
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handlers.handle_message))
    
    # Запуск бота
    logger.info("🤖 Бот успешно запущен!")
    try:
        application.run_polling(
            allowed_updates=['message', 'callback_query', 'my_chat_member'],
            drop_pending_updates=True
        )
    except (Conflict, TimedOut) as e:
        # Передаём исключение наружу для обработки в main блоке
        raise e


if __name__ == '__main__':
    max_retries = 5
    retry_count = 0
    last_conflict_time = None
    
    while retry_count < max_retries:
        try:
            logger.info(f"🚀 Запуск бота (попытка {retry_count + 1}/{max_retries})...")
            main()
            # Если успешно - выходим
            break
        except KeyboardInterrupt:
            logger.info("⏸️  Бот остановлен пользователем")
            sys.exit(0)
        except (Conflict, TimedOut, NetworkError, asyncio.CancelledError, RuntimeError) as e:
            retry_count += 1
            error_type = type(e).__name__
            
            if "terminated by other getUpdates" in str(e) or isinstance(e, Conflict):
                # Конфликт с другим экземпляром - нужно больше времени
                import time as time_module
                current_time = time_module.time()
                
                if last_conflict_time and current_time - last_conflict_time < 60:
                    # Конфликты идут подряд - увеличиваем задержку
                    wait_time = 45 + (30 * retry_count)
                else:
                    # Первый конфликт или давно был - стандартная задержка
                    wait_time = 35 + (15 * retry_count)
                
                last_conflict_time = current_time
                logger.warning(f"⚠️  {error_type}: Другой экземпляр бота был обнаружен. Жду {wait_time} сек...")
            else:
                logger.error(f"❌ {error_type}: {str(e)[:100]}")
                wait_time = 10 + (5 * retry_count)
            
            if retry_count < max_retries:
                logger.info(f"⏳ Попытка {retry_count + 1}/{max_retries} через {wait_time} сек...")
                time.sleep(wait_time)
            else:
                logger.error(f"❌ Не удалось запустить бота после {max_retries} попыток")
                sys.exit(1)
        except Exception as e:
            retry_count += 1
            logger.error(f"❌ Неизвестная ошибка ({type(e).__name__}): {str(e)[:100]}")
            
            if retry_count < max_retries:
                wait_time = 5 + (3 * retry_count)
                logger.info(f"⏳ Попытка {retry_count + 1}/{max_retries} через {wait_time} сек...")
                time.sleep(wait_time)
            else:
                logger.error(f"❌ Не удалось запустить бота после {max_retries} попыток")
                import traceback
                logger.error(traceback.format_exc())
                sys.exit(1)
