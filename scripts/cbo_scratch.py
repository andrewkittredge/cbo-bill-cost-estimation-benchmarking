import io

import pandas as pd
import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader

API_KEY = "YOUR_CONGRESS_GOV_API_KEY"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; ResearchBot/1.0)"}


def get_cbo_urls_from_bill(
    congress: int, bill_type: str, bill_number: int
) -> list[dict]:
    """Fetch CBO cost estimate metadata and URLs for a specific bill."""
    url = (
        f"https://api.congress.gov/v3/bill/{congress}/{bill_type.lower()}/{bill_number}"
    )
    resp = requests.get(url, params={"api_key": API_KEY, "format": "json"}, timeout=15)
    resp.raise_for_status()
    bill_data = resp.json().get("bill", {})
    return bill_data.get("cboCostEstimates", [])


def extract_estimate_contents(cbo_url: str) -> dict:
    """Extract narrative text, HTML tables, and PDF text (if present) from a CBO page."""
    resp = requests.get(cbo_url, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    # 1. Extract main HTML body text
    main_content = soup.find("article") or soup.find("main") or soup.body
    for tag in main_content(["script", "style", "nav", "footer"]):
        tag.decompose()
    html_text = "\n".join(
        line.strip()
        for line in main_content.get_text("\n").splitlines()
        if line.strip()
    )

    # 2. Extract HTML budget tables (if rendered in HTML)
    tables = []
    if soup.find("table"):
        try:
            tables = pd.read_html(io.StringIO(resp.text))
        except ValueError:
            tables = []

    # 3. Locate and parse the official PDF (many CBO estimates are PDF-primary)
    pdf_url = None
    pdf_text = ""
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href.lower().endswith(".pdf"):
            pdf_url = href if href.startswith("http") else f"https://www.cbo.gov{href}"
            break

    if pdf_url:
        pdf_resp = requests.get(pdf_url, headers=HEADERS, timeout=20)
        pdf_resp.raise_for_status()
        reader = PdfReader(io.BytesIO(pdf_resp.content))
        pdf_text = "\n".join(page.extract_text() or "" for page in reader.pages)

    return {
        "url": cbo_url,
        "pdf_url": pdf_url,
        "html_text": html_text,
        "pdf_text": pdf_text,
        "tables": tables,
    }


# Example: Look up H.R. 1 in the 119th Congress
estimates = get_cbo_urls_from_bill(congress=119, bill_type="hr", bill_number=1)

for item in estimates:
    print(f"Title: {item.get('title')} | Published: {item.get('pubDate')}")
    content = extract_estimate_contents(item["url"])
    print("PDF URL:", content["pdf_url"])
    print("Tables found:", len(content["tables"]))
    print("Preview:\n", (content["pdf_text"] or content["html_text"])[:1000])
