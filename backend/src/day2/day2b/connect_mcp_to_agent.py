
# import uuid
# from google.genai import types
# from google.adk.agents import LlmAgent
# from google.adk.models.google_llm import Gemini
# from google.adk.sessions import InMemorySessionService
# from google.adk.runners import InMemoryRunner

# #MCP agent server imports 
# from google.adk.tools.mcp_tool.mcp_toolset import McpToolset   #this mcptoolset is used for connecting client (agent) with the server 
# from google.adk.tools.tool_context import ToolContext
# from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
# from mcp import StdioServerParameters

# from google.adk.apps.app import App,ResumabilityConfig
# from google.adk.tools.function_tool import FunctionTool

# import warnings
# import logging
# warnings.filterwarnings("ignore", category=UserWarning, module="google.adk.tools.mcp_tool")
# logging.getLogger("mcp.client.stdio").setLevel(logging.ERROR)


# from IPython.display import display, Image as IPImage

# import base64

# from dotenv import load_dotenv
# import os
# import asyncio

# load_dotenv()

# GEMINI_API_KEY= os.environ["GEMINI_API_KEY"]



# retry_config = types.HttpRetryOptions(
#     attempts=5,  # Maximum retry attempts
#     exp_base=7,  # Delay multiplier
#     initial_delay=1,
#     http_status_codes=[429, 500, 503, 504],  # Retry on these HTTP errors
# )


# #MCP integration with Everything Server 
# mcp_image_server=McpToolset(
#     connection_params= StdioConnectionParams(
#         server_params=StdioServerParameters(
#             command="npx",  # this is to run the mcp server via npx command 
#             args=["-y",  # argument to auto comfirm install
#                   "@modelcontextprotocol/server-everything"],
#             tool_filter=["getTinyImage"]
#         ),
#         timeout=30
#     )
# )

# print("MCP tool created ")

# ##in the background it calls npx -y @modelcontextprotocol/server-everything
# ## then server tell the client that i provide getTinyImage tool
# ## Agent integrates the getTinyImage tool in agents tools automatically
# ## Now whenever we call we get access to it automatically and directly 


# ## Benifits of this , we dont need to write custom integration code 

# ##Now lets create Create Image Agent using the MCP integration 

# image_agent=LlmAgent(
#     model=Gemini(
#         model="gemini-2.5-flash-lite",
#         retry_options=retry_config
#     ),
#     name="image_agent",
#     instruction="Use the MCP agent to generate the image for the user query",
#     tools=[mcp_image_server]
# )

# runner= InMemoryRunner(agent=image_agent)


# response= asyncio.run(runner.run_debug("provide a sample tiny image",verbose=True))

# for event in response:
#     if event.content and event.content.parts:
#         for part in event.content.parts:
#             if hasattr(part,"function_response") and part.function_response:
#                 for item in part.function_response.response.get("content",[]):
#                     if item.get("type")=="image":
#                         display(IPImage(data=base64.b64decode(item["data"])))



import uuid
import base64
import os
import asyncio
import warnings
import logging

from google.genai import types
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.sessions import InMemorySessionService
from google.adk.runners import InMemoryRunner
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

from IPython.display import display, Image as IPImage
from dotenv import load_dotenv

# Filter warnings
warnings.filterwarnings("ignore", category=UserWarning, module="google.adk.tools.mcp_tool")
logging.getLogger("mcp.client.stdio").setLevel(logging.ERROR)

load_dotenv()

# Configuration
retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504],
)

async def main():
    # 1. Initialize MCP Toolset INSIDE the async function
    # This ties the connection lifecycle to the current running loop
    mcp_image_server = McpToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command="npx",
                args=["-y", "@modelcontextprotocol/server-everything"],
                tool_filter=["getTinyImage"]
            ),
            timeout=30
        )
    )

    print("MCP tool created")

    # 2. Create the Agent
    image_agent = LlmAgent(
        model=Gemini(
            model="gemini-2.5-flash-lite",
            retry_options=retry_config
        ),
        name="image_agent",
        instruction="Use the MCP agent to generate the image for the user query",
        tools=[mcp_image_server]
    )

    runner = InMemoryRunner(agent=image_agent)

    # 3. Run the agent (using await directly)
    print("\n--- Running Agent ---")
    response = await runner.run_debug("provide a sample tiny image ", verbose=True)

    # 4. Process results
    print("\n--- Processing Response ---")
    for event in response:
        if event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, "function_response") and part.function_response:
                    for item in part.function_response.response.get("content", []):
                        if item.get("type") == "image":
                            print("Image data found!")
                            img_data = base64.b64decode(item["data"])
                            
                            # Display (if in notebook)
                            display(IPImage(data=img_data))
                            
                            # Save to file (since you are running in terminal)
                            filename = "generated_tiny_image.png"
                            with open(filename, "wb") as f:
                                f.write(img_data)
                            print(f"Image saved to {filename}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass