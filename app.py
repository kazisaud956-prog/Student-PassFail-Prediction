from flask import Flask, render_template_string, request, send_file
import subprocess
import sys
import os
import tempfile

app = Flask(__name__)

# ---------------------------------------------------------
# HTML TEMPLATE
# ---------------------------------------------------------

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>Swarm Research AI</title>

    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: Arial, Helvetica, sans-serif;
            background: #080b14;
            color: #ffffff;
            min-height: 100vh;
        }

        .navbar {
            height: 70px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 7%;
            background: #0d1220;
            border-bottom: 1px solid #20283a;
        }

        .logo {
            font-size: 23px;
            font-weight: 700;
            color: #ffffff;
        }

        .logo span {
            color: #6c63ff;
        }

        .status {
            font-size: 13px;
            color: #72e6a5;
        }

        .status::before {
            content: "";
            display: inline-block;
            width: 8px;
            height: 8px;
            background: #42d98a;
            border-radius: 50%;
            margin-right: 7px;
        }

        .hero {
            text-align: center;
            padding: 70px 20px 40px;
        }

        .badge {
            display: inline-block;
            padding: 8px 15px;
            border: 1px solid #363e59;
            border-radius: 30px;
            color: #9ea7c0;
            font-size: 13px;
            margin-bottom: 22px;
        }

        h1 {
            font-size: 52px;
            line-height: 1.1;
            margin-bottom: 18px;
        }

        h1 span {
            color: #6c63ff;
        }

        .subtitle {
            max-width: 700px;
            margin: auto;
            color: #9ca5bd;
            font-size: 17px;
            line-height: 1.7;
        }

        .container {
            width: 90%;
            max-width: 1050px;
            margin: 30px auto 70px;
        }

        .research-card {
            background: #101522;
            border: 1px solid #252d41;
            border-radius: 18px;
            padding: 28px;
            box-shadow: 0 15px 50px rgba(0,0,0,0.25);
        }

        label {
            display: block;
            margin-bottom: 12px;
            font-weight: 600;
        }

        textarea {
            width: 100%;
            min-height: 150px;
            resize: vertical;
            background: #080c16;
            color: white;
            border: 1px solid #30394f;
            border-radius: 12px;
            padding: 17px;
            font-size: 15px;
            outline: none;
        }

        textarea:focus {
            border-color: #6c63ff;
        }

        .button-row {
            margin-top: 18px;
            display: flex;
            gap: 12px;
            flex-wrap: wrap;
        }

        button {
            border: none;
            border-radius: 10px;
            padding: 13px 24px;
            font-size: 15px;
            font-weight: 600;
            cursor: pointer;
            background: #6c63ff;
            color: white;
        }

        button:hover {
            background: #584ff0;
        }

        .clear {
            background: #20283a;
        }

        .result {
            margin-top: 25px;
            background: #080c16;
            border: 1px solid #252d41;
            border-radius: 14px;
            padding: 25px;
        }

        .result h2 {
            margin-bottom: 15px;
            font-size: 20px;
        }

        pre {
            white-space: pre-wrap;
            word-wrap: break-word;
            color: #d7dcef;
            line-height: 1.7;
            font-family: Consolas, monospace;
            font-size: 14px;
        }

        .error {
            color: #ff7c7c;
        }

        .features {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 18px;
            margin-top: 25px;
        }

        .feature {
            background: #101522;
            border: 1px solid #252d41;
            border-radius: 15px;
            padding: 23px;
        }

        .feature-icon {
            font-size: 25px;
            margin-bottom: 12px;
        }

        .feature h3 {
            margin-bottom: 8px;
        }

        .feature p {
            color: #929bb2;
            font-size: 14px;
            line-height: 1.6;
        }

        footer {
            text-align: center;
            padding: 25px;
            color: #687189;
            border-top: 1px solid #20283a;
            font-size: 13px;
        }

        @media(max-width: 750px) {
            h1 {
                font-size: 38px;
            }

            .features {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>

<body>

<nav class="navbar">
    <div class="logo">
        Swarm<span>Research</span> AI
    </div>

    <div class="status">
        AI System Ready
    </div>
</nav>


<section class="hero">

    <div class="badge">
        Multi-Agent Research Intelligence
    </div>

    <h1>
        Research Smarter with<br>
        <span>Swarm AI</span>
    </h1>

    <p class="subtitle">
        Ask a research question and let your AI agent system
        analyze, investigate, organize and generate meaningful results.
    </p>

</section>


<div class="container">

    <div class="research-card">

        <form method="POST" action="/research">

            <label for="query">
                What would you like to research?
            </label>

            <textarea
                id="query"
                name="query"
                placeholder="Example: Research the impact of artificial intelligence on education..."
                required
            >{{ query }}</textarea>

            <div class="button-row">

                <button type="submit">
                    🔍 Start Research
                </button>

                <button
                    type="button"
                    class="clear"
                    onclick="document.getElementById('query').value='';"
                >
                    Clear
                </button>

            </div>

        </form>


        {% if result %}

        <div class="result">

            <h2>📑 Research Result</h2>

            <pre>{{ result }}</pre>

        </div>

        {% endif %}


        {% if error %}

        <div class="result">

            <h2>⚠️ Error</h2>

            <pre class="error">{{ error }}</pre>

        </div>

        {% endif %}

    </div>


    <div class="features">

        <div class="feature">

            <div class="feature-icon">🤖</div>

            <h3>Multi-Agent AI</h3>

            <p>
                Multiple specialized agents can collaborate
                to analyze complex research questions.
            </p>

        </div>


        <div class="feature">

            <div class="feature-icon">🔎</div>

            <h3>Deep Research</h3>

            <p>
                Research workflows can gather information,
                analyze it and produce structured results.
            </p>

        </div>


        <div class="feature">

            <div class="feature-icon">📄</div>

            <h3>Report Generation</h3>

            <p>
                Connect the application with your existing
                PDF generator to create professional reports.
            </p>

        </div>

    </div>

</div>


<footer>
    Swarm Research AI • Multi-Agent Intelligence Platform
</footer>

</body>
</html>
"""


# ---------------------------------------------------------
# RUN MAIN.PY
# ---------------------------------------------------------

def run_research(query):
    """
    Sends the research query to main.py.

    This version assumes main.py accepts the query through
    standard input using input().
    """

    try:

        process = subprocess.run(
            [sys.executable, "main.py"],
            input=query + "\n",
            text=True,
            capture_output=True,
            timeout=300
        )

        if process.returncode != 0:

            error = process.stderr.strip()

            if not error:
                error = "main.py exited with an error."

            return None, error

        result = process.stdout.strip()

        if not result:
            result = "Research completed, but no output was returned."

        return result, None

    except subprocess.TimeoutExpired:

        return None, "Research timed out after 5 minutes."

    except Exception as e:

        return None, str(e)


# ---------------------------------------------------------
# HOME PAGE
# ---------------------------------------------------------

@app.route("/", methods=["GET"])
def home():

    return render_template_string(
        HTML,
        query="",
        result=None,
        error=None
    )


# ---------------------------------------------------------
# RESEARCH ROUTE
# ---------------------------------------------------------

@app.route("/research", methods=["POST"])
def research():

    query = request.form.get("query", "").strip()

    if not query:

        return render_template_string(
            HTML,
            query="",
            result=None,
            error="Please enter a research question."
        )

    result, error = run_research(query)

    return render_template_string(
        HTML,
        query=query,
        result=result,
        error=error
    )


# ---------------------------------------------------------
# APPLICATION START
# ---------------------------------------------------------

if __name__ == "__main__":

    print("=" * 60)
    print("       SWARM RESEARCH AI")
    print("=" * 60)
    print()
    print("Application running at:")
    print("http://127.0.0.1:5000")
    print()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )