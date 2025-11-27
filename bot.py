import os
import asyncio
from datetime import datetime

from aiogram import Bot, Dispatcher, types, F, Router
from aiogram.filters import CommandStart, Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.state import State, StatesGroup
from dotenv import load_dotenv

from langchain.chains import RetrievalQA
from langchain_openai import ChatOpenAI
from file_vectorizer import retriever

# Load environment variables
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")

# Initialize bot, dispatcher, and router (aiogram v3 style)
bot = Bot(token=TELEGRAM_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)
router = Router()
dp.include_router(router)

os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

# Placeholder for admin chat ID
ADMIN_CHAT_ID = 123456789  # Replace with your admin's Telegram user ID
USER_STATE = {}
SILENCE_TIMEOUT = 120  # seconds
MESSAGE_THRESHOLD = 3

llm = ChatOpenAI(model_name="gpt-3.5-turbo", temperature=0, api_key=OPENAI_API_KEY)
qa_chain = RetrievalQA.from_chain_type(llm=llm, retriever=retriever)


async def ask_support_if_needed(user_id, chat_id, state: FSMContext):
    await asyncio.sleep(SILENCE_TIMEOUT)
    user_state = USER_STATE.get(user_id, {})
    if user_state.get("waiting_for_support"):
        return  # Already asked
    last_time = user_state.get("last_message_time")
    if last_time and (datetime.utcnow() - last_time).total_seconds() >= SILENCE_TIMEOUT:
        await state.set_state(SupportStates.waiting_for_confirmation)
        await bot.send_message(
            chat_id,
            "You've been quiet for a while. Do you want to connect with a customer support person? Reply 'yes' to confirm.",
        )
        USER_STATE[user_id]["waiting_for_support"] = True


async def is_support_request_llm(query: str) -> bool:
    prompt = (
        "Is the following message a request to connect with a customer support person or admin? "
        "Reply with only 'yes' or 'no'.\nMessage: '" + query + "'"
    )
    try:
        result = qa_chain.llm(prompt)
        return result.strip().lower().startswith("yes")
    except Exception:
        return False


class SupportStates(StatesGroup):
    waiting_for_confirmation = State()


@router.message(CommandStart())
@router.message(Command("help"))
async def send_welcome(message: types.Message, state: FSMContext):
    USER_STATE[message.from_user.id] = {
        "count": 0,
        "last_message_time": datetime.utcnow(),
        "waiting_for_support": False,
    }
    await message.reply("Hi! I'm a RAG bot. Ask me anything about LangChain, FAISS, or OpenAI!")
    asyncio.create_task(ask_support_if_needed(message.from_user.id, message.chat.id, state))


@router.message()
async def answer_question(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    user_state = USER_STATE.setdefault(
        user_id,
        {"count": 0, "last_message_time": datetime.utcnow(), "waiting_for_support": False},
    )
    user_state["count"] += 1
    user_state["last_message_time"] = datetime.utcnow()
    user_state["waiting_for_support"] = False

    # Use LLM to check for support intent
    if await is_support_request_llm(message.text):
        await message.reply("Do you want to connect with a customer support person? Reply 'yes' to confirm.")
        await state.set_state(SupportStates.waiting_for_confirmation)
        user_state["waiting_for_support"] = True
        user_state["count"] = 0  # reset counter
        return

    if user_state["count"] >= MESSAGE_THRESHOLD:
        await message.reply("Do you want to connect with a customer support person? Reply 'yes' to confirm.")
        await state.set_state(SupportStates.waiting_for_confirmation)
        user_state["waiting_for_support"] = True
        user_state["count"] = 0  # reset counter
        return

    asyncio.create_task(ask_support_if_needed(user_id, message.chat.id, state))

    try:
        answer = qa_chain.run(message.text)
    except Exception as e:
        answer = f"Error: {e}"

    await message.reply(answer)


@router.message(F.text.casefold() == "yes", StateFilter(SupportStates.waiting_for_confirmation))
async def confirm_support(message: types.Message, state: FSMContext):
    await message.reply("You will be connected to a customer support person. Please wait.")
    await bot.send_message(
        ADMIN_CHAT_ID,
        f"User {message.from_user.id} (@{message.from_user.username}) requests support.",
    )
    await state.clear()
    USER_STATE[message.from_user.id]["waiting_for_support"] = False
    USER_STATE[message.from_user.id]["count"] = 0


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
