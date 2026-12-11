# proto-crewai-flow-project-management

Welcome to the proto-crewai-flow-project-management project, powered by [crewAI](https://crewai.com). This template is designed to help you set up a multi-agent AI system with ease, leveraging the powerful and flexible framework provided by crewAI. Our goal is to enable your agents to collaborate effectively on complex tasks, maximizing their collective intelligence and capabilities.

## Setup the project

Requeriments:

- Python 3.10+
- [Virtual Environments](https://www.w3schools.com/PYTHON/python_virtualenv.asp)
- VS Code
- [CrewAI](https://docs.crewai.com/v1.15.2/en/installation)
- LLM SDKs
- Dotenv

```bash
python3 --version
# Python 3.12.3

# Go to the project folder
# Create a virtual environment in a hidden folder .venv to isolate dependencies
python3 -m venv .venv
# This will set up a virtual environment, and create a folder named ".venv" with subfolders and files, like this:
#.venv
# Include  
# Lib  
# Scripts  
# .gitignore  
# pyvenv.cfg

# Activate the virtual environment
source .venv/bin/activate
# The command line will look like this when the virtual environment is active:
(.venv) ... $
```

Install uv python package manager <https://docs.astral.sh/uv/getting-started/installation/#installation-methods>:

```bash
# Install astral
curl -LsSf https://astral.sh/uv/install.sh | sh
uv --version

# To add $HOME/snap/code/248/.local/share/../bin to your PATH
#    gedit ~/.profile
# Either restart your shell or run:
#
#    source $HOME/snap/code/248/.local/share/../bin/env (sh, bash, zsh)
#    source $HOME/snap/code/248/.local/share/../bin/env.fish (fish)
```

Install CrewAI CLI:

```bash
uv tool install crewai

# Check crewai is installed successfully
uv tool list

# Update the shell path
uv tool update-shell

# Upgrade crewai
uv tool install crewai --upgrade
```

## Create the project

```bash
crewai create flow
```

## Install dependencies

```bash
crewai install
uv add "crewai[google-genai]"
uv add "crewai[litellm]"

uv add crewai-tools
```
