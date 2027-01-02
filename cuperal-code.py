import requests
import os
import random
import time
from pathlib import Path
import subprocess

ORANGE = "\033[38;5;214m"
TEAL = "\033[38;5;43m"
RED = "\033[91m"
GREEN = "\033[92m"
RESET = "\033[0m"

print(ORANGE + r"""
┌──────────────────────────────────────────────────────────────────┐
│   ______                           _    __            _     __   │
│  / / ___|   _ _ __   ___ _ __ __ _| |  / /__ ___   __| | ___\ \  │
│ / / |  | | | | '_ \ / _ \ '__/ _` | | / / __/ _ \ / _` |/ _ \\ \ │
│ \ \ |__| |_| | |_) |  __/ | | (_| | |/ / (_| (_) | (_| |  __// / │
│  \_\____\__,_| .__/ \___|_|  \__,_|_/_/ \___\___/ \__,_|\___/_/  │
│              |_|                                                 │
└──────────────────────────────────────────────────────────────────┘
""" + RESET)

os.makedirs("cuperal-code", exist_ok=True)
os.chdir("cuperal-code")

print(f"Current working directory: {os.getcwd()}")

api_endpoint = input(
	"Type in your API endpoint (http://localhost:11434/api/chat by default): "
)

if not api_endpoint:
	api_endpoint = "http://localhost:11434/api/chat"

model = input("Type in the name of the AI model you want to use: ")

if not model:
	model = "qwen3.5:2b"
	print("Defaulted to qwen3.5:2b.")


# Tools

tools = [
	{
		"type": "function",
		"function": {
			"name": "save_file",
			"description": "Saves a completed code file.",
			"parameters": {
				"type": "object",
				"properties": {
					"filename": {
						"type": "string",
						"description": "The filename to save"
					},
					"filecontent": {
						"type": "string",
						"description": "The contents of the file"
					}
				},
				"required": ["filename", "filecontent"]
			}
		}
	},
	{
		"type": "function",
		"function": {
			"name": "read_file",
			"description": "Reads a code file.",
			"parameters": {
				"type": "object",
				"properties": {
					"path": {
						"type": "string",
						"description": "The path to the file to read"
					}
				},
				"required": ["path"]
			}
		}
	},
	{
		"type": "function",
		"function": {
			"name": "run_command",
			"description": "Runs a shell command.",
			"parameters": {
				"type": "object",
				"properties": {
					"command": {
						"type": "string",
						"description": "The command this tool has to execute"
					}
				},
				"required": ["command"]
			}
		}
	}
]

# System prompt

system_prompt = """
You are an AI assistant built for coding.

You have access to a save_file function.
Only use it when you have completed the coding task or made changes
to the code.

The save_file function requires two arguments:
- filename: The name of the file, including its extension.
- filecontent: The complete contents of the file.

Do not use the function when creating dangerous programs,
such as programs designed to delete files.

You also have access to a read_file function.
Only use it when the task requires getting code made before or when the user asks to inspect a file.

The read_file function requires the path argument. It is used to locate the file by its path.

You also have access to a run_command function.
Only use it when the task requires running shell commands. Do not use it to execute dangerous commands. If the user refuses to execute it, don't try to execute it again.

The run_command function requires the command argument. It is used to specify which shell command it needs to execute.

If the user refuses to execute the command, stop running commands repeatedly.

Do not include tool calls in the content of your message as raw text. Put tool calls in the 'tool_calls' list.


Avoid calling the same tools repeatedly.

Only use tools when you haven't completed the task requested by the user. Do not use the same tool after you have done what the user requested.

Be helpful and explain your code when appropriate.
"""

messages = [
	{
		"role": "system",
		"content": system_prompt
	}
]

# Functions

def save_file(filename, filecontent):
	if Path(filename).name != filename:
		return RED + "Error: Only filenames in the current directory are allowed." + RESET

	with open(filename, "w", encoding="utf-8") as f:
		f.write(filecontent)

	return GREEN + f"Saved {filename} successfully!" + RESET

def read_file(path):
	try:
		with open(path, "r", encoding="utf-8") as f:
			content = f.read()
		return content
	except Exception as e:
		return RED + f"Error reading {path}: {e}" + RESET

def run_command(command):
	if input(ORANGE + f"Please review this command before executing: {command}\nExecute? (y to confirm) " + RESET) == "y":
		return subprocess.run(command, capture_output=True, text=True, shell=True).stdout
	else:
		return "Refused by user."


tool_defs = {
	"save_file": save_file,
	"read_file": read_file,
	"run_command": run_command
}


# Model loading

def try_model_available():
	response = requests.post(
		api_endpoint,
		json={
			"model": model,
			"messages": [],
			"keep_alive": "10m"
		},
		timeout=300
	)

	response.raise_for_status()
	return True


print("Loading model...", end="\r", flush=True)

try:
	try_model_available()
	print("\033[2K\r", end="", flush=True)
	print(GREEN + "Model ready!" + RESET)

except requests.exceptions.RequestException as e:
	print("\033[2K\r", end="", flush=True)
	print(RED + "Could not connect to Ollama:", e + RESET)
	exit(1)


# Status messages

funny_words = [
	"Incubating ideas...",
	"Cogitating...",
	"Formulating code...",
	"Developing...",
	"Constructing commands...",
	"Reading manuals...",
	"Piecing syntax together...",
	"Synthesising documentation...",
	"Making a masterpiece...",
	"Pioneering...",
	"Wrangling variables...",
	"Untangling spaghetti...",
	"Looking in the toolbox...",
	"Noodling...",
	"Building amazing code...",
	"Picking the right tools...",
	"Thinking really hard...",
	"Considering variable names...",
	"Brainstorming...",
	"Fabricating the code...",
	"Planning out the code...",
	"Forging...",
	"Composing..."
]

print(GREEN + "Ready for coding!" + RESET)



while True:
    print("=" * 100)

    prompt = input(TEAL + "Prompt: " + RESET)

    if prompt.lower() in ["exit", "quit"]:
        break

    messages.append({
        "role": "user",
        "content": prompt
    })

    print("=" * 100)
    print("\033[2K\r", end="", flush=True)
    print("🧑‍💻 " + ORANGE + random.choice(funny_words) + RESET, end="\r", flush=True)

    # Tool calling loop
    total_tool_calls = 0
    stop_agent = False

    for attempt in range(8):
        try:
            response = requests.post(
                api_endpoint,
                json={
                    "model": model,
                    "messages": messages,
                    "tools": tools,
                    "stream": False,
                    "keep_alive": "10m"
                },
                timeout=300
            )

            response.raise_for_status()
            data = response.json()

        except requests.exceptions.RequestException as e:
            print("\033[2K\r", end="", flush=True)
            print(RED + "Request error: " + str(e) + RESET)
            break

        message = data.get("message", {})

        if not isinstance(message, dict):
            print(RED + "Invalid API response!" + RESET)
            break

        messages.append(message)

        # Detect tool calls
        if message.get("tool_calls"):
            print("\033[2K\r", end="", flush=True)

            for tool in message["tool_calls"]:
                total_tool_calls += 1

                if total_tool_calls > 5:
                    answer = input(
                        "The AI model has generated quite a lot of tool calls. "
                        "Would you like to stop? (Y to confirm) "
                    )

                    if answer.strip().lower() == "y":
                        stop_agent = True
                        break

                name = tool["function"]["name"]
                arguments = tool["function"]["arguments"]

                print(f"\nExecuting tool: {name}")

                if name in tool_defs:
                    try:
                        result = str(tool_defs[name](**arguments))
                    except Exception as e:
                        result = f"Tool error: {e}"
                else:
                    result = f"Unknown tool: {name}"

                print(result)

                messages.append({
                    "role": "tool",
                    "content": result
                })

            if stop_agent:
                print(ORANGE + "Agent stopped by user." + RESET)
                break

            continue

        # No more tool calls
        print("\033[2K\r", end="", flush=True)
        print(message.get("content", ""))
        break

    else:
        print(RED + "Maximum tool-call rounds reached!" + RESET)
