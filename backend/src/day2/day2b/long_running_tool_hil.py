#long running operation human in the loop 
from google.adk.agents import LlmAgent
from google.genai import types
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

from google.adk.tools.mcp_tool import McpTool
from google.adk.tools.tool_context import ToolContext

from google.adk.tools.function_tool import FunctionTool
from google.adk.apps.app import App,ResumabilityConfig

import uuid
import asyncio



from dotenv import load_dotenv
import os

load_dotenv()

GEMINI_API_KEY= os.environ["GEMINI_API_KEY"]


retry_config = types.HttpRetryOptions(
    attempts=5,  # Maximum retry attempts
    exp_base=7,  # Delay multiplier
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504],  # Retry on these HTTP errors
)


LARGE_THRESHOLD_ORDER=5

def place_shipping_order(number_containers:int,destination:str,tool_context:ToolContext)->dict:
    """places a shipping order ask for approval if the container number is more than 5.
        Args:
        number_container: number of container to ship 
        destination : destination of the container 
        
        Returns: Returns with the order status """
        
    #---------------
    #Scenarion 1  In this case the number of containers are less than 5 so it auto approves 
    
    if number_containers <= LARGE_THRESHOLD_ORDER:
        return {
            "status":"approved",
            "order_id": f"ORD-{number_containers}-AUTO",
            "number_container":number_containers,
            "destination":destination,
            "message": f"Order auto approved: {number_containers} delivered to {destination}"
            
        }
    
    #Scenario 2 : This is the case called for first time , where it pauses for human approval 
    
    if not tool_context.tool_confirmation:
        tool_context.request_confirmation(
            hint=f" ! Large Order: {number_containers} to {destination}.Do you want to approve ..? ",
            payload={"number_containers":number_containers,"destination": destination}
            
        )
        return {
            "status": "pending",
            "message":f" Order  {number_containers} conrainer required approval "
        }
        
    #Scenario 3 : This tool is again called once the user is approved 
    
    if  tool_context.tool_confirmation.confirmed:
        return {
            "status":"approved",
            "order-id":f"ORD-{number_containers}-HUMAN",
            "number_container":number_containers,
            "destination":destination,
            "message":f"order approved  {number_containers} container to {destination}"
        }
        
    else:
        return{
            "status":"rejected",
            "message":f"Order {number_containers} to {destination} id rejected "
        }
        
print("long running function is created ")


    
##Now create the agent app and the runner 
#Create a agent tool with the pausable tool

shipping_agent=LlmAgent(
    name="shippig_agent",
    model= Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction=""" You are a shipping coordinator assistant 
    
    When users request to ship containers:
   1. Use the place_shipping_order tool with the number of containers and destination
   2. If the order status is 'pending', inform the user that approval is required
   3. After receiving the final result, provide a clear summary including:
      - Order status (approved/rejected)
      - Order ID (if available)
      - Number of containers and destination
   4. Keep responses concise but informative
    
    """,
    tools= [FunctionTool(func=place_shipping_order)]

)

print("shipping agent created ")

# Wrap the agent in a resumable app - THIS IS THE KEY FOR LONG-RUNNING OPERATIONS!

shipping_app= App(
    name="shipping_coordinator",
    root_agent=shipping_agent,
    resumability_config=ResumabilityConfig(is_resumable=True),
    
)

print("resumability app created ")

session_service=InMemorySessionService()

#create runner with the resumable app
shipping_runner=Runner(
    app=shipping_app,
    session_service=session_service
    
)

print("runner created ")

##helper function to Process Events 
# these help iteration of agent for you 

def check_for_approval(events):
    """
    Check if the event contains the approval request.
    
    Return :
        Return the Dictionary .
        
    """
    
    for event in events:
        if event.content and event.content.parts:
            for part in event.content.parts:
                if (
                    part.function_call and part.function_call.name == "adk_request_confirmation"
                    
                ):
                    return {
                        "approval_id": part.function_call.id,
                        "invocation_id": event.invocation_id    
                        
                    }
    return None

###Print Agent Response 

def print_agent_response(events):
    """
    Prints the agent response from events .
    """
    for event in events:
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    print(f"Agent -> {part.text}")

def create_approval_response(approval_info,approved):
    """create approval response message """
    confirmation_response=types.FunctionResponse(
        id=approval_info["approval_id"],
        name="adk_request_confirmation",
        response= {
            "confirmed": approved
        }
        )
    return types.Content(
            role="user",parts=[types.Part(function_response=confirmation_response)]
        )
    
print("helper function response created ")

async def run_shipping_workflow(query:str,auto_approve:bool=True):
    """
    Runs a shipping workflow with auto approval handling .
    
    Args:
     query: users shipping request 
     auto_approve: Auto approves if the order value is less than the Threshold and gets approved by human if it is more than the threshold .
     
    """
    
    print(f"\n{'='*60}")
    print(f"User => {query}\n")
    
    #Generate a unique session id 
    session_id=  f"order-{uuid.uuid4().hex[:8]}"   
    
    await session_service.create_session(
        app_name="shipping_coordinator",
        user_id="test_user",
        session_id=session_id
    )         
    
    query_content= types.Content(
        role="user",
        parts=[types.Part(text=query)]
    )      
    
    events=[]
    
    ###
    ###
    ##step 1 : Send the initial request to the agent , if  number_container > 5 then it returns the sepcial "adk_request_confirmation" event 
    
    async for event in shipping_runner.run_async(
        user_id="test_user",
        session_id=session_id,
        new_message=query_content
    ):
        events.append(event)
        
    #####
    ####
    ##step 2: Loop throgh all events generated and check if "adk_request_confirmation" is present
    
    approval_info=check_for_approval(events)
    
    ####
    ###
    ##step 3: If the event is present the it is a LARGE ORDER - HANDLE APPROVAL WORKFLOW
    if approval_info:
        print(f"passing for approval ")
        print(f"Human desision {'Approved' if auto_approve else 'Reject '} \n")
        
        #Path A :Resume the agent by calling run_async() with the approval desision 
        async for event in shipping_runner.run_async(
            user_id="test_user",
            session_id=session_id,
            new_message=create_approval_response(
                approval_info,auto_approve
            ), #send human decision here 
            invocation_id=approval_info[
                "invocation_id"
            ], #Critical same invocation id tell ADK to RESUME 
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        print(f" Agent ->: {part.text}")
                        
                        
    ############
    ###########
    
    else:
        #PATH B if adk_request_confirmation is not present then no approval need auto approves automatically , order completed immediately 
        print_agent_response(events)
    
    print(f"{'='*60}\n")

print(f"workflow function ready ")    


###Run the flow 
#1
# await run_shipping_workflow(" ship 3 containers to singapore ")
async def main():
    await run_shipping_workflow(" ship 10 containers to singapore ")

if __name__ == "__main__":
    asyncio.run(main())