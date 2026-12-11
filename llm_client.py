
import json
import os

from dotenv import load_dotenv
from openai import OpenAI

# Load the API key from the local .env file.
load_dotenv()


def call_llm(system_prompt, user_prompt, mock=True):
    """
    Send prompts to an LLM.

    Mock mode returns simulated output without an API call.
    Live mode sends the prompts to OpenAI.
    """

    if mock:
        print("MOCK MODE: No external LLM API was called.")

        mock_response = {
            "criteria": [
                {
                    "name": "Formality and conversational style",
                    "score": 2,
                    "explanation": "Sample assessment: the writing uses a generally professional tone with some conversational phrasing.",
                    "evidence": []
                },
                {
                    "name": "Sentence and paragraph variation",
                    "score": 2,
                    "explanation": "Sample assessment: sentence and paragraph lengths show some variation.",
                    "evidence": []
                },
                {
                    "name": "Repetitive and formulaic wording",
                    "score": 1,
                    "explanation": "Sample assessment: limited repetitive phrasing is observed.",
                    "evidence": []
                },
                {
                    "name": "Emotional tone",
                    "score": 3,
                    "explanation": "Sample assessment: the language is consistently positive and promotional.",
                    "evidence": []
                },
                {
                    "name": "Personal and temporal references",
                    "score": 3,
                    "explanation": "Sample assessment: there are relatively few personal references.",
                    "evidence": []
                }
            ],
            "overall_observation": "This is simulated output for application testing, not an actual analysis of the article.",
            "limitations": [
                "This is a mock response.",
                "It does not establish whether the article was written by AI."
            ]
        }

        return json.dumps(mock_response, indent=2)

    # Live OpenAI mode.
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "OpenAI API key not found. Check your local .env file."
        )

    client = OpenAI(api_key=api_key)

    response = client.chat.completions.create(
        model="gpt-6-luna",
        reasoning_effort="medium",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        response_format={"type": "json_object"}
    )

    return response.choices[0].message.content
