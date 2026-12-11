
import json

from source_loader import load_article
from prompt_builder import build_assessment_prompt
from llm_client import call_llm
from output_writer import save_assessment


# Keep True to use simulated responses without API costs.
# Change to False only when you deliberately want a live OpenAI assessment.
USE_MOCK = True


EXPECTED_CRITERIA = [
    "Formality and conversational style",
    "Sentence and paragraph variation",
    "Repetitive and formulaic wording",
    "Emotional tone",
    "Personal and temporal references"
]


def validate_assessment(assessment):
    """Check that the assessment follows our agreed rubric."""

    if not isinstance(assessment, dict):
        raise ValueError("The assessment must be a JSON object.")

    criteria = assessment.get("criteria")

    if not isinstance(criteria, list) or len(criteria) != 5:
        raise ValueError("The assessment must contain exactly five criteria.")

    for index, criterion in enumerate(criteria):
        if not isinstance(criterion, dict):
            raise ValueError("A criterion has an invalid structure.")

        if criterion.get("name") != EXPECTED_CRITERIA[index]:
            raise ValueError("The criteria are missing or in the wrong order.")

        score = criterion.get("score")

        if type(score) is not int or not 0 <= score <= 4:
            raise ValueError("Each criterion score must be an integer from 0 to 4.")

        if not isinstance(criterion.get("explanation"), str):
            raise ValueError("A criterion explanation is missing.")

        if not isinstance(criterion.get("evidence"), list):
            raise ValueError("A criterion evidence section is invalid.")

    if not isinstance(assessment.get("overall_observation"), str):
        raise ValueError("The overall observation is missing.")

    if not isinstance(assessment.get("limitations"), list):
        raise ValueError("The limitations section is invalid.")

    return True


def main():
    print("=" * 55)
    print("AI-WRITING ASSESSMENT INSPECTOR")
    print("=" * 55)
    print("Enter a public article URL to assess its linguistic indicators.")

    if USE_MOCK:
        print("Current mode: MOCK (simulated assessment, not an actual AI analysis)")
    else:
        print("Current mode: LIVE (OpenAI API)")

    print()

    url = input("Enter article URL: ").strip()

    default_task = (
        "Assess this article for linguistic characteristics associated "
        "with AI-generated writing, using the five-criterion rubric."
    )

    task = input(
        "\nEnter your assessment task (or press Enter for the default task): "
    ).strip()

    if not task:
        task = default_task

    try:
        # Step 1: Load the article.
        article = load_article(url)

        print("\nARTICLE SUCCESSFULLY LOADED")
        print("Title:", article["title"])
        print("URL:", article["url"])
        print("Characters:", len(article["text"]))
        print("Words:", len(article["text"].split()))

        # Step 2: Build the prompts using the user's task.
        system_prompt, user_prompt = build_assessment_prompt(
            article["title"],
            article["url"],
            article["text"],
            task
        )

        # Step 3: Display the source context sent to the LLM.
        print("\n" + "=" * 55)
        print("SOURCE CONTEXT SENT FOR ASSESSMENT")
        print("=" * 55)
        print(article["text"])

        # Step 4: Obtain the assessment.
        print("\nGenerating assessment...")
        response = call_llm(
            system_prompt,
            user_prompt,
            mock=USE_MOCK
        )

        # Step 5: Parse and validate the response.
        assessment = json.loads(response)
        validate_assessment(assessment)

        # Step 6: Calculate the percentage in Python.
        total_score = sum(
            criterion["score"] for criterion in assessment["criteria"]
        )

        percentage = (total_score / 20) * 100

        # Step 7: Save the assessment reports.
        markdown_path, json_path = save_assessment(
            article,
            assessment,
            total_score,
            percentage,
            mock=USE_MOCK
        )

        # Step 8: Display the assessment.
        print("\n" + "=" * 55)
        print("ASSESSMENT RESULTS")
        print("=" * 55)

        for criterion in assessment["criteria"]:
            print(f"\n{criterion['name']}")
            print(f"Score: {criterion['score']}/4")
            print(f"Explanation: {criterion['explanation']}")

            for evidence in criterion["evidence"]:
                print("Evidence:", evidence["quote"])
                print("Reason:", evidence["reason"])

        print("\n" + "=" * 55)
        print(f"TOTAL SCORE: {total_score}/20")
        print(f"LINGUISTIC INDICATOR SCORE: {percentage:.1f}%")
        print("=" * 55)

        print("\nOverall observation:")
        print(assessment["overall_observation"])

        print("\nLimitations:")
        for limitation in assessment["limitations"]:
            print("-", limitation)

        print("\nIMPORTANT:")
        print("This percentage represents linguistic indicators only.")
        print("It is not proof of AI authorship or a probability that")
        print("the article was written by AI.")

        if USE_MOCK:
            print("The assessment above is simulated mock output, not a real analysis.")
        else:
            print("The assessment above was generated using the OpenAI API.")

        print("\nREPORTS SAVED")
        print("Markdown:", markdown_path)
        print("JSON:", json_path)

    except (ValueError, RuntimeError, json.JSONDecodeError) as error:
        print("\nERROR:", error)

    except NotImplementedError as error:
        print("\nLLM ERROR:", error)

    except Exception as error:
        print("\nUNEXPECTED ERROR:", error)


if __name__ == "__main__":
    main()
