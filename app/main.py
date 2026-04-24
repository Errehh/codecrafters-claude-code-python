import argparse
import os
import sys
import json
import subprocess

from openai import OpenAI

API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    messages = [{"role": "user", "content": args.p}]
    
    while True:
        chat = client.chat.completions.create(
            model="anthropic/claude-haiku-4.5",
            messages=messages,
            tools=[
                    {
                        "type": "function",
                        "function": {
                            "name": "Read",
                            "description": "Read and return the contents of a file",
                            "parameters": {
                                "type": "object",
                                "properties": {
                                    "file_path": {
                                    "type": "string",
                                    "description": "The path to the file to read"
                                    }
                                },
                            "required": ["file_path"]
                            }
                        }
                    },
                    {
                        "type": "function",
                        "function": {
                            "name": "Write",
                            "description": "Write content to a file",
                            "parameters": {
                                "type": "object",
                                "required": ["file_path", "content"],
                                "properties": {
                                    "file_path":{
                                        "type": "string",
                                        "description": "The path of the file to write to"
                                    },
                                    "content": {
                                        "type": "string",
                                        "description": "The content to write to the file"
                                    }
                                }
                            }
                        }
                    },
                    {
                        "type": "function",
                        "function": {
                            "name": "Bash",
                            "description": "Execute a shell command",
                            "parameters": {
                                "type": "object",
                                "required": ["command"],
                                "properties": {
                                    "command": {
                                        "type": "string",
                                        "description": "The command to execute"
                                    }
                                }        
                            }
                        }
                    }
                ],
        )
        
        if not chat.choices or len(chat.choices) == 0:
            raise RuntimeError("no choices in response")

        # You can use print statements as follows for debugging, they'll be visible when running tests.
        print(f"{args.p}", file=sys.stderr)
        
        msg = chat.choices[0].message
        
        response = {"role": msg.role}
        if msg.content:
            response["content"] = msg.content
        if msg.tool_calls:
            response["tool_calls"] = []
            
            for tool in msg.tool_calls:
                response["tool_calls"].append(
                    {
                        "id": tool.id,
                        "type": tool.type,
                        "function": {
                            "name": tool.function.name,
                            "arguments": tool.function.arguments
                        }
                    }
                )
                
        messages.append(response)
        
        if msg.tool_calls:
            for tool in msg.tool_calls:
                if tool.function.name == "Read":
                    arg_js = tool.function.arguments
                    arg = json.loads(arg_js)
                    with open(arg['file_path'], "r") as f:
                        content = f.read()
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool.id,
                            "content": content
                        }
                    )
                elif tool.function.name == "Write":
                    arg_js = tool.function.arguments
                    arg = json.loads(arg_js)
                    with open(arg['file_path'], "w") as f:
                        f.write(arg["content"])
                    print("Created the file")
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool.id,
                            "content": f"Wrote {len(arg['content'])} bytes to {arg['file_path']}",
                        }
                    )
                elif tool.function.name == "Bash":
                    arg_js = tool.function.arguments
                    arg = json.loads(arg_js)
                    res = subprocess.run(arg["command"], capture_output=True, text=True, shell=True)
                    result = res.stderr if res.stderr else res.stdout
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool.id,
                            "content": result
                        }
                    )
                    
        else:
            print(msg.content)
            break
            


if __name__ == "__main__":
    main()
