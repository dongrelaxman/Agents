import os
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner
from google.adk.tools import google_search
from google.genai import types
import asyncio


print(" ADK components imported succesfully")

load_dotenv()
GEMINI_API_KEY= os.environ["GEMINI_API_KEY"]

retry_config=types.HttpRetryOptions(
    attempts=5,  # Maximum retry attempts
    exp_base=7,  # Delay multiplier
    initial_delay=1, # Initial delay before first retry (in seconds)
    http_status_codes=[429, 500, 503, 504] # Retry on these HTTP errors
)


root_agent= Agent(
    name= "root_agent",
    description= " A simple agent that can answer simple answers ",
    instruction=" You are a helpful assistant that answer user questions.Use google search if you are unsure ",
    model= Gemini(
        model="gemini-2.5-flash",
        retry_options=retry_config
    ),
    tools=[google_search]
)


print(" Root agent is created ")

runner= InMemoryRunner(agent=root_agent)
print(" runner is created")

response = asyncio.run(runner.run_debug(" what it the wheather in Bengaluru(India) now ?"))

print(response)
