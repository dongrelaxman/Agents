#custom tools and build-in-tools, 
#built in  tools cant be used all the times, we need custom tools ,as not all use cases are same so 

# Currency Converter Agent 

#free lookup tool: Finds transcation for the convertion(mock)
#Exchange rate tool : Gets currency convertion rated 
#calculation step: calculates the total convetion including the fees 


#how to define a tool 

#1. write a well defined functions
#2. Give type hints to a  function 
#3. Write well defined doc strings as it helps llm understand well 
#4. make functions returns somethings always 
#5. Write proper error messages as it makes debugging easier

from dotenv import load_dotenv
import os

load_dotenv()

GEMINI_API_KEY= os.environ["GEMINI_API_KEY"]

from google.adk.agents import Agent,LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner
from google.adk.sessions import InMemorySessionService
from google.adk.tools import google_search,FunctionTool,AgentTool,ToolContext
from google.adk.code_executors import BuiltInCodeExecutor
from google.genai import types
import asyncio

print( "Adk tools imported succesfully")

retry_config = types.HttpRetryOptions(
    attempts=5,  # Maximum retry attempts
    exp_base=7,  # Delay multiplier
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504],  # Retry on these HTTP errors
)

import re
from typing import Any, Iterable

def show_python_code_and_result(events: Iterable[Any]) -> None:
    """
    Extracts and prints the generated Python code block and the executed result/stdout
    from the ADK runner events.
    """
    code_block_pattern = re.compile(r"```(?:python)?\n(.*?)```", re.S)

    print("\n=== Extracted Python Code Execution Output ===\n")

    for event in events:
        # guard: event has content.parts
        content = getattr(event, "content", None)
        if not content:
            continue
        parts = getattr(content, "parts", None) or []
        for part in parts:
            fr = getattr(part, "function_response", None)
            if not fr:
                continue
            resp = getattr(fr, "response", None)

            # Case A: response is a dict with 'result' (string or dict)
            if isinstance(resp, dict):
                # If the result is a string containing the code block or stdout
                result = resp.get("result")
                if isinstance(result, str):
                    # print full raw result first
                    print(result)
                    # try to extract code inside triple backticks
                    m = code_block_pattern.search(result)
                    if m:
                        code = m.group(1).strip()
                        print("\n--- Extracted code ---\n")
                        print(code)
                    # try to extract numeric stdout if present in other keys
                # If the result itself is a dict and contains code / stdout keys:
                elif isinstance(result, dict):
                    # possible keys: 'tool_code', 'code', 'stdout', 'output', ...
                    code = result.get("tool_code") or result.get("code") or result.get("python")
                    stdout = result.get("stdout") or result.get("output") or result.get("result")
                    if code:
                        print("```python\n" + code.strip() + "\n```")
                    if stdout:
                        print("\n--- Execution stdout/result ---\n", stdout)

                # Some executors return stdout separately
                stdout = resp.get("stdout") or resp.get("output") or resp.get("execution_result")
                if stdout:
                    print("\n--- Execution stdout/result ---\n", stdout)

            # Case B: response is a plain string (possible triple-backtick code)
            elif isinstance(resp, str):
                print(resp)
                m = code_block_pattern.search(resp)
                if m:
                    code = m.group(1).strip()
                    print("\n--- Extracted code ---\n")
                    print(code)

    print("\n--------------------------------------------\n")



print("✅ Helper functions defined.")

def get_fee_for_payement_method(method:str)-> dict:
    """
    Looks up the transaction fee percentage for a given method:

    Args:
        method: Name of the payement method , and it should be disciptive 
            eg: "icici credit card " or "bank transfer"

    Returns: 
        Dictionary with status and fee details
        sucess: {"status": "sucess","fee_percentage":0.02}
        error: {"status":"error","error_message":"payement_method_not_found"}

    """

    fee_database={
        "icici bank": 0.02,
        "gold debit card": 0.05,
        "bank transfer": 0.10
    }

    fee= fee_database.get(method.lower())

    if fee is not None:
        return { "status": "sucess ", "fee_percentage": fee}
    else: 
        return { "status": "error",
                "error_message": f" Payement {method} not found "}
    
print(" fee loolup function method created ")
print( f" Test: {get_fee_for_payement_method('icici bank')}")

def get_exchange_rate(base_currency:str,target_currency:str)->dict:
    """
    Looks up and returns the exchange rate between the two currencies 

    Args: 
        base_currency: The currency that you want to convert from (eg: "USD")

        target_currency:The currency that you want to convert to  (eg: "EUR")
        

    Returns:
        Dictionary with status and rate information 
        sucess : {"status" : "success", "rate_information": 0.93}
        error: {"status":"error","error_message":"unsupported currency pair }


    """

    rate_database={

        "usd":{
            "eur":"0.93",
            "jpy":"0.89",
            "inr":"0.86"
        }
    }

    base= base_currency.lower()
    target= target_currency.lower()

    rate= rate_database.get(base,{}).get(target)
    if rate is not None:
        return {"status":"sucess ","fee detial": rate}
    else:
        return {"status":" error",
                "fee detail": f"unsupported currency pair: {base_currency}/{target_currency}"}
    
print("exchange currency rate function is created")
print(f" exchage currebcy {get_exchange_rate('USD','INR')}")


#Agent Creation

currency_agent= LlmAgent(
    name="currency_agent",
    description="this agent calls the custom agents and gets the exchange rates ",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction=""" You are a currency convertion assistant . 

    For currency convertion rates 
    1.Use the 'get_fee_for_payement_method' to get the transaction fee 
    2. Use the 'get_exchange_rates' to get the currency convertion charges
    3. check the status key in each function for errors.
    4. Calculate the final amount using the 'get_fee_for_payement_method' and 'get_exchange_rates' and give a detailed clear breakdown.
    5. First ,state the final conveted amount.
        Then explain the intermediate steps how you came up with the final answer.
        Your explanation must include, the fee percentage and its values in the original currency , the amount remaining after the fee and exchange rates used for final convertion.

        If any tool returns any error , explain the error to user.
""",
    tools=[get_fee_for_payement_method,get_exchange_rate]

)

print("currency agent created with the custom functions ")

# currency_runner= InMemoryRunner(agent=currency_agent)
# import asyncio
# response = asyncio.run(currency_runner.run_debug("I want to convert 500 US Dollars to Euros using my gold debit card . How much will I receive?"))



###Improving agent reliability with the code 
# here we are always relying on the llm model its not always reliable 
#the final amount calculation may not always be correct 
#so we'll ask our agent to generate the code for doing the math and execute with inbuilt code executor

#Calculator agent 

calculator_agent= LlmAgent(
    name="calculatorAgent",
    description="this agent generates the python code for the calculation and give the final answer ",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction="""You are a specialized calculator that only respond with python code. You are restricted and forbidden from goving any explanation, text and converrtional steps 
        Your task is to take request from the calculation and provide a single block of python code and calculate the answer
        
        ** RULES **
        1. Your output must be a python code block.
        2. Do not write any text before and after the code.
        3. The python code must return the final result 
        4. The python code must print the final result to stdout.
        5. You  are prohibited from performing the result yourself.Your job is to generate the code and this code this will peerform the calculation.

        Failure to follow these rules result to an error.

          """,
        code_executor=BuiltInCodeExecutor()

)

print("code executor agent created ")

##Enhanced Currency Agent

enhanced_currency_agent=LlmAgent(
    name="EnhancecCurrencyAgent",
    description="This agent uses the tools and a Calculator agent as well",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction="""You are a smart currency conversion assistant. You must strictly follow these steps and use the available tools.

  For any currency conversion request:

   1. Get Transaction Fee: Use the get_fee_for_payment_method() tool to determine the transaction fee.
   2. Get Exchange Rate: Use the get_exchange_rate() tool to get the currency conversion rate.
   3. Error Check: After each tool call, you must check the "status" field in the response. If the status is "error", you must stop and clearly explain the issue to the user.
   4. Calculate Final Amount (CRITICAL): You are strictly prohibited from performing any arithmetic calculations yourself. You must use the calculation_agent tool to generate Python code that calculates the final converted amount. This 
      code will use the fee information from step 1 and the exchange rate from step 2.
   5. Provide Detailed Breakdown: In your summary, you must:
       * State the final converted amount.
       * Explain how the result was calculated, including:
           * The fee percentage and the fee amount in the original currency.
           * The amount remaining after deducting the fee.
           * The exchange rate applied.
        """,

    tools=[get_fee_for_payement_method,get_exchange_rate,AgentTool(agent=calculator_agent)]
)

print("enhanced calculator agent is created with custom tools and calculator agent with built in tools ")

enhanced_runner= InMemoryRunner(agent=enhanced_currency_agent)
enhanced_response= asyncio.run(enhanced_runner.run_debug("I want to convert 500 US Dollars to Euros using my gold debit card . How much will I receive?"))  
show_python_code_and_result(enhanced_response)

