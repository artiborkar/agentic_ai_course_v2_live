from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st
from dotenv import find_dotenv ,  load_dotenv


def _load_env() -> None:
    found = find_dotenv(usecwd=True)
    if found:
        load_dotenv(found)
        return 

    for parent in Path(__file__).resolve().parents:
        if (parent / ".env").is_file():
            load_dotenv(parent / ".env")
            return

_load_env()             #load directry

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0,str(THIS_DIR))


import first_langgraph_agent

@st.cache_resource
def get_agent(mode: str):
    if mode == "Prebuilt (create_agent)":
        return first_langgraph_agent.build_agent_prebuilt()
    return first_langgraph_agent.build_agent()


def main()->None:
    st.set_page_config(
        page_title = "AI Doctor",
        page_icon = "🤖")
    st.title("🤖 AI Doctor")
    st.caption(f"Model:'{first_langgraph_agent.MODEL}', Graph:'START -> agent -> tools -> agent -> END'")
    
    with st.sidebar:
        mode = st.radio(
            "Agent Builder",
            ["Manual StateGraph (build_agent)", "Prebuilt (create_agent)"]
        )
        st.markdown("*** Available tools ***")
        for t in first_langgraph_agent.tools:
            st.markdown(f"-'{t.name}': {t.description}")
        if st.button("Clear chat"):
            st.session_state.messages = []
            st.rerun()

    agent = get_agent(mode)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if msg.get("steps"):
                with st.expander("Tool steps"):
                    for step in msg["steps"]:
                        st.markdown(step)
            st.markdown(msg["content"])


    if prompt := st.chat_input("Ask something(e.g.what is the population of japan divided by 2)"):
        st.session_state.messages.append({"role":"user","content":prompt})
        with st.chat_message("user"):
            st.markdown(prompt)


        history = [
                    {"role" : m["role"] , "content" : m["content"]}
                    for m in st.session_state.messages

        ]

        steps : list[str] = []
        answer = ""
        seen = len(history)   #skip the echeed input messages.
        with st.chat_message("assistant"):
            with st.status("Runing Agent...",expanded=True) as status:

                for chunk in agent.stream({"messages":history}, stream_mode = "values"):
                    new_messages = chunk["messages"][seen:]
                    seen = len(chunk["messages"])

                    for msg in new_messages:
                        # your message handling code
                        if msg.__class__.__name__ == "HumanMessage":
                            continue
                        if getattr(msg, "tool_calls" , None):
                            for tc in msg.tool_calls:
                                line = f"**tool:**'{tc['name']}({tc['args']})'"
                                steps.append(line)
                                st.markdown(line)
                        elif msg.__class__.__name__ == "ToolMessage":
                            line = f"**rResult:** '{msg.content}'"
                            steps.append(line)
                            st.markdown(line)

                        elif msg.content:
                            if isinstance(msg.content, str):
                                answer = msg.content
                            else:
                                answer = "\n".join(
                                    block["text"]
                                    for block in msg.content
                                    if isinstance(block, dict)
                                    and block.get("type") == "text"
                                )
            status.update(label="Done",state="complete",expanded=False) 

        st.markdown(answer)

        st.session_state.messages.append(
            {"role":"assistant","content": answer , "steps" : steps})


if  __name__ == "__main__":
    main()