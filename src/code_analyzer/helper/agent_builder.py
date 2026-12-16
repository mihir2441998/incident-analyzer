from pydantic import BaseModel
from openai import AsyncOpenAI
import os, random
from dotenv import load_dotenv
from agents import Agent, OpenAIChatCompletionsModel

load_dotenv(override=True)

def build_agent(system_prompt:str,
                tool: list,
                output_type: type[BaseModel],
                name : str = f"Default-{random.randint(1,100)}") -> Agent:
    client = AsyncOpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
    )

    model = OpenAIChatCompletionsModel(
        model=os.getenv("OPENAI_MODEL", "gpt-6-luna"),
        openai_client=client,
    )

    kwargs = {
        "name": name,
        "instructions": system_prompt,
        "model": model,
        "tools": tool
    }

    if output_type is not None:
        kwargs["output_type"] = output_type

    return Agent(**kwargs)
