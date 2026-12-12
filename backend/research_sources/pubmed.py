
import requests
import xml.etree.ElementTree as ET

BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"


def search_pubmed(query: str, max_results: int = 10):
    """
    Search PubMed and return research paper information.
    """

    if not query.strip():
        return []

    # 1. Search PubMed for matching paper IDs
    search_url = BASE_URL + "esearch.fcgi"

    search_params = {
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "retmode": "json"
    }

    search_response = requests.get(
        search_url,
        params=search_params,
        timeout=30
    )
    search_response.raise_for_status()

    search_data = search_response.json()
    paper_ids = search_data.get(
        "esearchresult", {}
    ).get("idlist", [])

    if not paper_ids:
        return []

    # 2. Fetch details for the returned paper IDs
    fetch_url = BASE_URL + "efetch.fcgi"

    fetch_params = {
        "db": "pubmed",
        "id": ",".join(paper_ids),
        "retmode": "xml"
    }

    fetch_response = requests.get(
        fetch_url,
        params=fetch_params,
        timeout=30
    )
    fetch_response.raise_for_status()

    # 3. Parse PubMed XML response
    root = ET.fromstring(fetch_response.content)

    papers = []

    for article in root.findall(".//PubmedArticle"):

        medline = article.find("MedlineCitation")
        if medline is None:
            continue

        article_data = medline.find("Article")
        if article_data is None:
            continue

        # Extract PMID
        pmid_element = medline.find("PMID")
        pmid = (
            pmid_element.text
            if pmid_element is not None
            else ""
        )

        # Extract title
        title_element = article_data.find("ArticleTitle")
        title = (
            "".join(title_element.itertext()).strip()
            if title_element is not None
            else "Title not available"
        )

        # Extract abstract and preserve section headings
        abstract_parts = []

        for part in article_data.findall(
            "Abstract/AbstractText"
        ):
            text = "".join(part.itertext()).strip()

            if text:
                label = (
                    part.attrib.get("Label")
                    or part.attrib.get("NlmCategory")
                )

                if label:
                    abstract_parts.append(f"{label}: {text}")
                else:
                    abstract_parts.append(text)

        abstract = " ".join(abstract_parts)

        if not abstract:
            abstract = "Abstract not available."

        # Extract authors
        authors = []

        author_list = article_data.find("AuthorList")

        if author_list is not None:
            for author in author_list.findall("Author"):

                collective = author.find("CollectiveName")

                if collective is not None and collective.text:
                    authors.append(collective.text)
                    continue

                last = author.findtext("LastName", "")
                first = author.findtext("ForeName", "")

                full_name = f"{first} {last}".strip()

                if full_name:
                    authors.append(full_name)

        # Extract publication year
        year = "Year not available"

        pub_date = article_data.find(
            "Journal/JournalIssue/PubDate"
        )

        if pub_date is not None:
            year = pub_date.findtext(
                "Year",
                "Year not available"
            )

            if year == "Year not available":
                medline_date = pub_date.findtext("MedlineDate")

                if medline_date:
                    import re

                    year_match = re.search(
                        r"\b(19|20)\d{2}\b",
                        medline_date
                    )

                    if year_match:
                        year = year_match.group(0)

        # Extract PubMed publication types
        publication_types = []

        publication_type_list = article_data.find(
            "PublicationTypeList"
        )

        if publication_type_list is not None:
            for publication_type in publication_type_list.findall(
                "PublicationType"
            ):
                if publication_type.text:
                    publication_types.append(
                        publication_type.text.strip()
                    )

        # Add paper information
        papers.append({
            "pmid": pmid,
            "title": title,
            "authors": authors,
            "year": year,
            "abstract": abstract,
            "publication_types": publication_types,
            "source": "PubMed",
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
        })

    return papers
