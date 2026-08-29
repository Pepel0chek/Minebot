import random
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime

# ===== КОНФИГ =====
TOKEN = "8858339305:AAGFVSBkMCxDs_2Xj0AhD0sDp2zNdcNygBw"
logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# ===== СОСТОЯНИЯ =====
class GameStates(StatesGroup):
    roulette_bet = State()
    duel_challenge = State()
    guess_number = State()

# ===== ХРАНИЛИЩЕ =====
stats = {}
duels = {}

# ===== ИНИЦИАЛИЗАЦИЯ =====
def init_chat(chat_id):
    if chat_id not in stats:
        stats[chat_id] = {
            "games": {
                "roulette": {"total": 0, "wins": 0},
                "cards": {"total": 0, "wins": 0},
                "darts": {"total": 0, "wins": 0},
                "casino": {"total": 0, "wins": 0},
                "guess": {"total": 0, "wins": 0},
                "duel": {"total": 0, "wins": 0}
            },
            "players": {}
        }

def init_player(chat_id, user_id, name):
    if user_id not in stats[chat_id]["players"]:
        stats[chat_id]["players"][user_id] = {
            "name": name,
            "wins": {game: 0 for game in stats[chat_id]["games"].keys()},
            "losses": {game: 0 for game in stats[chat_id]["games"].keys()}
        }

# ===== ГЛАВНОЕ МЕНЮ =====
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    
    init_chat(chat_id)
    init_player(chat_id, user_id, message.from_user.first_name)
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔫 Русская рулетка", callback_data="game_roulette")],
        [InlineKeyboardButton(text="🎲 Угадай число", callback_data="game_guess")],
        [InlineKeyboardButton(text="🃏 Карточная игра", callback_data="game_cards")],
        [InlineKeyboardButton(text="🎯 Дартс", callback_data="game_darts")],
        [InlineKeyboardButton(text="💰 Казино (чёт/нечет)", callback_data="game_casino")],
        [InlineKeyboardButton(text="⚡ Дуэль", callback_data="game_duel")],
        [InlineKeyboardButton(text="📊 Моя статистика", callback_data="my_stats")],
        [InlineKeyboardButton(text="🏆 Рейтинг чата", callback_data="rating")],
    ])
    
    await message.answer(
        f"🎮 **{message.from_user.first_name}**, добро пожаловать в игровой бот!\n"
        f"Выбери игру:",
        reply_markup=keyboard
    )

# ===== ОБРАБОТЧИК ИГР =====
@dp.callback_query()
async def handle_games(callback: types.CallbackQuery, state: FSMContext):
    chat_id = callback.message.chat.id
    user_id = callback.from_user.id
    data = callback.data
    
    init_chat(chat_id)
    init_player(chat_id, user_id, callback.from_user.first_name)
    
    # ============================================
    # 🔫 РУССКАЯ РУЛЕТКА
    # ============================================
    if data == "game_roulette":
        chamber = random.randint(1, 6)
        shot = random.randint(1, 6)
        
        stats[chat_id]["games"]["roulette"]["total"] += 1
        
        if shot == chamber:
            stats[chat_id]["games"]["roulette"]["wins"] += 1
            stats[chat_id]["players"][user_id]["wins"]["roulette"] += 1
            
            await callback.message.answer(
                f"🔫 **Русская рулетка**\n\n"
                f"💥 {callback.from_user.first_name} выстрелил...\n"
                f"💀 **БАХ!** Патрон был в барабане!\n"
                f"😵 Ты проиграл! Но не переживай, это просто игра.\n\n"
                f"🎯 Шанс был 1 к 6!"
            )
        else:
            stats[chat_id]["players"][user_id]["losses"]["roulette"] += 1
            
            await callback.message.answer(
                f"🔫 **Русская рулетка**\n\n"
                f"💨 {callback.from_user.first_name} выстрелил...\n"
                f"✨ **Клик!** Пусто! Тебе повезло!\n"
                f"🎉 Ты выжил!\n\n"
                f"🎯 Шанс был 1 к 6!"
            )
        await callback.answer()
    
    # ============================================
    # 🎲 УГАДАЙ ЧИСЛО
    # ============================================
    elif data == "game_guess":
        await state.set_state(GameStates.guess_number)
        number = random.randint(1, 10)
        await state.update_data(target_number=number, attempts=0)
        
        await callback.message.answer(
            f"🎲 **Угадай число**\n\n"
            f"Я загадал число от 1 до 10.\n"
            f"Напиши своё предположение в чат!\n"
            f"(У тебя 3 попытки)"
        )
        await callback.answer()
    
    # ============================================
    # 🃏 КАРТОЧНАЯ ИГРА
    # ============================================
    elif data == "game_cards":
        cards = ["2♠", "3♠", "4♠", "5♠", "6♠", "7♠", "8♠", "9♠", "10♠", "J♠", "Q♠", "K♠", "A♠",
                 "2♥", "3♥", "4♥", "5♥", "6♥", "7♥", "8♥", "9♥", "10♥", "J♥", "Q♥", "K♥", "A♥",
                 "2♦", "3♦", "4♦", "5♦", "6♦", "7♦", "8♦", "9♦", "10♦", "J♦", "Q♦", "K♦", "A♦",
                 "2♣", "3♣", "4♣", "5♣", "6♣", "7♣", "8♣", "9♣", "10♣", "J♣", "Q♣", "K♣", "A♣"]
        
        player_card = random.choice(cards)
        bot_card = random.choice(cards)
        
        stats[chat_id]["games"]["cards"]["total"] += 1
        
        values = {"2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9, "10": 10, "J": 11, "Q": 12, "K": 13, "A": 14}
        p_val = values[player_card[:-1]]
        b_val = values[bot_card[:-1]]
        
        if p_val > b_val:
            stats[chat_id]["games"]["cards"]["wins"] += 1
            stats[chat_id]["players"][user_id]["wins"]["cards"] += 1
            result = f"🎉 {callback.from_user.first_name} выиграл!"
        elif p_val < b_val:
            stats[chat_id]["players"][user_id]["losses"]["cards"] += 1
            result = f"😢 {callback.from_user.first_name} проиграл!"
        else:
            result = f"🤝 Ничья!"
        
        await callback.message.answer(
            f"🃏 **Карточная игра**\n\n"
            f"Ваша карта: **{player_card}**\n"
            f"Моя карта: **{bot_card}**\n\n"
            f"{result}"
        )
        await callback.answer()
    
    # ============================================
    # 🎯 ДАРТС
    # ============================================
    elif data == "game_darts":
        target = random.randint(1, 10)
        throw = random.randint(1, 10)
        
        stats[chat_id]["games"]["darts"]["total"] += 1
        
        diff = abs(target - throw)
        
        if diff == 0:
            stats[chat_id]["games"]["darts"]["wins"] += 1
            stats[chat_id]["players"][user_id]["wins"]["darts"] += 1
            result = "🎯 **ЯБЛОЧКО!** Идеальный бросок! 🏆"
        elif diff <= 2:
            result = f"🎯 Хороший бросок! Попал в {throw} (цель была {target})"
        else:
            stats[chat_id]["players"][user_id]["losses"]["darts"] += 1
            result = f"🎯 Промах! Ты попал в {throw} (цель была {target})"
        
        await callback.message.answer(
            f"🎯 **Дартс**\n\n"
            f"{result}\n"
            f"Расстояние до центра: {diff}"
        )
        await callback.answer()
    
    # ============================================
    # 💰 КАЗИНО (чёт/нечет)
    # ============================================
    elif data == "game_casino":
        number = random.randint(1, 10)
        is_even = number % 2 == 0
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="ЧЁТ", callback_data=f"casino_even_{number}")],
            [InlineKeyboardButton(text="НЕЧЁТ", callback_data=f"casino_odd_{number}")],
        ])
        
        await callback.message.answer(
            f"💰 **Казино**\n\n"
            f"Выпало число? Ставь на чёт или нечет!\n"
            f"Выигрыш x2!",
            reply_markup=keyboard
        )
        await callback.answer()
    
    elif data.startswith("casino_"):
        _, bet, number = data.split("_")
        number = int(number)
        is_even = number % 2 == 0
        player_won = (bet == "even" and is_even) or (bet == "odd" and not is_even)
        
        stats[chat_id]["games"]["casino"]["total"] += 1
        
        if player_won:
            stats[chat_id]["games"]["casino"]["wins"] += 1
            stats[chat_id]["players"][user_id]["wins"]["casino"] += 1
            result = f"🎉 Выпало **{number}** ({'ЧЁТ' if is_even else 'НЕЧЁТ'})\nВы выиграли! 🤑"
        else:
            stats[chat_id]["players"][user_id]["losses"]["casino"] += 1
            result = f"😢 Выпало **{number}** ({'ЧЁТ' if is_even else 'НЕЧЁТ'})\nВы проиграли! 💸"
        
        await callback.message.answer(f"💰 **Казино**\n\n{result}")
        await callback.answer()
    
    # ============================================
    # ⚡ ДУЭЛЬ
    # ============================================
    elif data == "game_duel":
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⚔️ Вызвать на дуэль", callback_data="duel_challenge")],
        ])
        await callback.message.answer(
            f"⚡ **Дуэль**\n\n"
            f"Выбери соперника, написав его ник в чате,\n"
            f"или нажми кнопку для вызова случайного игрока.",
            reply_markup=keyboard
        )
        await callback.answer()
    
    elif data == "duel_challenge":
        players = list(stats[chat_id]["players"].keys())
        if len(players) < 2:
            await callback.message.answer("⚠️ В чате недостаточно игроков для дуэли!")
            await callback.answer()
            return
        
        players.remove(user_id)
        target = random.choice(players)
        target_name = stats[chat_id]["players"][target]["name"]
        
        duels[chat_id] = {
            "challenger": user_id,
            "target": target,
            "active": True
        }
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Принять дуэль", callback_data="duel_accept")],
            [InlineKeyboardButton(text="❌ Отказаться", callback_data="duel_decline")],
        ])
        
        await callback.message.answer(
            f"⚡ **Дуэль!**\n\n"
            f"{callback.from_user.first_name} вызывает на дуэль {target_name}!\n"
            f"{target_name}, принимаешь вызов?",
            reply_markup=keyboard
        )
        await callback.answer()
    
    elif data == "duel_accept":
        if chat_id not in duels or not duels[chat_id]["active"]:
            await callback.message.answer("⚠️ Дуэль уже завершена или неактивна.")
            await callback.answer()
            return
        
        duel = duels[chat_id]
        if callback.from_user.id != duel["target"]:
            await callback.message.answer("⚠️ Тебя не вызывали на дуэль!")
            await callback.answer()
            return
        
        winner = random.choice([duel["challenger"], duel["target"]])
        loser = duel["challenger"] if winner == duel["target"] else duel["target"]
        
        winner_name = stats[chat_id]["players"][winner]["name"]
        loser_name = stats[chat_id]["players"][loser]["name"]
        
        stats[chat_id]["games"]["duel"]["total"] += 1
        stats[chat_id]["games"]["duel"]["wins"] += 1
        stats[chat_id]["players"][winner]["wins"]["duel"] += 1
        stats[chat_id]["players"][loser]["losses"]["duel"] += 1
        
        duel["active"] = False
        
        await callback.message.answer(
            f"⚔️ **Дуэль состоялась!**\n\n"
            f"🏆 Победитель: **{winner_name}**!\n"
            f"💔 Проигравший: {loser_name}\n\n"
            f"🎊 Поздравляем!"
        )
        await callback.answer()
    
    elif data == "duel_decline":
        if chat_id in duels and duels[chat_id]["active"]:
            duels[chat_id]["active"] = False
            await callback.message.answer(
                f"😔 {callback.from_user.first_name} отказался от дуэли."
            )
        await callback.answer()
    
    # ============================================
    # 📊 СТАТИСТИКА
    # ============================================
    elif data == "my_stats":
        player = stats[chat_id]["players"][user_id]
        total_wins = sum(player["wins"].values())
        total_losses = sum(player["losses"].values())
        
        text = f"📊 **Статистика {player['name']}**\n\n"
        text += f"🏆 Побед: {total_wins}\n"
        text += f"💔 Поражений: {total_losses}\n\n"
        text += "**По играм:**\n"
        for game in player["wins"]:
            wins = player["wins"][game]
            losses = player["losses"][game]
            if wins > 0 or losses > 0:
                emoji = {
                    "roulette": "🔫",
                    "guess": "🎲",
                    "cards": "🃏",
                    "darts": "🎯",
                    "casino": "💰",
                    "duel": "⚡"
                }.get(game, "🎮")
                text += f"{emoji} {game.capitalize()}: {wins} побед, {losses} поражений\n"
        
        await callback.message.answer(text)
        await callback.answer()
    
    # ============================================
    # 🏆 РЕЙТИНГ
    # ============================================
    elif data == "rating":
        players = stats[chat_id]["players"]
        if not players:
            await callback.message.answer("🏆 Пока нет игроков!")
            await callback.answer()
            return
        
        sorted_players = sorted(
            players.items(),
            key=lambda x: sum(x[1]["wins"].values()),
            reverse=True
        )
        
        text = "🏆 **Рейтинг игроков**\n\n"
        for i, (uid, pdata) in enumerate(sorted_players[:10], 1):
            total_wins = sum(pdata["wins"].values())
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            text += f"{medal} {pdata['name']} — {total_wins} побед\n"
        
        await callback.message.answer(text)
        await callback.answer()

# ============================================
# 🎲 ОБРАБОТКА УГАДАЙКИ (сообщения)
# ============================================
@dp.message(GameStates.guess_number)
async def process_guess(message: types.Message, state: FSMContext):
    chat_id = message.chat.id
    user_id = message.from_user.id
    
    try:
        guess = int(message.text)
        if guess < 1 or guess > 10:
            await message.answer("⚠️ Число должно быть от 1 до 10!")
            return
        
        data = await state.get_data()
        target = data["target_number"]
        attempts = data.get("attempts", 0) + 1
        
        await state.update_data(attempts=attempts)
        
        if guess == target:
            stats[chat_id]["games"]["guess"]["total"] += 1
            stats[chat_id]["games"]["guess"]["wins"] += 1
            stats[chat_id]["players"][user_id]["wins"]["guess"] += 1
            
            await message.answer(
                f"🎉 **{message.from_user.first_name} угадал число {target}!**\n"
                f"Попыток: {attempts}\n"
                f"🏆 Поздравляем!"
            )
            await state.clear()
        elif attempts >= 3:
            stats[chat_id]["players"][user_id]["losses"]["guess"] += 1
            await message.answer(
                f"😢 Попытки закончились! Загаданное число было **{target}**\n"
                f"Попробуй снова!"
            )
            await state.clear()
        elif guess < target:
            await message.answer(f"📈 {guess} — **больше!** (осталось {3 - attempts} попыток)")
        else:
            await message.answer(f"📉 {guess} — **меньше!** (осталось {3 - attempts} попыток)")
            
    except ValueError:
        await message.answer("⚠️ Введи число от 1 до 10!")

# ============================================
# ЗАПУСК
# ============================================
if __name__ == "__main__":
    print("🎮 Игровой бот запущен!")
    print("Доступные игры: Русская рулетка, Угадайка, Карты, Дартс, Казино, Дуэль")
    dp.run_polling(bot)
