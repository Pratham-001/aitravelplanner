from typing import Annotated, TypedDict, List
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, BaseMessage, AIMessage
from prompts import SYSTEM_PROMPT
from tools import get_travel_tools

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], "The chat history"]
    user_request: str

def create_travel_graph(google_api_key: str, tavily_api_key: str):

    tools = get_travel_tools(tavily_api_key)
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash", 
        temperature=0, 
        google_api_key=google_api_key
    )
    llm_with_tools = llm.bind_tools(tools)

    def agent_node(state: AgentState):
        messages = list(state["messages"])
        
        
        formatted_instruction = SYSTEM_PROMPT.format(user_request=state["user_request"])
        
        if messages and isinstance(messages[0], HumanMessage):
            original_content = messages[0].content
            
            if "You are an expert AI Travel Agent" not in original_content:
                messages[0] = HumanMessage(content=f"{formatted_instruction}\n\nUser: {original_content}")
        else:
            messages.insert(0, HumanMessage(content=formatted_instruction))

        response = llm_with_tools.invoke(messages)
        
        return {"messages": [response]}

    workflow = StateGraph(AgentState)
    
    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", ToolNode(tools))
    
    workflow.set_entry_point("agent")
    
    workflow.add_conditional_edges(
        "agent",
        tools_condition,
    )
    workflow.add_edge("tools", "agent")
    
    return workflow.compile()