from dataclasses import dataclass
from typing import Any, Callable
from pydantic import TypeAdapter
import inspect


@dataclass
class Tool:
    """A registered tool - wraps a Python function with its metadata"""
    name: str
    description : str
    function : Callable
    schema : dict

class ToolRegistry:
    """Holds tools, exposes their schemas, dispatches incoming calls"""
    
    # initialize the dict so that the tools can be added to this dict in the future with the tool name and is toll class 
    def __init__(self) -> None:
        self._tools: dict[str,Tool]={}
    
    # register tool means add the tool to the dict so that they can be used by the model in the future
    def register(self, tool:Tool)->None:
        self._tools[tool.name] = tool
    
    # get_schema means the json of the tool 
    def get_schemas(self)->list[dict]:
        """Return the list of toll schemas in the OpenAI tools=formate."""
        return [
            {
                "type":"function",
                "function":{
                    "name":t.name,
                    "description":t.description,
                    "parameters": t.schema,
                },                
            }
            for t in self._tools.values()
        ]
    
    # dispatch the tool means call the tool 
    def dispatch(self,name: str, arguments: dict[str,Any])->str:
        """Call the named tool with the given arguments, Returns its string outputs."""
        if name not in self._tools:
            return f"reeor : unknown tool `{name}`"

        try:
            result = self._tools[name].function(**arguments)
            return str(result)
        except Exception as e:
            return f"error {type(e).__name__} : {e}"


def tool(func: Callable) -> Callable:
    # step 1: extract metadata from the function itself
    name = func.__name__
    description = inspect.getdoc(func) or ""

    # step 2: build a JSON schema from the function's parameters via pydantic
    schema = TypeAdapter(func).json_schema()

    # step 3: register the tool in the global registry
    registry.register(
        Tool(
            name=name,
            description=description,
            schema=schema,
            function=func,
        )
    )

    # step 4: return the function unchanged so it can still be called directly
    return func


registry = ToolRegistry()
