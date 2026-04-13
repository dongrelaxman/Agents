from dotenv import load_dotenv
import os 

from google.adk.agents import Agent,SequentialAgent,ParallelAgent,LoopAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner
from google.genai import types
from google.adk.tools import google_search,AgentTool,FunctionTool
print("ADK tools imported ")

##------
load_dotenv()
GEMINI_API_KEY= os.environ["GEMINI_API_KEY"]

print(" GEMINI API KEY LOADED")
##------

#In Multi Agent Architecture we have 3 differnt types 
#1. Sequential 
#2. Parallel 
#3. Iterative Loop

retry_config=types.HttpRetryOptions(
    attempts=5,  # Maximum retry attempts
    exp_base=7,  # Delay multiplier
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504], # Retry on these HTTP errors
)


##Research and Summarization Agent (its job is to reasearch using google search and submit findings)

research_agent= Agent(
    name="research_agent",
    description="Research agent , does the research and submit the findings",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction="""You are a research assistant.Your job is to do google search on a given topic and give 2-3 piece of relevant information about the topic. """,
    tools=[google_search],
    output_key="research_findings"
)

print("research agent created ")

summarizer_agent= Agent(
    name= "summarizer_agent",
    description="This is a summarizer agent, uses the information of a research agent and summarize the information",
    model= Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction="""Read the research fincings: {research_findings}
    create a concise summary as bullet list with 2-3 points """,
    output_key="final_summary"
)

print("summarizer_agent created ")

root_agent= Agent(
    name="RearchCoordinator",
    description="This agent combines the both agents that are created above and get us the final results ",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction="""You are a ResearchCoordinator Agent.Your goal is to answer user queries by orchestrating workflow.
    1. First you must call the "research_agent" using the user topic and find the relevant information.
    2. Next,after recieving the research information now call the "summarizer_agent" and get the "final_summary"
    3. Finally get the summary and present the summary claerly to a user.
    
    """,
    tools=[AgentTool(research_agent),AgentTool(summarizer_agent)]
)

print("root_agent created ")


runner= InMemoryRunner(root_agent)

print("runner created ")

import asyncio
response= asyncio.run(runner.run_debug("What are the latest advancements in quantum computing and what do they mean for AI?"))

##In this multi agent system we are using the prompt instruction to llm, 
# so this is not always reliable,then comes the sequential , parallel and loop structure multi agents architecture 
