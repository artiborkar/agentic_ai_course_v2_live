from __future__ import annotations

import os 
from dotenv import load_dotenv
from rich import print
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph , START , MessagesState
from langgraph.prebuilt import ToolNode ,tools_condition


load_dotenv()
MODEL = os.getenv("OPENAI_MODEL","openai:gpt-6-luna")


@tool
def search(query :str) -> str:
    """Look up a fact (mocked for the demo)."""
    facts = {
                "population of japan" : "Japan's population is about 124 million.",
                "population of india" : "India's population is about 1.43 billion.",

            }
    for k , v in facts.items():
        if k in query.lower() or "japan" in query.lower() and "population" in query.lower():
            return v
    return "No result found (mocked search)."


@tool
def calculator(expression:str) -> str:
    """Evaluate basic artithmetric , e.g. '1240000000/2"""
    allowed = set("0123456789+-*/().e")
    if not set(expression) <= allowed:
        return "Error: only basic arithmetic allowed."

    try:
        return str(eval(expression))    #safe: restricted charset ##eval(2+5*2)
    except Exception:
        return "Error: invaled expression."
    



tools = [search , calculator ]
llm_with_tools = init_chat_model(MODEL).bind_tools(tools)
SYSTEM = SystemMessage(content="You are a helful research agent. use Tool when needed , then answes clearly.")   #this is sysytem prompt



def agent_node(state:MessagesState) -> dict:           #1st node
    response = llm_with_tools.invoke ([SYSTEM ,  *state["messages"]])
    return {"messages" : [response]}


def build_agent():            #node 2nd

    graph = StateGraph(MessagesState)

    graph.add_node("agent",agent_node)
    graph.add_node("tools",ToolNode(tools))

    graph.add_edge(START , "agent")            #ye line hum program ko start karne ke liye use ki hai start  .
    graph.add_conditional_edges("agent",tools_condition)   
    
    graph.add_edge("tools","agent")

    return graph.compile()

#short cut way

def build_agent_prebuilt():
    from langchain.agents import create_agent  #old way to write is create_react_agent

    return create_agent(MODEL,tools=tools)


def main():

    # app = build_agent()

    app = build_agent_prebuilt()

    Question = "what is the population of japan divide by 2 ?"
    print(f"[bold cyan]USER:[/bold cyan] {Question}\n")

    # squence mai step by step flow dekhana to hum use karte hai.print
    # chunk is like a dectinory.

    for chunk in app.stream({"messages": [{"role": "user", "content": Question}]},
                                stream_mode = "values"):
        msg = chunk['messages'][-1]
        if msg.__class__.__name__ == "HumanMeassage":
            continue
        if getattr(msg, "tool_calls" , None):
            for tc in msg.tool_calls:
                print(f"[yellow]Tool:[/yellow] {tc["name"]}({tc['args']})")
        elif msg.__class__.__name__ == "ToolMessage":
            print(f"[green]result:[/green] {msg.text}")

        elif msg.content:
            print(f"[bold magenta]AI:[/bold magenta] {msg.content}")


if __name__ == "__main__":
    main()


    # # to show the agent graph in image.
    # app = build_agent()
    # png_bytes = app.get_graph().draw_mermaid_png()
    # with open ('agent_graph.png',"wb") as f :
    #     f.write(png_bytes)



    