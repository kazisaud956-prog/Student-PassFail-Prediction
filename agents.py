from swarm import Agent
from config import get_swarm_client, MODEL_NAME
from tools import perform_web_search


# ============================================================
# SWARM AGENTS
# ============================================================

research_agent = Agent(
    name="Research Agent",
    instructions=(
        "You are an expert technical and academic researcher. "
        "Your task is to conduct deep, comprehensive research on the given topic "
        "using any provided context. "
        "Structure your output with key subtopics, technical explanations, "
        "important facts, current trends, and useful data points. "
        "Be accurate and avoid unnecessary repetition. "
        "Return text only."
    ),
    model=MODEL_NAME,
)


summarizer_agent = Agent(
    name="Summarizer Agent",
    instructions=(
        "You are a synthesis and summarization specialist. "
        "Analyze the research findings and produce a clear, structured summary. "
        "Focus on the most important facts, concepts, findings, and insights. "
        "Remove unnecessary repetition. "
        "Return text only."
    ),
    model=MODEL_NAME,
)


fact_checker_agent = Agent(
    name="Fact Checker Agent",
    instructions=(
        "You are a rigorous fact-checker and analytical reviewer. "
        "Evaluate the research and summary for factual consistency, "
        "logical accuracy, assumptions, limitations, and uncertainties. "
        "Clearly distinguish reliable information from claims that may require "
        "additional verification. "
        "Return text only."
    ),
    model=MODEL_NAME,
)


report_generator_agent = Agent(
    name="Report Generator Agent",
    instructions=(
        "You are a senior technical writer and report compiler. "
        "Create a professional, publication-quality Markdown report using "
        "the supplied research, summary, and fact-check information. "
        "Use a clear title, section headings, bullet points, bold emphasis, "
        "important findings, and a conclusion. "
        "Avoid unnecessary repetition. "
        "Return only the final Markdown report."
    ),
    model=MODEL_NAME,
)


# ============================================================
# RESEARCH AGENT
# ============================================================

def run_research_agent(topic: str, search_context: str = "") -> str:
    """Execute the Research Agent via Swarm."""

    swarm = get_swarm_client()

    prompt = (
        f"Topic: {topic}\n\n"
        f"Search Context:\n{search_context}\n\n"
        "Please perform thorough research on this topic. "
        "Provide accurate and well-structured information."
    )

    response = swarm.run(
        agent=research_agent,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
    )

    return response.messages[-1]["content"]


# ============================================================
# SUMMARIZER AGENT
# ============================================================

def run_summarizer_agent(research_text: str) -> str:
    """Execute the Summarizer Agent via Swarm."""

    swarm = get_swarm_client()

    # Limit input size to avoid unnecessarily large requests.
    research_text = research_text[:12000]

    prompt = (
        "Please summarize the following research findings.\n\n"
        "Focus on the most important facts, concepts, findings, "
        "and useful insights. Remove unnecessary repetition.\n\n"
        "### RESEARCH FINDINGS\n"
        f"{research_text}"
    )

    response = swarm.run(
        agent=summarizer_agent,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
    )

    return response.messages[-1]["content"]


# ============================================================
# FACT CHECKER AGENT
# ============================================================

def run_fact_checker(
    research_text: str,
    summary_text: str
) -> str:
    """Execute the Fact Checker Agent via Swarm."""

    swarm = get_swarm_client()

    # Keep the request comfortably sized.
    research_text = research_text[:9000]
    summary_text = summary_text[:5000]

    prompt = (
        "Please verify the accuracy, logical consistency, "
        "assumptions, and limitations in the following materials.\n\n"

        "### RESEARCH FINDINGS\n"
        f"{research_text}\n\n"

        "### SUMMARY\n"
        f"{summary_text}\n\n"

        "Identify reliable information, possible uncertainties, "
        "limitations, and claims that may require verification."
    )

    response = swarm.run(
        agent=fact_checker_agent,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
    )

    return response.messages[-1]["content"]


# ============================================================
# REPORT GENERATOR AGENT
# ============================================================

def run_report_generator(
    topic: str,
    research_text: str,
    summary_text: str,
    fact_text: str
) -> str:
    """Execute the Report Generator Agent via Swarm."""

    swarm = get_swarm_client()

    # ========================================================
    # IMPORTANT:
    # Groq currently reports an 8,000 TPM limit for this key.
    # Keep the final request comfortably below that limit.
    # ========================================================

    max_research_chars = 7000
    max_summary_chars = 4000
    max_fact_chars = 4000

    research_text = research_text[:max_research_chars]
    summary_text = summary_text[:max_summary_chars]
    fact_text = fact_text[:max_fact_chars]

    prompt = (
        f"Create a professional Markdown report about: "
        f"'{topic}'.\n\n"

        "Use the following information as the source material.\n\n"

        "### RESEARCH FINDINGS\n"
        f"{research_text}\n\n"

        "### EXECUTIVE SUMMARY\n"
        f"{summary_text}\n\n"

        "### FACT CHECK & ANALYSIS\n"
        f"{fact_text}\n\n"

        "Structure the final report with:\n"
        "1. Title\n"
        "2. Introduction\n"
        "3. Definition / Overview\n"
        "4. Key Concepts\n"
        "5. Detailed Explanation\n"
        "6. Important Findings\n"
        "7. Fact-Checked Insights\n"
        "8. Applications or Examples\n"
        "9. Advantages and Limitations\n"
        "10. Conclusion\n\n"

        "Use clean Markdown formatting with headings, "
        "bullet points, and bold emphasis where appropriate. "
        "Do not unnecessarily repeat information. "
        "Return only the final Markdown report."
    )

    response = swarm.run(
        agent=report_generator_agent,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
    )

    return response.messages[-1]["content"]