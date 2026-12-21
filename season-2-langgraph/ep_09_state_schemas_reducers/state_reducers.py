from rich import print
from typing import Annotated , TypedDict
from pydantic import BaseModel

from operator import add
from langgraph.graph import StateGraph , START , END

def keep_max(current  :int , new  : int) -> int:
    """Custome reduder : keep the largest value."""
    return max(current , new)


# BaseModel he aapn teva use karto jeva aplyala doctype je ahe tch user ni dela pahijen dusra dila tar error aala pahijen teva aapan BaseModel Use karto.
# ise code ko excecute karne ke liye jada time lega. beacuse basemodel check karga ki doctype sahi hai ya nhi ek ek ka.

class State(BaseModel):
    current_step : str 
    logs : Annotated[list[str],add]
    highest_score: Annotated [int , keep_max ] 
    messsages: Annotated[list[str] ,add ]

"""
# TypedDict he aapn teva use karto jeva  apan  doctype conta pan asa anai user ni konta pan doctype dila tari kahi nahi.teva aapn TypedDict use karto.
# doctype manje str int, list ase deto tyala apan doctype manto
#  is ko kam 
class State(TypedDict):
    current_step : str 
    logs : Annotated[list[str],add]
    highest_score: Annotated [int , keep_max ] 
    messsages: Annotated[list[str] ,add ]

"""

def step_one(state: State) -> dict:
    return {
        "current_step": "one",
        "logs": ["did step one"],
        "highest_score": 5,
        "messsages" : ["hi , I am node One."]
    }

def step_two(state: State) -> dict:
    return {
        "current_step": "two",
        "logs": ["did step two"],
        "highest_score": 3,
        "messsages" : ["hi , I am node Two."]
    }

def build():
    g = StateGraph(State)
    g.add_node("one", step_one)
    g.add_node("two", step_two)
    g.add_edge(START, "one")
    g.add_edge("one", "two")
    g.add_edge("two", END)

    return g.compile()


# Main Function
def main() -> None:
    app = build()

    response = app.invoke({
        "current_step": "",
        "logs": [],
        "highest_score": 0
    })

    print("[bold]Final state:[/bold]")
    print(response)


if __name__ == "__main__":
    main()

