import asyncio
import os
from dotenv import load_dotenv
from agents import Runner
from advisor.agent import renovaflow_advisor
from advisor.memory.session_manager import build_session

load_dotenv()
os.environ["OPENAI_AGENTS_DISABLE_TRACING"] = "true"


async def main():
    session = build_session()
    print("RenovaFlow Advisor listo. Escribe 'salir' para terminar.\n")

    while True:
        user_prompt = input("Tú: ").strip()
        if user_prompt.lower() in {"salir", "exit", "quit"}:
            break
        if not user_prompt:
            continue

        result = await Runner.run(renovaflow_advisor, user_prompt, session=session)
        print(f"\nAdvisor: {result.final_output}\n")


if __name__ == "__main__":
    asyncio.run(main())