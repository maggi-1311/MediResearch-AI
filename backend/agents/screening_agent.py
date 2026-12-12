
import re

def screen_papers(query, papers):
    # Remove common words that do not help identify a topic
    stop_words = {
        "the", "is", "in", "of", "and", "or",
        "for", "to", "a", "an", "with", "on"
    }

    keywords = [
        word for word in re.findall(r"\b[a-zA-Z0-9]+\b", query.lower())
        if word not in stop_words
    ]

    relevant_papers = []
    excluded_papers = []

    for paper in papers:
        title = paper.get("title", "").lower()
        abstract = paper.get("abstract", "").lower()
        text = title + " " + abstract

        matched_keywords = [
            word for word in keywords if word in text
        ]

        # Require every search keyword to match
        is_relevant = (
            len(keywords) > 0
            and len(matched_keywords) == len(keywords)
        )

        screened_paper = {
            **paper,
            "matched_keywords": matched_keywords,
            "relevance": "Relevant" if is_relevant else "Not relevant"
        }

        if is_relevant:
            relevant_papers.append(screened_paper)
        else:
            excluded_papers.append(screened_paper)

    return {
        "relevant_papers": relevant_papers,
        "excluded_papers": excluded_papers,
        "total_screened": len(papers)
    }
