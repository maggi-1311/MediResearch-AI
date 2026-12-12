
import re


STOPWORDS = {
    "the", "and", "for", "with", "from", "that", "this",
    "were", "was", "are", "is", "in", "on", "of", "to",
    "a", "an", "by", "as", "at", "or", "be", "their",
    "these", "those", "using", "used", "study", "studies",
    "patients", "patient", "among", "into", "than", "which"
}


def identify_study_design(text):
    text = text.lower()

    designs = [
        ("Systematic review and meta-analysis",
         ["systematic review and meta-analysis",
          "systematic review and meta analysis"]),
        ("Randomized controlled trial",
         ["randomized controlled trial",
          "randomised controlled trial"]),
        ("Systematic review", ["systematic review"]),
        ("Meta-analysis", ["meta-analysis", "meta analysis"]),
        ("Case-control study", ["case-control", "case control"]),
        ("Cross-sectional study", ["cross-sectional", "cross sectional"]),
        ("Cohort study", ["cohort study", "cohort analysis"]),
        ("Case report", ["case report"]),
        ("Clinical trial", ["clinical trial"]),
        ("Retrospective study", ["retrospective"]),
        ("Prospective study", ["prospective"])
    ]

    for design, keywords in designs:
        if any(keyword in text for keyword in keywords):
            return design

    return "Not identified from title or abstract"


def identify_sample_size(text):
    patterns = [
        r'\bn\s*=\s*(\d[\d,]*)\b',
        r'\b(\d[\d,]*)\s+(?:patients|participants|subjects|individuals|cases|children|women|men)\b',
        r'\b(?:included|enrolled|recruited)\s+(\d[\d,]*)\s+(?:patients|participants|subjects|individuals|cases)\b'
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group(1).replace(",", "")

    return "Not identified from abstract"


def split_sentences(text):
    if not text:
        return []

    return [
        sentence.strip()
        for sentence in re.split(r'(?<=[.!?])\s+', text.strip())
        if sentence.strip()
    ]


def extract_section(text, headings):
    """
    Extract information when the abstract contains explicit section headings.
    """

    if not text:
        return None

    heading_pattern = (
        r'(?i)\b(' + "|".join(re.escape(h) for h in headings) +
        r')\s*:\s*'
    )

    matches = list(re.finditer(heading_pattern, text))

    if not matches:
        return None

    for index, match in enumerate(matches):
        start = match.end()

        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(text)
        )

        content = text[start:end].strip()

        if content:
            return content

    return None


def extract_by_keywords(sentences, keywords):
    selected = [
        sentence
        for sentence in sentences
        if any(keyword in sentence.lower() for keyword in keywords)
    ]

    if selected:
        return " ".join(selected[:2])

    return None


def extract_objective(text, sentences):
    section = extract_section(
        text,
        ["objective", "objectives", "aim", "aims", "purpose"]
    )

    if section:
        return section

    result = extract_by_keywords(
        sentences,
        ["aimed to", "aim of", "objective", "purpose of",
         "we investigated", "we evaluated", "we assessed"]
    )

    return result or "Not clearly stated in abstract"


def extract_methodology(text, sentences):
    section = extract_section(
        text,
        ["methods", "method", "methodology", "study design"]
    )

    if section:
        return section

    result = extract_by_keywords(
        sentences,
        ["randomized", "randomised", "retrospective",
         "prospective", "we conducted", "we performed",
         "we enrolled", "data were collected",
         "participants were", "patients were included",
         "medical records"]
    )

    return result or "Not clearly stated in abstract"


def extract_results(text, sentences):
    section = extract_section(
        text,
        ["results", "findings", "main findings"]
    )

    if section:
        return section

    result = extract_by_keywords(
        sentences,
        ["results showed", "we found", "was associated",
         "were associated", "significantly", "increased",
         "decreased", "survival", "mortality",
         "confidence interval", "odds ratio",
         "hazard ratio", "p <"]
    )

    return result or "Not clearly stated in abstract"


def extract_limitations(text, sentences):
    section = extract_section(
        text,
        ["limitations", "study limitations", "limitations of the study"]
    )

    if section:
        return section

    result = extract_by_keywords(
        sentences,
        ["limitation", "limited", "small sample",
         "bias", "single-center", "single center",
         "retrospective design", "not generalizable",
         "cannot be generalized"]
    )

    return result or "Not clearly stated in abstract"


def get_keywords(text):
    words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())

    return [
        word for word in words
        if word not in STOPWORDS
    ]


def compare_papers(query, papers):

    if not papers:
        return {
            "query": query,
            "total_papers_compared": 0,
            "executive_summary": "No relevant papers were available for comparison.",
            "similarities": [],
            "differences": [],
            "research_gaps": [],
            "paper_comparisons": [],
            "evidence_warnings": []
        }

    paper_comparisons = []
    keyword_sets = []
    differences = []
    research_gaps = []
    evidence_warnings = []

    for paper in papers:

        title = paper.get("title") or "Title unavailable"
        abstract = paper.get("abstract") or ""
        year = paper.get("year") or "Not available"
        pmid = paper.get("pmid")
        url = paper.get("url")

        combined_text = title + " " + abstract
        sentences = split_sentences(abstract)

        design = identify_study_design(combined_text)
        sample_size = identify_sample_size(abstract)

        keywords = set(get_keywords(combined_text))
        keyword_sets.append(keywords)

        objective = extract_objective(abstract, sentences)
        methodology = extract_methodology(abstract, sentences)
        results = extract_results(abstract, sentences)
        limitations = extract_limitations(abstract, sentences)

        paper_comparisons.append({
            "pmid": pmid,
            "title": title,
            "year": year,
            "study_design": design,
            "sample_size": sample_size,
            "objective": objective,
            "methodology": methodology,
            "results": results,
            "limitations": limitations,
            "url": url
        })

        if not abstract.strip():
            research_gaps.append(
                f"Abstract is unavailable for: {title}"
            )
            evidence_warnings.append(
                f"Detailed comparison is limited because the abstract is missing for: {title}"
            )

        if sample_size == "Not identified from abstract":
            research_gaps.append(
                f"Sample size was not identified in the abstract of: {title}"
            )

        if design == "Not identified from title or abstract":
            evidence_warnings.append(
                f"Study design could not be identified for: {title}"
            )

        for field, value in [
            ("objective", objective),
            ("methodology", methodology),
            ("results", results),
            ("limitations", limitations)
        ]:
            if value.startswith("Not clearly stated"):
                evidence_warnings.append(
                    f"{field.capitalize()} could not be clearly identified for: {title}"
                )

    common_keywords = (
        set.intersection(*keyword_sets)
        if keyword_sets and all(keyword_sets)
        else set()
    )

    similarities = []

    if common_keywords:
        similarities.append(
            "Shared research terms across the papers: "
            + ", ".join(sorted(common_keywords)[:15])
        )
    else:
        similarities.append(
            "No substantial shared keywords were identified across all papers."
        )

    years = set(
        str(paper.get("year"))
        for paper in papers
        if paper.get("year")
    )

    designs = set(
        item["study_design"]
        for item in paper_comparisons
    )

    if len(years) > 1:
        differences.append(
            "The papers have different publication years: "
            + ", ".join(sorted(years))
        )

    if len(designs) > 1:
        differences.append(
            "Identified study designs differ: "
            + ", ".join(sorted(designs))
        )

    if not differences:
        differences.append(
            "No clear differences could be identified from the available metadata."
        )

    executive_summary = (
        f"The system compared {len(papers)} relevant papers for the research "
        f"question '{query}'. The comparison uses PubMed titles, abstracts, "
        "and publication details. Information is extracted using text patterns "
        "and section headings. Missing information is reported rather than invented."
    )

    return {
        "query": query,
        "total_papers_compared": len(papers),
        "executive_summary": executive_summary,
        "similarities": similarities,
        "differences": differences,
        "research_gaps": research_gaps,
        "paper_comparisons": paper_comparisons,
        "evidence_warnings": evidence_warnings
    }
