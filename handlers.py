from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message, PollAnswer
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
import database
from questions_loader import get_daily_questions
from bot_instance import dp

router = Router()

class TestState(StatesGroup):
    testing = State()

async def send_next_question(user_id: int, state: FSMContext, bot):
    try:
        data = await state.get_data()
        questions = data.get("questions", [])
        current_idx = data.get("current_idx", 0)

        if current_idx < len(questions):
            question = questions[current_idx]
            
            # Telegram API cheklovlari (limitlari) sababli xatoliklarni oldini olish
            q_text = f"Savol {current_idx + 1}/{len(questions)}: {question['question']}"
            if len(q_text) > 300:
                q_text = q_text[:297] + "..."
                
            opts = [opt[:97] + "..." if len(opt) > 100 else opt for opt in question['options']]
            
            exp = str(question.get("explanation", ""))
            if len(exp) > 200:
                exp = exp[:197] + "..."

            msg = await bot.send_poll(
                chat_id=user_id,
                question=q_text,
                options=opts,
                type="quiz",
                correct_option_id=int(question.get('correct_index', 0)),
                explanation=exp,
                is_anonymous=False
            )
            await state.update_data(current_idx=current_idx + 1)
        else:
            correct = data.get("correct_answers", 0)
            await bot.send_message(user_id, f"📝 Test to'liq yakunlandi!\n\n📊 Natijangiz: {correct} / {len(questions)} ta to'g'ri javob topdingiz.")
            await state.clear()
    except Exception as e:
        import traceback
        err = getattr(e, 'message', str(e))
        await bot.send_message(user_id, f"Tizimda xatolik yuz berdi: {err}\n\nFayl qisqartmalari o'tkazilmadi yoki ma'lumot hato berilgan.")
        await state.clear()

@router.message(Command("start"))
async def cmd_start(message: Message):
    database.add_user(message.from_user.id, message.from_user.username)
    await message.answer(
        "Assalomu alaykum! Men PL-300 sertifikatiga tayyorlovchi botman.\n\n"
        "Har kuni kutilmaganda sizga testlar yuboraman. Yoki o'zingiz hozir qo'lda ishga tushirish uchun /test buyrug'ini yuboring."
    )

@router.message(Command("test"))
async def cmd_test(message: Message, state: FSMContext):
    user_id = message.from_user.id
    questions = get_daily_questions(user_id, 10)
    if not questions:
        await message.answer("Siz bazadagi barcha savollarni yechib bo'lgansiz (eski savollar takrorlanmaydi). Iltimos admin yangi savollar qo'shishini kuting!")
        return
    
    # Save newly generated questions to history so they aren't generated again tomorrow
    database.add_to_history(user_id, [q.get('id') for q in questions])

    await state.update_data(questions=questions, current_idx=0, correct_answers=0)
    await state.set_state(TestState.testing)
    await message.answer(f"Test boshlandi! Jami yangi savollar: {len(questions)} ta.")
    await send_next_question(user_id, state, message.bot)

@router.poll_answer()
async def on_poll_answer(poll_answer: PollAnswer, bot):
    try:
        user_id = poll_answer.user.id
        from bot_instance import dp
        # To'g'ri holatni (state) chat_id bilan aniqlaymiz.
        state = dp.fsm.resolve_context(bot=bot, chat_id=user_id, user_id=user_id)
        current_state = await state.get_state()
        
        if current_state == TestState.testing.state:
            data = await state.get_data()
            questions = data.get("questions", [])
            current_idx = data.get("current_idx", 1) - 1
            correct_answers = data.get("correct_answers", 0)
            
            # Hisobot
            if poll_answer.option_ids:
                chosen = poll_answer.option_ids[0]
                if chosen == int(questions[current_idx].get('correct_index', 0)):
                    correct_answers += 1
                    await state.update_data(correct_answers=correct_answers)

            # Keyingi savolni yuborish
            await send_next_question(user_id, state, bot)
    except Exception as e:
        err = getattr(e, 'message', str(e))
        await bot.send_message(poll_answer.user.id, f"Javobni orqaga yuborishda xatolik yuz berdi! \n{err}")
