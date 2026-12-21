"""
EP 08 - Simple streamlit UI for 'research_agent.py'.

Streamlit lets you build achat UI in pune Python (no html/js needed).

Install (once ,if not already installed):
    uv pip install streamlit

Run :
    streamlit run streamlit_app.py

"""

from __future__ import annotations
import os 
import sys
from pathlib import Path

import streamlit as st
from dotenv import find_dotenv , load_dotenv

#load course-material/.env whether launched from repo root or this folder.EnvironmentError
def _load_env() -> None :
    found = find_dotenv(usecwd = True)
    if found:
        load_dotenv(found)
        return 
    for parent in Path(__file__).resolve().parents:
        if (parent / ".env").is_file():
            load_dotenv(parent / ".env")
            return 


_load_env()

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0 , str(THIS_DIR))

import web_research_agent  #noqa :E402

#step 1 - build & cache the agent so streamlit doesn't recompile on every click.
@st.cache_resource
def get_agent():
    return web_research_agent.build()

def _preview(text:object , limit:int = 300) -> str :
    """ keep long search/HTML too output compact and safe inside markdown."""
    cleaned = " " .join(str(text).split())
    if len(cleaned) > limit :
        cleaned = cleaned[:limit] + "-"
    return cleaned.replace("'", "'")


# def main() -> None:
    # st.set_page_config(page_title = "Web Research Agent" , page_icon = "🔍")
    # st.title("🔍 Web Research Agent")
    # st.caption(
        # f"Model : '{web_research_agent.MODEL}' . "
        # "Graph : 'START  -> agent -> tools -> agnet -> END ' . Search -> Read (SSRF - safe) -> cite."
    # )

##step 2 sidebar status & controls matching EP 08 concepts.
    # with st.sidebar:
        # st.markdown("**Search Backend**")
        # if os.getenv("TAVILY_API_KEY"):
            # st.success("Tavily Search enabled ('TAVILY_API_KEY' found)")
        # else:
            # st.info("Mock search mode (set 'TAVILY_API_KEY' in '.env' for live web search)")
    # 
        # st.markdown("**SSRF guard ('read_url')**")
        # schema = " , " .join(sorted(web_research_agent.ALLOWED_SCHEMES))
        # ports = " , ".join(str(p) for p in sorted(web_research_agent.ALLOWED_PORTS))
        # st.markdown(
            # f"- Schema: '{schema}' . Ports : '{ports} '     \n "
            # "- Block private , loopback,link-local & reserved     IPs\n"
            # f"- Redirects disabled - max ' {web_research_agent.MAX_BYTES:,}' bytes . '{web_research_agent}'    "    
            # )
# 
        # st.markdown("**Available tools**")
        # for t in web_research_agent.tools:
            # st.markdown(f"- '{t.name}' : {t.description}")
# 
        # if st.button("Clear chat"):
            # st.session_state.messages = []
            # st.rerun()
# 
    # agent = get_agent()
# 
    ##step 3 keep chat history in session_status across reruns.get_agent
    # if "messages" not in st.session_state:
        # st.session_state.messages = []
# 
# 
  ##  step 4 show previes messages (and any tool steps they used ).
    # for msg in st.session_state.messages:
        # with st.chat_message(msg["role"]):
            # if msg.get("steps"):
                # with st.expander("Tool steps"):
                    # for step in msg["steps"]:
                        # st.markdown(step)
            # st.markdown(msg["content"])
# 
    ## step 5 - chat input box at the bottom.st
    # if prompt := st.chat_input(
        # "Ask a research question (e.g. what is the model context protocal (mcp) and why ask)"
    # ):
# 
        # st.session_state.messages.append({"role" : "user" , "content" : prompt})
        # with st.chat_message("user"):
            # st.markdown(prompt)
# 
        ## Build ,message history for langGraph from previous turn
        # history = [
            # {"role" : m["role"], "content" : m["content"]}
            # for m in st.session_state.messages
# 
        # ]
# 
        # #step 6 - stream with stream_mode
        # steps: list[str] = []
        # answer = ""
        # seen = len(history)      #skip the echoed input message
# 
        # with st.chat_message("assistant"):
            # with st.status("Researching...",expanded = True) as status:
                # for chunk in agent.stream({"messages": history}, stream_mode="values"):
                    # for msg in chunk["messages"][seen:]:
                        # seen += 1
                        # if msg.__class__.__name__=="HumanMessage":
                            # continue
                        # if getattr(msg, "tool_calls" , None):
                            # for tc in msg.tool_calls:
                                # line = f"**tool:** '{tc['name']}({tc['args']})'"
                                # steps.append(line)
                                # st.markdown(line)
# 
                        # elif msg.__class__.__name__ == "ToolMessage":
                            # tool_name = getattr(msg , "name" , None) or "tool"
                            # line = f"**result ({tool_name}):** '{_preview(msg.content)}"
# 
                            # steps.append(line)
                            # st.markdown(line)
                        # elif msg.content:
                            # answer = str(msg.content)
                    # status.update(label="Done",state="complete", expanded=False)
                # st.markdown(answer)
            # st.session_state.messages.append(
                # {"role":"assistant","content": answer, "step": steps}
            # )





## chatgpt

def main() -> None:
    st.set_page_config(
        page_title="Web Research Agent",
        page_icon="🔍"
    )

    st.title("🔍 Web Research Agent")

    st.caption(
        f"Model: {web_research_agent.MODEL} | "
        "Graph: START → agent → tools → agent → END"
    )

    # Sidebar
    with st.sidebar:
        st.markdown("**Search Backend**")

        if os.getenv("TAVILY_API_KEY"):
            st.success("Tavily Search enabled")
        else:
            st.info("TAVILY_API_KEY not found in .env")

        st.markdown("**SSRF Guard (read_url)**")

        schema = ", ".join(
            sorted(web_research_agent.ALLOWED_SCHEMES)
        )
        ports = ", ".join(
            str(p) for p in sorted(web_research_agent.ALLOWED_PORTS)
        )

        st.markdown(f"- Schemes: {schema}")
        st.markdown(f"- Ports: {ports}")
        st.markdown("- Private IPs blocked")
        st.markdown("- Redirects disabled")

        st.markdown("**Available Tools**")

        for t in web_research_agent.tools:
            st.markdown(f"- {t.name}: {t.description}")

        if st.button("Clear chat"):
            st.session_state.messages = []
            st.rerun()

    # Build agent
    agent = get_agent()

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display previous messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if msg.get("steps"):
                with st.expander("Tool steps"):
                    for step in msg["steps"]:
                        st.markdown(step)

            st.markdown(msg["content"])

    # Chat input
    if prompt := st.chat_input(
        "Ask a research question..."
    ):
        st.session_state.messages.append(
            {"role": "user", "content": prompt}
        )

        with st.chat_message("user"):
            st.markdown(prompt)

        history = [
            {
                "role": m["role"],
                "content": m["content"]
            }
            for m in st.session_state.messages
        ]

        steps = []
        answer = ""
        seen = len(history)

        with st.chat_message("assistant"):
            with st.status("Researching...", expanded=True) as status:

                for chunk in agent.stream(
                    {"messages": history},
                    stream_mode="values"
                ):
                    for msg in chunk["messages"][seen:]:
                        seen += 1

                        if msg.__class__.__name__ == "HumanMessage":
                            continue

                        if getattr(msg, "tool_calls", None):
                            for tc in msg.tool_calls:
                                line = (
                                    f"**Tool:** {tc['name']} "
                                    f"({tc['args']})"
                                )
                                steps.append(line)
                                st.markdown(line)

                        elif msg.__class__.__name__ == "ToolMessage":
                            tool_name = getattr(msg, "name", None) or "tool"

                            line = (
                                f"**Result ({tool_name}):** "
                                f"{_preview(msg.content)}"
                            )

                            steps.append(line)
                            st.markdown(line)

                        elif msg.content:
                            answer = str(msg.content)

                status.update(
                    label="Done",
                    state="complete",
                    expanded=False
                )

            st.markdown(answer)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer,
                "steps": steps
            }
        )


if __name__ == "__main__":
    main()
