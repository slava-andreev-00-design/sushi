cat > main.py <<'PY'
import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

TOKEN = "8542865270:AAGp0pG8y3UJFwh_lyTr9HyjsZ8KQeoWpPY"
ADMIN_IDS = [767416845, 7223040915]
CHANNEL_ID = -1003805521664

DONATE_LINK = "https://mia-qr.bnm.md/1/m/BNM/BNM85a89d7ae20e4fa8bfd431c3f758b991"
DONATE_TEXT = (
    "💛 Донат: отправь любую сумму, сколько считаешь нужным.\n\n"
    "🔗 Ссылка на донат:\n"
    f"{DONATE_LINK}\n\n"
    "После оплаты нажми «✅ Я оплатил»."
)

bot = Bot(TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start(message: Message):
    kb = InlineKeyboardBuilder()
    kb.button(text="💛 Донат (любая сумма)", url=DONATE_LINK)
    kb.button(text="✅ Я оплатил", callback_data="paid")
    kb.adjust(1)
    await message.answer("🔒 Доступ в закрытый канал\n\n" + DONATE_TEXT, reply_markup=kb.as_markup())

@dp.callback_query(F.data == "paid")
async def paid(cb: CallbackQuery):
    user = cb.from_user
    await cb.answer("Заявка отправлена администраторам")

    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Подтвердить", callback_data=f"approve:{user.id}")
    kb.adjust(1)

    username = f"@{user.username}" if user.username else "(нет username)"
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(
                admin_id,
                "💛 Запрос на доступ (донат)\n"
                f"👤 {username}\n"
                f"🆔 {user.id}\n\n"
                "Нажми «Подтвердить», чтобы выдать одноразовую ссылку в канал.",
                reply_markup=kb.as_markup()
            )
        except Exception as e:
            print(f"Не смог отправить админу {admin_id}: {e}")

@dp.callback_query(F.data.startswith("approve:"))
async def approve(cb: CallbackQuery):
    if cb.from_user.id not in ADMIN_IDS:
        await cb.answer("Нет доступа", show_alert=True)
        return

    user_id = int(cb.data.split(":", 1)[1])

    try:
        invite = await bot.create_chat_invite_link(chat_id=CHANNEL_ID, member_limit=1)

        await bot.send_message(
            user_id,
            "✅ Спасибо за донат!\n\n"
            f"🔗 Одноразовая ссылка (на 1 вход):\n{invite.invite_link}"
        )

        await cb.message.answer(f"✅ Ссылка создана для пользователя {user_id}:\n{invite.invite_link}")
        await cb.message.edit_text(f"✅ Выдан доступ пользователю {user_id}")
        await cb.answer("Готово")

    except Exception as e:
        err_text = (
            "❌ Не удалось создать/отправить ссылку.\n\n"
            f"Ошибка: {e}\n\n"
            "Проверь:\n"
            "1) бот — админ канала\n"
            "2) у бота есть право создавать пригласительные ссылки\n"
            "3) CHANNEL_ID правильный"
        )
        try:
            await cb.message.edit_text(err_text)
        except:
            pass
        await cb.answer("Ошибка", show_alert=True)
        print(err_text)

async def main():
    print("🤖 Бот запущен")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
PY
