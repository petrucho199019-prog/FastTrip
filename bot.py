import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardButton, LabeledPrice, PreCheckoutQuery, Message, ContentType
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import settings
from planner import TravelPlanner

# Logging setup
logging.basicConfig(level=logging.INFO, stream=sys.stdout)

# Initialize bot and dispatcher
bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
dp = Dispatcher()
planner = TravelPlanner(api_key=settings.OPENAI_API_KEY)

# FSM States
class TravelForm(StatesGroup):
    city = State()
    travelers = State()
    interests = State()
    payment = State()

@dp.message(CommandStart())
async def command_start_handler(message: Message, state: FSMContext) -> None:
    await state.set_state(TravelForm.city)
    await message.answer(
        "Welcome to FastTrip AI! 🌍\n\nI'll help you plan your perfect weekend trip in seconds. "
        "First, which city are you visiting?"
    )

@dp.message(TravelForm.city)
async def process_city(message: Message, state: FSMContext) -> None:
    await state.update_data(city=message.text)
    await state.set_state(TravelForm.travelers)

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="Solo", callback_data="solo"))
    builder.row(InlineKeyboardButton(text="Couple", callback_data="couple"))
    builder.row(InlineKeyboardButton(text="Family with kids", callback_data="family"))

    await message.answer(
        "Great! Who are you traveling with?",
        reply_markup=builder.as_markup()
    )

@dp.callback_query(TravelForm.travelers)
async def process_travelers(callback: types.CallbackQuery, state: FSMContext) -> None:
    await state.update_data(travelers=callback.data)
    await state.set_state(TravelForm.interests)
    await callback.message.answer(
        "What are you interested in? (e.g., architecture, food, secret bars, instagrammable spots)"
    )
    await callback.answer()

@dp.message(TravelForm.interests)
async def process_interests(message: Message, state: FSMContext) -> None:
    await state.update_data(interests=message.text)
    user_data = await state.get_data()

    # Summary of the request
    summary = (
        f"📍 City: {user_data['city']}\n"
        f"👥 Travelers: {user_data['travelers']}\n"
        f"✨ Interests: {user_data['interests']}\n\n"
        "To generate your personalized 2-day itinerary, please pay $15."
    )

    await message.answer(summary)

    # Send Invoice
    if settings.PAYMENT_PROVIDER_TOKEN:
        await message.answer_invoice(
            title="FastTrip AI Itinerary",
            description=f"2-day personalized plan for {user_data['city']}",
            payload="trip_itinerary_payload",
            provider_token=settings.PAYMENT_PROVIDER_TOKEN,
            currency="USD",
            prices=[LabeledPrice(label="Itinerary", amount=1500)], # $15.00
            start_parameter="fasttrip_itinerary"
        )
    else:
        # Fallback for demo if no token provided
        builder = InlineKeyboardBuilder()
        builder.row(InlineKeyboardButton(text="Pay $15 (Demo Mode)", callback_data="pay_demo"))
        await message.answer(
            "Payment provider not configured. Using demo mode:",
            reply_markup=builder.as_markup()
        )

# Pre-checkout query handler (required for payments)
@dp.pre_checkout_query()
async def pre_checkout_handler(pre_checkout_query: PreCheckoutQuery):
    await bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)

# Successful payment handler
@dp.message(F.content_type == ContentType.SUCCESSFUL_PAYMENT)
async def successful_payment_handler(message: Message, state: FSMContext):
    await deliver_itinerary(message, state)

@dp.callback_query(F.data == "pay_demo")
async def handle_payment_demo(callback: types.CallbackQuery, state: FSMContext) -> None:
    await callback.message.edit_text("⏳ Payment successful! Generating your itinerary...")
    await deliver_itinerary(callback.message, state)
    await callback.answer()

async def deliver_itinerary(message: Message, state: FSMContext):
    user_data = await state.get_data()

    try:
        # Async call to OpenAI
        result = await planner.generate_itinerary(
            city=user_data['city'],
            travelers=user_data['travelers'],
            interests=user_data['interests']
        )

        builder = InlineKeyboardBuilder()
        builder.row(InlineKeyboardButton(text="🗺 Open in Google Maps", url=result['maps_url']))

        await message.answer(
            f"✅ Here is your plan for {user_data['city']}:\n\n{result['itinerary']}",
            reply_markup=builder.as_markup()
        )
        await state.clear()

    except Exception as e:
        logging.error(f"Error generating itinerary: {e}")
        await message.answer("❌ Sorry, something went wrong while generating your itinerary. Please try again later.")

async def main() -> None:
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
