# from __future__ import annotations

# import ipaddress
# import os
# import socket
# from urllib.parse import urlparse
# import httpx


# from dotenv import load_dotenv
# from rich import print
# from langchain_core.tools import tool
# from langchain_core.messages import SystemMessage
# from langchain.chat_models import init_chat_model
# from langgraph.graph import StateGraph , START ,MessagesState
# from langgraph.prebuilt import ToolNode , tools_condition


# load_dotenv()
# MODEL = os.getenv("OPENAI_MODEL","openai:gpt-6-luna")
# TIMEOUT_S = 10
# MAX_BYTES = 200_000
# ALLOWED_PORTS = {80 , 443}
# ALLOWED_SCHEMES = {'http','https'}


# #SSRF risk (Server - Side Request Forgery)
# # hamara deta unauthorize person ma le sake is liye humne ye code likha hai.
# def is_safe_url(url : str) -> bool : 
#     try:
#         parsed = urlparse(url)
#     except Exception:
#         return False
#     # 2a - schema + port allow-list
#     if parsed.scheme not in ALLOWED_SCHEMES:
#         return False
        
#     host = parsed.hostname
#     if not host:
#         return False
#     port  = parsed.port or (443 if parsed.scheme == "https" else 80)
#     if port not in ALLOWED_PORTS:
#         return False
#     # 2 b  - reslove the host reject ANY private/loopback/reserved IP
#     # (this blocks localhost , 169.254.169.254 metadata, DNS tricks , etc.)
#     try:
#         infos = socket.getaddrinfo(host,port)
#     except socket.gaierror:
#         return False
#     for info in infos:
#         ip = ipaddress.ip_address(info[4][0])
#         if (ip.is_private or ip.is_loopback or ip.is_link_local
#                 or ip.is_reserved or ip.is_multicast or ip.is_unspecified):
#             return False
#     return True

    
# @tool
# def search(query :str) -> str:
#     """Search the web and return top results title.url,content snipet , raw_content , answer , images"""
#     if os.getenv("TAVILY_API_KEY"):
#         from langchain_tavily import TavilySearch
#         return str(TavilySearch(max_results=4).invoke(query))

#     return ("[mock] 1 ) https://example.com/agents - 'AI agents overview' | "
#                  " set TAVILY_API_KEY in .env for real search. ")
        

# @tool
# def read_url(url : str) -> str:
#     """fetch and return readable text from a public web page URL"""
#     from pymysql import TIME
#     if not is_safe_url(url):
#         return "Blocked : URL failed safety check (only public http/https allowed)."
#     try:
#         #follow_redirection=false so a redirect can't jump to a private IP.try
#         with httpx.Client(timeout=TIMEOUT_S, follow_redirects=False) as client:
#             resp = client.get(url)
#             resp.raise_for_status()
#             return resp.text[:MAX_BYTES]
#     except Exception as text:
#         return f"Could not read URL ({type(exc).__name__})."


# tools = [search , read_url]
# llm_with_tools = init_chat_model(MODEL).bind_tools(tools)
# SYSTEM = SystemMessage(content=(
#     "You are a web research agent.\n"
#     "- If the user provides a URL , call read_url on it directly (do not search first).\n"
#     "- Otherwise, call search first. If the search snippet already answer the question,"
#     "answer directly;only call read_url if you need deeper details (at most 1-2 ages).\n"
#     "- If read_url fails or is bloacked, do not keep retrying-report what could not be read.\n "
#     "- ALWAYS list the source URs you used  as citations."
# ))


# def agent_node(state : MessagesState) -> dict:
#     return {"messages": [llm_with_tools.invoke([SYSTEM,*state["messages"]])]}


# def build():
#     graph = StateGraph(MessagesState)
#     graph.add_node("agent", agent_node)
#     graph.add_node("tools", ToolNode(tools))

#     graph.add_edge(START , "agent")
#     graph.add_conditional_edges("agent" , tools_condition)
#     graph.add_edge("tools","agent")

#     return graph.compile()

# def main() ->None :
#     web_search_agent = build()
#     question = "Current price of gold in India ?"
#     print(f"[bold cyan]USER : [/bold cyan] {question}\n")
#     result = web_search_agent.invoke({"messages": [{"role" : "user" , "content" : question}]})
#     print(f"[bold magenta] ANSWER:[/bold magenta]\n{result['messages'][-1].content}")


# if __name__=="__main__":
#     main()



# chatgpt help


from __future__ import annotations

import ipaddress
import os
import socket
from urllib.parse import urlparse

import httpx

from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown

from langchain_core.tools import tool
from langchain_core.messages import SystemMessage
from langchain.chat_models import init_chat_model

from langgraph.graph import StateGraph, START, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition


# 1. Environment Setup

load_dotenv()

MODEL = os.getenv("OLLAMA_MODEL", "ollama:llama3.2")

TIMEOUT_S = 10
MAX_BYTES = 200_000

ALLOWED_PORTS = {80, 443}
ALLOWED_SCHEMES = {"http", "https"}

console = Console()

print(f"Using Model: {MODEL}")


# 2. URL Safety Check

def is_safe_url(url: str) -> bool:
    try:
        parsed = urlparse(url)

        if parsed.scheme not in ALLOWED_SCHEMES:
            return False

        host = parsed.hostname

        if not host:
            return False

        port = parsed.port or (
            443 if parsed.scheme == "https" else 80
        )

        if port not in ALLOWED_PORTS:
            return False

        infos = socket.getaddrinfo(host, port)

        for info in infos:
            ip = ipaddress.ip_address(info[4][0])

            if not ip.is_global:
                return False

        return True

    except (ValueError, OSError, socket.gaierror):
        return False


# 3. Search Tool

@tool
def search(query: str) -> str:
    """Search the web and return relevant results with source URLs."""

    if not os.getenv("TAVILY_API_KEY"):
        return "TAVILY_API_KEY is missing. Check your .env file."

    try:
        from langchain_tavily import TavilySearch

        tavily = TavilySearch(
            max_results=5,
            topic="general",
            search_depth="advanced"
        )

        result = tavily.invoke(query)

        return str(result)

    except Exception as exc:
        return f"Search failed: {type(exc).__name__}: {exc}"


# 4. Read URL Tool

@tool
def read_url(url: str) -> str:
    """Fetch readable text from a public HTTP/HTTPS webpage."""

    if not is_safe_url(url):
        return "Blocked: Only public HTTP/HTTPS URLs are allowed."

    try:
        with httpx.Client(
            timeout=TIMEOUT_S,
            follow_redirects=False
        ) as client:

            response = client.get(url)
            response.raise_for_status()

            return response.text[:MAX_BYTES]

    except Exception as exc:
        return f"Could not read URL: {type(exc).__name__}: {exc}"


# 5. Bind Tools with LLM

tools = [search, read_url]

llm_with_tools = init_chat_model(MODEL).bind_tools(tools)


# 6. System Prompt

SYSTEM = SystemMessage(
    content=(
        "You are a professional web research agent.\n"
        "- If the user provides a URL, call read_url directly.\n"
        "- Otherwise, call search first.\n"
        "- Use recent and relevant search results.\n"
        "- For current price questions, mention the available date.\n"
        "- Include 24K and 22K prices when available.\n"
        "- Include at least two source URLs when available.\n"
        "- Never invent prices, dates, or source URLs.\n"
        "- If recent information is unavailable, say so clearly.\n"
        "- Do not claim old information is today's information.\n"
        "- Use headings and bullet points in your final answer.\n"
    )
)


# 7. Agent Node

# def agent_node(state: MessagesState) -> dict:
# 
    # response = llm_with_tools.invoke(
        # [SYSTEM, *state["messages"]]
    # )
# 
    # return {"messages": [response]}
# 




def agent_node(state: MessagesState) -> dict:

    last_message = state["messages"][-1]
    user_text = last_message.content.strip().lower()

    greetings = ["hi", "hello", "hey", "hii", "good morning",
                 "good afternoon", "good evening"]

    if user_text in greetings:
        from langchain_core.messages import AIMessage

        return {
            "messages": [
                AIMessage(content="Hello! 👋 Welcome to Web Research Agent. How can I help you with your research today?")
            ]
        }

    response = llm_with_tools.invoke(
        [SYSTEM, *state["messages"]]
    )

    return {"messages": [response]}
 
# 8. Build LangGraph

def build():

    graph = StateGraph(MessagesState)

    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(tools))

    graph.add_edge(START, "agent")

    graph.add_conditional_edges(
        "agent",
        tools_condition
    )

    graph.add_edge("tools", "agent")

    return graph.compile()


# 9. Main Function

def main() -> None:

    web_search_agent = build()

    question = (
        "Find the latest available gold price in India today. "
        "Give 24K and 22K prices per gram with the date "
        "and reliable source URLs."
    )

    console.print(
        f"[bold cyan]USER:[/bold cyan] {question}\n"
    )

    result = web_search_agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": question
            }
        ]
    })

    console.print("[bold magenta]ANSWER:[/bold magenta]\n")

    content = result["messages"][-1].content

    if isinstance(content, str):
        console.print(Markdown(content))

    elif isinstance(content, list):
        for block in content:
            if (
                isinstance(block, dict)
                and block.get("type") == "text"
            ):
                console.print(Markdown(block["text"]))


# 10. Run Application

if __name__=="__main__":
    main()
