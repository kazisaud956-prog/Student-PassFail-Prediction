import os
import sys
import time
import argparse
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.prompt import Prompt
from rich.progress import Progress, SpinnerColumn, TextColumn

from config import validate_config, MODEL_NAME
from tools import perform_web_search
from agents import (
    run_research_agent,
    run_summarizer_agent,
    run_fact_checker,
    run_report_generator,
)
from pdf_generator import markdown_to_pdf

console = Console()
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')


def display_welcome_banner():
    """Display a Rich welcome panel."""
    banner_text = (
        "[bold cyan]AI Research Assistant[/bold cyan]\n"
        "[dim]Powered by OpenAI Swarm & Groq API[/dim]\n\n"
        f"[green]Model:[/green] {MODEL_NAME}\n"
        "[green]Workflow:[/green] Web Search -> Research -> Summarizer -> Fact Checker -> Report Generator"
    )
    console.print(Panel(banner_text, border_style="cyan", title="Antigravity AI Research Suite"))


def sanitize_filename(name: str) -> str:
    """Sanitize topic string for safe file path creation."""
    clean = "".join(c if c.isalnum() or c in (" ", "_", "-") else "" for c in name)
    return clean.strip().replace(" ", "_").lower()[:30]


def main():
    display_welcome_banner()

    # Validate configuration before running
    if not validate_config():
        sys.exit(1)

    # CLI Arguments or Interactive Prompt
    parser = argparse.ArgumentParser(description="AI Research Assistant")
    parser.add_argument("--topic", type=str, help="Research topic")
    args = parser.parse_args()

    topic = args.topic
    if not topic:
        topic = Prompt.ask("\n[bold yellow]Enter the research topic or question[/bold yellow]")

    if not topic.strip():
        console.print("[bold red]Topic cannot be empty. Exiting.[/bold red]")
        sys.exit(1)

    console.print(f"\n[bold green]Starting research workflow for:[/bold green] [bold white]'{topic}'[/bold white]\n")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    topic_slug = sanitize_filename(topic) or "research"
    os.makedirs("outputs", exist_ok=True)

    md_filename = f"outputs/report_{topic_slug}_{timestamp}.md"
    pdf_filename = f"outputs/report_{topic_slug}_{timestamp}.pdf"

    # Step 0: Perform Web Search (Optional Tavily)
    search_context = ""
    with console.status("[bold blue]1/5 Gathering web search context...[/bold blue]", spinner="dots"):
        search_context = perform_web_search(topic)
    console.print("[bold green]✓[/bold green] Web search context collected.")

    # Step 1: Research Agent
    with console.status("[bold blue]2/5 Running Research Agent...[/bold blue]", spinner="dots"):
        research_output = run_research_agent(topic, search_context)
    console.print("[bold green]✓[/bold green] Research Agent complete.")

    # Step 2: Summarizer Agent
    with console.status("[bold blue]3/5 Running Summarizer Agent...[/bold blue]", spinner="dots"):
        summary_output = run_summarizer_agent(research_output)
    console.print("[bold green]✓[/bold green] Summarizer Agent complete.")

    # Step 3: Fact Checker Agent
    with console.status("[bold blue]4/5 Running Fact Checker Agent...[/bold blue]", spinner="dots"):
        fact_output = run_fact_checker(research_output, summary_output)
    console.print("[bold green]✓[/bold green] Fact Checker Agent complete.")

    # Step 4: Report Generator Agent
    with console.status("[bold blue]5/5 Compiling Final Report Generator Agent...[/bold blue]", spinner="dots"):
        final_report_md = run_report_generator(topic, research_output, summary_output, fact_output)
    console.print("[bold green]✓[/bold green] Report Generator Agent complete.")

    # Save Markdown Report
    with open(md_filename, "w", encoding="utf-8") as f:
        f.write(final_report_md)

    # Generate PDF Report
    try:
        markdown_to_pdf(final_report_md, pdf_filename, title=f"Research Report: {topic}")
        pdf_generated = True
    except Exception as e:
        console.print(f"[bold red]PDF Generation warning:[/bold red] {e}")
        pdf_generated = False

    # Render Preview in Terminal
    console.print("\n" + "=" * 80 + "\n")
    console.print(Panel(Markdown(final_report_md), title="Generated Report Preview", border_style="green"))
    console.print("\n" + "=" * 80 + "\n")

    # Summary Result Panel
    result_text = (
        f"[bold green]Research Workflow Completed Successfully![/bold green]\n\n"
        f"[bold]Markdown Report:[/bold] [underline]{os.path.abspath(md_filename)}[/underline]\n"
    )
    if pdf_generated:
        result_text += f"[bold]PDF Report:[/bold] [underline]{os.path.abspath(pdf_filename)}[/underline]"
    else:
        result_text += "[yellow]PDF report generation failed.[/yellow]"

    console.print(Panel(result_text, border_style="bright_green", title="Output Reports"))


if __name__ == "__main__":
    main()
