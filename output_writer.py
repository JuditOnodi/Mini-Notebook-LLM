
import json
import re
from datetime import datetime
from pathlib import Path


def save_assessment(article, assessment, total_score, percentage, mock=True):
    """
    Save the assessment as Markdown and JSON files.

    The report identifies whether the assessment used mock mode
    or the live OpenAI API.
    """

    # Create the output folder if it does not exist.
    output_folder = Path("output")
    output_folder.mkdir(exist_ok=True)

    # Create a safe filename based on the article title.
    safe_title = re.sub(
        r"[^a-zA-Z0-9]+",
        "_",
        article["title"]
    ).strip("_").lower()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{safe_title}_{timestamp}"

    # Identify the assessment mode.
    if mock:
        assessment_mode = "MOCK - simulated output"
        markdown_mode = "MOCK — SIMULATED OUTPUT"
        disclaimer = (
            "This report contains simulated mock output. It is not a genuine "
            "linguistic assessment of the article."
        )
    else:
        assessment_mode = "LIVE - OpenAI API"
        markdown_mode = "LIVE — OPENAI API"
        disclaimer = (
            "This report was generated using the OpenAI API. "
            "The findings are linguistic observations, not proof of AI authorship."
        )

    # Prepare the complete report data.
    report_data = {
        "article": {
            "title": article["title"],
            "url": article["url"],
            "characters": len(article["text"]),
            "words": len(article["text"].split())
        },
        "assessment": assessment,
        "total_score": total_score,
        "maximum_score": 20,
        "linguistic_indicator_percentage": round(percentage, 1),
        "assessment_mode": assessment_mode
    }

    # Save the JSON report.
    json_path = output_folder / f"{filename}.json"

    json_path.write_text(
        json.dumps(report_data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    # Build the Markdown report.
    markdown = [
        "# AI-Writing Assessment Report",
        "",
        f"**ASSESSMENT MODE: {markdown_mode}**",
        "",
        "## Article information",
        "",
        f"- **Title:** {article['title']}",
        f"- **URL:** {article['url']}",
        f"- **Characters extracted:** {len(article['text'])}",
        f"- **Words extracted:** {len(article['text'].split())}",
        "",
        "## Assessment results",
        "",
        f"**Total score: {total_score}/20**",
        "",
        f"**Linguistic indicator score: {percentage:.1f}%**",
        ""
    ]

    for criterion in assessment["criteria"]:
        markdown.extend([
            f"### {criterion['name']}",
            "",
            f"**Score:** {criterion['score']}/4",
            "",
            criterion["explanation"],
            ""
        ])

        for evidence in criterion["evidence"]:
            markdown.extend([
                f"> {evidence['quote']}",
                "",
                f"**Why it is relevant:** {evidence['reason']}",
                ""
            ])

    markdown.extend([
        "## Overall observation",
        "",
        assessment["overall_observation"],
        "",
        "## Limitations",
        ""
    ])

    for limitation in assessment["limitations"]:
        markdown.append(f"- {limitation}")

    markdown.extend([
        "",
        "## Important disclaimer",
        "",
        "This percentage represents the strength of linguistic indicators "
        "associated with AI-generated writing. It is not proof of AI authorship "
        "or a probability that the article was written by AI.",
        "",
        disclaimer
    ])

    # Save the Markdown report.
    markdown_path = output_folder / f"{filename}.md"

    markdown_path.write_text(
        "\n".join(markdown),
        encoding="utf-8"
    )

    return markdown_path, json_path
