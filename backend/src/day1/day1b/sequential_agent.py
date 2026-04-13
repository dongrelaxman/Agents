#Blog post creation with Sequential Agents with three different agents 
#1. Oulier Agent
#2. Writer Agent
#3. Editor Agent 

from google.adk.agents import Agent, SequentialAgent,ParallelAgent,LoopAgent
from google.adk.models.google_llm import Gemini
from google.adk.tools import google_search,AgentTool,FunctionTool
from google.genai import types
from google.adk.runners import InMemoryRunner

from dotenv import load_dotenv
import os 

load_dotenv()
GEMINI_API_KEY= os.environ['GEMINI_API_KEY']

retry_config=types.HttpRetryOptions(
    attempts=5,  # Maximum retry attempts
    exp_base=7,  # Delay multiplier
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504], # Retry on these HTTP errors
)

#Outlier Agent 

outlier_agent= Agent(
    name="OutlierAgent",
    description=" This agent outlines the blog structure ",
    model= Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction="""Create a blog outline with a given topic with:
    1. Catchy headline 
    2. An introduction hook 
    3. 3-5 main sections with 2-3 bullet points for each 
    4. A concluding thought """,
    output_key="blog_outline"


)

print("A blog outline agent is created ")


#Writer Agent 

writer_agent=Agent(
    name= "writer_agent",
    description="writer agent writes the full blog based on the  outline generated from the previous agent ",
    model=Gemini(
        model= "gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction="""You are a writer agent .Following this outline strictly :{blog_outline}
     Write brief 200-300 blog post with an engaging and informative tone """,
    output_key="output_draft"
)

print(" Writer agent is created ")

#editor agent 

editor_agent=Agent(
    name="editor_egent",
    description="Edits and polishes the blog form the writer agent ",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction=""" Edit this draft : {output_draft}
    Your task is to enhance the output draft and check for any gramatical mistakes, improve sentence and flow structure and enhancing the overall clarity""",
    output_key="final_blog"
)

print(" editor agent created ")

root_agent= SequentialAgent(
    name="BlogPipeline",
    sub_agents=[outlier_agent,writer_agent,editor_agent]
)

print("sequential agent is created ")


import asyncio
runner= InMemoryRunner(agent=root_agent)
response= asyncio.run(runner.run_debug("Write a blog post about theuse of multi-agent in the field of Software-development"))

