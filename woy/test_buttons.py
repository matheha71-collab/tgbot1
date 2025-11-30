#!/usr/bin/env python3
"""
Тест корректности всех кнопок бота
Проверяет:
1. Наличие всех callback_data в обработчиках
2. Наличие соответствующих методов в handlers.py
3. Соответствие callback_data между keyboards и обработчиками
"""

import re
import sys

def extract_callback_data(file_path):
    """Извлечь все callback_data из файла"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Найти все callback_data='...'
    pattern = r"callback_data='([^']+)'"
    matches = re.findall(pattern, content)
    return set(matches)


def extract_handler_methods(file_path):
    """Извлечь названия всех методов обработчиков из handlers.py"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Найти все async def методов
    pattern = r"async def (\w+)\(self"
    matches = re.findall(pattern, content)
    return set(matches)


def extract_callback_patterns(file_path):
    """Извлечь все callback patterns из main.py"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Найти callback_handlers = [...]
    pattern = r"\('\^([^$]+?)(?:\$|')"
    matches = re.findall(pattern, content)
    return set(matches)


def convert_pattern_to_callback(pattern):
    """Конвертировать regex pattern в callback_data"""
    # Удалить карет и доллар
    pattern = pattern.replace('^', '').replace('$', '')
    return pattern


def main():
    print("=" * 60)
    print("🔍 ПРОВЕРКА КОРРЕКТНОСТИ ВСЕХ КНОПОК БОТА")
    print("=" * 60)
    
    # Извлекаем данные
    callbacks_from_keyboards = extract_callback_data('keyboards.py')
    handler_methods = extract_handler_methods('handlers.py')
    callback_patterns = extract_callback_patterns('main.py')
    
    print("\n📌 CALLBACK_DATA ИЗ KEYBOARDS.PY:")
    for cb in sorted(callbacks_from_keyboards):
        print(f"  ✓ {cb}")
    
    print(f"\n📌 МЕТОДЫ В HANDLERS.PY ({len(handler_methods)}):")
    for method in sorted(handler_methods):
        if not method.startswith('_'):
            print(f"  ✓ {method}")
    
    print(f"\n📌 CALLBACK PATTERNS В MAIN.PY ({len(callback_patterns)}):")
    for pattern in sorted(callback_patterns):
        print(f"  ✓ {pattern}")
    
    # Проверка 1: Все callback_data из keyboards должны быть обработаны
    print("\n" + "=" * 60)
    print("✅ ПРОВЕРКА 1: ОБРАБОТКА ВСЕХ CALLBACK_DATA")
    print("=" * 60)
    
    errors_1 = []
    for cb in sorted(callbacks_from_keyboards):
        # Преобразуем callback_data в pattern для проверки
        if cb in ['add_button', 'lang_en', 'lang_ru']:
            # Эти кнопки используют regex patterns или не используются в callbacks
            continue
        
        # Для admin_* ищем точное совпадение или с подстановкой
        found = False
        for p in callback_patterns:
            if cb == p or (cb.startswith('admin_') and p.startswith(cb)):
                found = True
                break
        
        if not found:
            errors_1.append(f"❌ {cb} - НЕ НАЙДЕН В MAIN.PY")
    
    if errors_1:
        for error in errors_1:
            print(error)
    else:
        print("✅ ВСЕ CALLBACK_DATA ЗАРЕГИСТРИРОВАНЫ В MAIN.PY")
    
    # Проверка 2: Все patterns должны иметь обработчики
    print("\n" + "=" * 60)
    print("✅ ПРОВЕРКА 2: НАЛИЧИЕ ОБРАБОТЧИКОВ")
    print("=" * 60)
    
    errors_2 = []
    pattern_mapping = {
        'actions_conditions': 'show_actions',
        'activate_referral_code': 'handle_referral_activation',
        'admin_panel': 'show_admin_panel',
        'back_to_main': 'show_main_menu',
        'bonus': 'show_bonus',
        'cabinet_history': 'show_cabinet_history',
        'cabinet_settings': 'show_cabinet_settings',
        'lang_(ru|en)': 'change_language',
        'my_profile': 'show_my_profile',
        'my_referral_link': 'show_my_referral_link',
        'my_referrals': 'show_my_referrals',
        'payment': 'show_payment',
        'personal_cabinet': 'show_personal_cabinet',
        'promo_conditions': 'show_actions',
        'promotions': 'show_promotions',
        'referral_conditions': 'show_referral_conditions',
        'referral_earnings': 'show_referral_earnings',
        'referral_menu': 'show_referral_menu',
        'select_language': 'select_language',
        'submit_application': 'show_application',
        'admin_search_user': 'admin_search_user',
        'admin_all_users': 'admin_all_users',
        'admin_stats': 'admin_stats',
        'admin_edit_': 'admin_edit_field',
        'admin_select_user_': 'admin_select_user',
        'admin_status_': 'handle_admin_status_change',
    }
    
    for pattern in sorted(callback_patterns):
        expected_method = pattern_mapping.get(pattern, pattern)
        if expected_method not in handler_methods:
            errors_2.append(f"❌ {pattern} -> {expected_method} - НЕТ ОБРАБОТЧИКА")
    
    if errors_2:
        for error in errors_2:
            print(error)
    else:
        print("✅ ВСЕ PATTERNS ИМЕЮТ ОБРАБОТЧИКИ")
    
    # Проверка 3: Согласованность между keyboards и обработчиками
    print("\n" + "=" * 60)
    print("✅ ПРОВЕРКА 3: КНОПКИ И ОБРАБОТЧИКИ")
    print("=" * 60)
    
    # Маппирование callback_data на методы
    callback_to_method = {
        'back_to_main': 'show_main_menu',
        'promotions': 'show_promotions',
        'promo_conditions': 'show_actions',
        'submit_application': 'show_application',
        'payment': 'show_payment',
        'referral_menu': 'show_referral_menu',
        'my_referrals': 'show_my_referrals',
        'referral_earnings': 'show_referral_earnings',
        'my_referral_link': 'show_my_referral_link',
        'referral_conditions': 'show_referral_conditions',
        'activate_referral_code': 'handle_referral_activation',
        'bonus': 'show_bonus',
        'actions_conditions': 'show_actions',
        'admin_panel': 'show_admin_panel',
        'admin_search_user': 'admin_search_user',
        'admin_all_users': 'admin_all_users',
        'admin_stats': 'admin_stats',
        'admin_edit_balance': 'admin_edit_balance',
        'admin_edit_bonus': 'admin_edit_bonus',
        'admin_edit_referrals': 'admin_edit_referrals',
        'admin_reset_bonus': 'admin_reset_bonus',
    }
    
    errors_3 = []
    for cb, method in callback_to_method.items():
        if method not in handler_methods:
            errors_3.append(f"❌ {cb} -> {method} - МЕТОД НЕ НАЙДЕН")
    
    if errors_3:
        for error in errors_3:
            print(error)
    else:
        print("✅ ВСЕ КНОПКИ ИМЕЮТ СООТВЕТСТВУЮЩИЕ ОБРАБОТЧИКИ")
    
    # Итоговый результат
    print("\n" + "=" * 60)
    total_errors = len(errors_1) + len(errors_2) + len(errors_3)
    
    if total_errors == 0:
        print("✅ ВСЕ КНОПКИ РАБОТАЮТ КОРРЕКТНО!")
        print("=" * 60)
        return 0
    else:
        print(f"❌ НАЙДЕНО {total_errors} ОШИБОК!")
        print("=" * 60)
        return 1


if __name__ == '__main__':
    sys.exit(main())
