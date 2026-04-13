#parallel workflow independent researchers
#1 tech researcher
#2 health researcher 
#3 finance researcher 
#4 aggregator researcher

from dotenv import load_dotenv
import os

####
from google.adk.agents import Agent,ParallelAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner 
from google.genai import types
from google.adk.tools import AgentTool,FunctionTool, google_search

print("adk tools imported sucessfully")

load_dotenv()

GEMINI_API_KEY= os.environ["GEMINI_API_KEY"]

retry_config=types.HttpRetryOptions(
    attempts=5,  # Maximum retry attempts
    exp_base=7,  # Delay multiplier
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504], # Retry on these HTTP errors
)

tech_researcher = Agent(
    name="tech_researcher",
    description=" This agent does research about the tech",
    model= Gemini(
        model="gemini-2.5-flash-lite",
        retry_options= retry_config
    ),
    instruction="""You are a research assistant. Search top research done in tech and give me top 3 reaserches that top companies has done, keep it consise to 300 words """,
    tools=[google_search],
    output_key="tech_research"
)

print("resaerch agent is created ")

health_researcher= Agent(
    name="health_researcher",
    description="this researcher agent does the research about the health ",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction="""You are a health research agent.Give the top reasearchers done in the health sector by the top companies and do not exceed the 300 words """,
    tools=[google_search],
    output_key="health_research"
)

print("health research agent is created ")

finance_researcher=Agent(
    name="finance_researcher",
    description="this model researches about the health ",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction="""You are a Finance researcher .Research top 3 trends about fintech and their implications in the market and give the 3 points and keep precice to 100 words """,
    tools=[google_search],
    output_key="finance_research"

)

aggregator_agent=Agent(
    name="aggregator_agent",
    description="this agent calls all the agents in parallelly and give a result ",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction="""Combine these all findings into a single executive  summary.

    **Technology trends**
    {tech_research}

    **Health Trends**
    {health_research}

    **Finance Trends**
    {finance_research}

    Your summary should contain common connections suprising findings , and most important key take aways from each topic.
    The final summary should not contain more than 200 words
    
    """,
    output_key="executive_summary"

)

print("aggregator agent created")

parallel_research_team=ParallelAgent(
    name="parallel_agent",
    description="This agent help in running all the agents in the parallel sequence",
    sub_agents=[health_researcher,tech_researcher,finance_researcher]

)

root_agent=Agent(
    name="root_agent",
    description="calls the aggregator agent and parallel workflow agent and run in a parallel flow",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    sub_agents=[parallel_research_team,aggregator_agent]
)



import asyncio
runner= InMemoryRunner(agent=root_agent)
response= asyncio.run(runner.run_debug("run daily briefing on tech ,health and finance"))


