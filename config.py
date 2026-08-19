import os
from collections import defaultdict
from typing import List

from dotenv import load_dotenv
from openai import OpenAI
from swarm import Swarm
from rich.console import Console


# ============================================================
# CONSOLE
# ============================================================

console = Console()


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()


# ============================================================
# API CONFIGURATION
# ============================================================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

GROQ_BASE_URL = os.getenv(
    "GROQ_BASE_URL",
    "https://api.groq.com/openai/v1"
)

# Use a currently available Groq model.
# This can still be overridden by MODEL_NAME in your .env file.
MODEL_NAME = os.getenv(
    "MODEL_NAME",
    "llama-3.1-8b-instant"
)


# ============================================================
# GROQ SWARM CLIENT
# ============================================================

class GroqSwarm(Swarm):
    """
    Customized OpenAI Swarm client for Groq API.

    This removes unsupported parameters such as:
        - tool_choice=None
        - tools=None

    when no tools/functions are being used.
    """

    def get_chat_completion(
        self,
        agent,
        history: List,
        context_variables: dict,
        model_override: str,
        stream: bool,
        debug: bool,
    ):
        # Convert context variables to defaultdict
        context_variables = defaultdict(str, context_variables)

        # Get agent instructions
        instructions = (
            agent.instructions(context_variables)
            if callable(agent.instructions)
            else agent.instructions
        )

        # Build messages
        messages = [
            {
                "role": "system",
                "content": instructions
            }
        ] + history

        # Determine model
        selected_model = (
            model_override
            or getattr(agent, "model", None)
            or MODEL_NAME
        )

        # Base request parameters
        create_params = {
            "model": selected_model,
            "messages": messages,
            "stream": stream,
        }

        # ====================================================
        # TOOLS / FUNCTIONS
        # ====================================================

        if getattr(agent, "functions", None):

            from swarm.core import (
                __CTX_VARS_NAME__,
                function_to_json,
            )

            tools = [
                function_to_json(function)
                for function in agent.functions
            ]

            # Remove Swarm context variable from tool schemas
            for tool in tools:

                params = tool["function"]["parameters"]

                # Remove context variable property
                params.get("properties", {}).pop(
                    __CTX_VARS_NAME__,
                    None
                )

                # Remove context variable from required list
                if __CTX_VARS_NAME__ in params.get("required", []):
                    params["required"].remove(
                        __CTX_VARS_NAME__
                    )

            create_params["tools"] = tools

            # Only send tool_choice when it actually exists
            if getattr(agent, "tool_choice", None):
                create_params["tool_choice"] = agent.tool_choice

            # Only send parallel_tool_calls when supported/configured
            if hasattr(agent, "parallel_tool_calls"):
                create_params["parallel_tool_calls"] = (
                    agent.parallel_tool_calls
                )

        # ====================================================
        # SEND REQUEST TO GROQ
        # ====================================================

        return self.client.chat.completions.create(
            **create_params
        )


# ============================================================
# CONFIGURATION VALIDATION
# ============================================================

def validate_config() -> bool:
    """
    Validate required configuration.
    """

    valid = True

    # Check Groq API key
    if not GROQ_API_KEY:

        console.print(
            "[bold red]Error:[/bold red] "
            "GROQ_API_KEY is not set."
        )

        console.print(
            "[yellow]Please add GROQ_API_KEY to your .env file.[/yellow]"
        )

        valid = False

    # Display model
    if valid:

        console.print(
            f"[cyan]Groq Model:[/cyan] {MODEL_NAME}"
        )

        console.print(
            f"[cyan]Groq URL:[/cyan] {GROQ_BASE_URL}"
        )

        if TAVILY_API_KEY:
            console.print(
                "[green]Tavily API key: Loaded[/green]"
            )
        else:
            console.print(
                "[yellow]Tavily API key: Not found "
                "(live web search disabled)[/yellow]"
            )

    return valid


# ============================================================
# OPENAI-COMPATIBLE GROQ CLIENT
# ============================================================

def get_openai_client() -> OpenAI:
    """
    Create an OpenAI client configured to use Groq.
    """

    if not GROQ_API_KEY:

        raise ValueError(
            "GROQ_API_KEY is missing. "
            "Please set it in your .env file."
        )

    return OpenAI(
        base_url=GROQ_BASE_URL,
        api_key=GROQ_API_KEY,
    )


# ============================================================
# SWARM CLIENT
# ============================================================

def get_swarm_client() -> Swarm:
    """
    Return a GroqSwarm instance backed by Groq.
    """

    client = get_openai_client()

    return GroqSwarm(
        client=client
    )


# ============================================================
# TEST CONFIGURATION
# ============================================================

if __name__ == "__main__":

    console.print(
        "\n[bold cyan]Antigravity AI Configuration[/bold cyan]\n"
    )

    if validate_config():

        console.print(
            "[bold green]✓ Configuration loaded successfully.[/bold green]"
        )

        console.print(
            f"Model: {MODEL_NAME}"
        )

        console.print(
            f"Base URL: {GROQ_BASE_URL}"
        )

        console.print(
            "API Key: "
            + ("Loaded" if GROQ_API_KEY else "Missing")
        )

    else:

        console.print(
            "[bold red]✗ Configuration validation failed.[/bold red]"
        )