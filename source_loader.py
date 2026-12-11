import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse


def load_article(url):
    """
    Download a public article webpage and extract its title and text.

    Returns a dictionary containing:
    - title
    - url
    - text
    """

    # Check that the supplied URL is valid and uses HTTP or HTTPS.
    parsed_url = urlparse(url)

    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        raise ValueError("Please enter a valid public article URL.")

    # Download the webpage.
    try:
        response = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0 (compatible; AI-Text-Inspector/1.0)"},
            timeout=20
        )
        response.raise_for_status()

    except requests.RequestException as error:
        raise RuntimeError(f"Could not retrieve the webpage: {error}")

    # Parse the webpage's HTML.
    soup = BeautifulSoup(response.text, "html.parser")

    # Extract the page title.
    title_tag = soup.find("h1")

    if title_tag:
        title = title_tag.get_text(" ", strip=True)
    elif soup.title:
        title = soup.title.get_text(" ", strip=True)
    else:
        title = "Untitled article"

    # Remove elements that are not normally part of the article.
    unwanted_elements = [
        "script", "style", "nav", "footer", "header",
        "aside", "form", "button", "iframe"
    ]

    for element_name in unwanted_elements:
        for element in soup.find_all(element_name):
            element.decompose()

    # Prefer the article or main content area.
    article_content = soup.find("article")

    if not article_content:
        article_content = soup.find("main")

    if not article_content:
        article_content = soup.body

    if not article_content:
        raise ValueError("No readable webpage content was found.")

    # Keep headings and paragraphs to preserve the article's structure.
    text_elements = article_content.find_all(
        ["h1", "h2", "h3", "p"]
    )

    article_text = "\n\n".join(
        element.get_text(" ", strip=True)
        for element in text_elements
        if element.get_text(" ", strip=True)
    )

    if not article_text.strip():
        raise ValueError("The webpage contains no usable article text.")

    return {
        "title": title,
        "url": url,
        "text": article_text
    }
