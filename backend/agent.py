
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage
import os
from collegeai import Functions

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0,
    max_tokens=None,
    reasoning_format="parsed",
    timeout=None,
    max_retries=2
)


f=Functions()

tools = [f.findclass, f.login,f.findattendance,f.assignment,f.navigation,f.retrieve,f.canteens_prices,f.famous_food,f.price_list,f.search_college_data]
tool_map = {t.name: t for t in tools}

llm_with_tool = llm.bind_tools(tools)

messages = [
    HumanMessage(
        content="my username is 720723104077,password hicet dob as 22062006 and 3rd yr 6th semester show mw the attendance percentage"
    )
]

response = llm_with_tool.invoke(messages)

while response.tool_calls:
    messages.append(response)

    for tool_call in response.tool_calls:
        selected_tool = tool_map[tool_call["name"]]
        result = selected_tool.invoke(tool_call["args"])

        messages.append(
            ToolMessage(
                content=str(result),
                tool_call_id=tool_call["id"]
            )
        )

    response = llm_with_tool.invoke(messages)

print("\nFinal AI Answer:", response.content)

    
