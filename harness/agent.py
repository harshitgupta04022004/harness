from ast import arguments
from json import load
import os
import sys
from unittest import result  
from openai import OpenAI
from dotenv import load_dotenv
from IPython.display import display, Markdown
import json
from tools import registry
import readline


load_dotenv(override=True)

OPENROUTER_BASE_URL=os.getenv("OPENROUTER_BASE_URL")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
# MODEL = os.getenv("MODEL_qwen36")
MODEL = os.getenv("MODEL_qwen_small")


  
# ollama_client = OpenAI(
#     base_url="http://localhost:11434/v1",
#     api_key="ollama",
# )
llama_client = OpenAI(
    base_url="http://localhost:9931/v1",
    api_key="local",
    timeout=600
)
# model = "hf.co/mradermacher/Qwen3.5-9B-DeepSeek-V4-Flash-GGUF:Q4_K_M"
model = os.getenv("MODEL_qwen3_small")

def run():
    """Run the agent's conversation loop until the user quits."""

    messages = [] 
    system_prompt = ""
    with open("../docs/system_prompt.md",'r') as f:
        system_prompt += f.read()

    messages.append({
        "role": "system",
        "content": system_prompt
    })

    while True:
        inp = input("User: >>>>  ").strip()

        if not inp:
            continue

        if inp.lower().strip()=="exit" or inp.lower().strip()=="-1"  or inp.lower().strip()=="bye":
            break

        messages.append({
            "role": "user",
            "content": inp
        })

        response = llama_client.chat.completions.create(
            model= MODEL,#"mimo-v2.6:9b",
            messages=messages,
            tools=registry.get_schemas()
        )

        msg = response.choices[0].message
        # if the model asked for a tool call, handel it before producing 
        # the user-facing reply. Minimum-viable dispatch: one round only.
        while msg.tool_calls:
            # Step 1:  record the model's tool-call message in history so the 
            # upcoming tool-result messages have something to reference. 
            messages.append(msg)

            # Step 2: run each requested tool and append its result to history,
            #using the matching too_call_id so the model can pair them up.
            for call in msg.tool_calls:
                arguments = json.loads(call.function.arguments)
                print(f"\n[TOOL CALL] {call.function.name}")
                print(f"[ARGUMENTS] {arguments}")
                result = registry.dispatch(call.function.name, arguments)
                print(f"[TOOL RESULT] {result}\n")
                messages.append({
                    "role":"tool",
                    "tool_call_id":call.id,
                    "content": result
                })
        

            # Step 3: re-call the odel that the tool result are in 
            # context. This second call produces the model's final tet reply 
            response = llama_client.chat.completions.create(
                model= MODEL,#"mimo-v2.6:9b",
                messages=messages,
                tools=registry.get_schemas()
            )
            msg = response.choices[0].message

        # By here, `message` is the model's final text response for this turn 
        # either from the first call (no tools needed) or the second (after disatch)
        assistant_text = msg.content # <---MODIFIED
        messages.append({
            "role":"assistant",
            "content":assistant_text,
        })

        if assistant_text.strip().lower() in ("-1", "exit"):
            break

        print("Agent: >>>>  ", assistant_text)
    return messages,


history = run()
print('\n\n\n',history,'\nDone')


