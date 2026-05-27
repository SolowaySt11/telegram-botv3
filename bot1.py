from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = "8618379555:AAGdkn7-8vps8m_b21rZQnd8peif2wM29a4"

# Цены
prices = {
    "Олово 50г": 514,
    "Олово 100г": 923,
    "Олово 200г": 1627,
    "Гипс 1кг": 711,
    "Гипс 5кг": 2958,
    "Силикон 0.5кг": 708,
    "Силикон 1кг": 2660,
    "Воск ювелирный 88*37*9.5": 492,
    "Воск ювелирный 88*88*37": 984,
    "Воск литьевой 500 г": 723,
    "Воск литьевой 1 кг": 1261,
    "Вазелин 1 шт": 193,
    "Вазелин 2 шт": 386,
    "Паста гои 1 шт": 159,
    "Паста гои 2 шт": 318,
    "Наждачка 1 шт": 114,
    "Наждачка 2 шт": 228,
    "Патина 20 мл": 255,
    "Патина 50 мл": 509,
    "Патина 100 мл": 839
}

categories = {
    "🔥 Металлы": ["Олово 50г", "Олово 100г", "Олово 200г"],
    "🪨 Гипс": ["Гипс 1кг", "Гипс 5кг"],
    "🕯️ Воски": ["Воск ювелирный 88*37*9.5", "Воск ювелирный 88*88*37", "Воск литьевой 500 г", "Воск литьевой 1 кг"],
    "🧴 Химия": ["Силикон 0.5кг", "Силикон 1кг", "Вазелин 1 шт", "Вазелин 2 шт", "Паста гои 1 шт", "Паста гои 2 шт", "Наждачка 1 шт", "Наждачка 2 шт", "Патина 20 мл", "Патина 50 мл", "Патина 100 мл"]
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton(cat, callback_data=f"cat_{cat}")] for cat in categories.keys()]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
    "🏭 *Литейный калькулятор*\n\n"
    "Здравствуй! Я помогаю считать расходники для мастерской.\n\n"
    "📌 *Команды:*\n"
    "/start — начать заказ\n"
    "/list — весь каталог\n"
    "/cart — корзина\n"
    "/total — сумма\n\n"
    "👇 *Выбери категорию:*",
    reply_markup=reply_markup,
    parse_mode="Markdown"
)

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data.startswith("cat_"):
        cat_name = data[4:]
        items = categories[cat_name]
        keyboard = [[InlineKeyboardButton(item, callback_data=f"add_{item}")] for item in items]
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="back")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(f"Товары в категории {cat_name}:", reply_markup=reply_markup)

    elif data.startswith("add_"):
        item_name = data[4:]
        price = prices.get(item_name)
        if price:
            context.user_data.setdefault("cart", []).append((item_name, price))
            # Сообщение об успехе
            await query.edit_message_text(f"✅ {item_name} = {price} руб добавлен в корзину")
            # Снова показываем меню категорий
            keyboard = [[InlineKeyboardButton(cat, callback_data=f"cat_{cat}")] for cat in categories.keys()]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.effective_chat.send_message("📋 Выбери категорию для следующего товара:", reply_markup=reply_markup)
        else:
            await query.edit_message_text("❌ Товар не найден")

    elif data == "back":
        # Возврат к меню категорий
        keyboard = [[InlineKeyboardButton(cat, callback_data=f"cat_{cat}")] for cat in categories.keys()]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text("Выбери категорию:", reply_markup=reply_markup)

async def show_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = "📋 Доступные товары:\n"
    for item in sorted(prices.keys()):
        msg += f"  • {item} — {prices[item]} ₽\n"
    await update.message.reply_text(msg)

async def show_cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cart = context.user_data.get("cart", [])
    if not cart:
        await update.message.reply_text("🧺 Корзина пуста")
        return
    msg = "🧾 Твоя корзина:\n"
    total = 0
    for name, price in cart:
        msg += f"  • {name} — {price} ₽\n"
        total += price
    msg += f"\n💰 Сумма: {total} ₽"
    await update.message.reply_text(msg)

async def total(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cart = context.user_data.get("cart", [])
    if not cart:
        await update.message.reply_text("🧺 Корзина пуста")
        return
    total_sum = sum(price for _, price in cart)
    await update.message.reply_text(f"💰 Общая сумма: {total_sum} ₽")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("list", show_list))
    app.add_handler(CommandHandler("cart", show_cart))
    app.add_handler(CommandHandler("total", total))
    app.add_handler(CallbackQueryHandler(button_callback))
    
    print("Бот-калькулятор запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()