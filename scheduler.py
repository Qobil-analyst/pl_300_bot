import asyncio
from bot_instance import bot, dp
import database
from handlers import send_next_question, TestState
from questions_loader import get_daily_questions
import logging

    for user_id in users:
        try:
            questions = get_daily_questions(user_id, 10)
            if not questions:
                await bot.send_message(user_id, "✅ Bugun siz uchun yangi savollar qolmadi (hammasini yechib bo'ldingiz yoki baza tugadi). Yana kutamiz!")
                continue

            database.add_to_history(user_id, [q.get('id') for q in questions])

            state = dp.fsm.resolve_context(bot=bot, chat_id=user_id, user_id=user_id)
            await state.update_data(questions=questions, current_idx=0, correct_answers=0)
            await state.set_state(TestState.testing)
            await bot.send_message(user_id, f"📝 KUNLIK TEST BOSHLANDI!\nBugungi mavjud yangi savollar soni: {len(questions)} ta.")
            await send_next_question(user_id, state, bot)
        except Exception as e:
            logging.error(f"Failed to send test to {user_id}: {e}")
