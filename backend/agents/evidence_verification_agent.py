
def verify_evidence(paper_comparisons):
    verified_papers = []
    all_warnings = []

    for paper in paper_comparisons:

        warnings = []
        missing_fields = []

        pmid = paper.get("pmid")
        title = paper.get("title")
        url = paper.get("url")

        # 1. Check paper identification
        if not pmid:
            warnings.append("PubMed ID is missing.")

        if not title:
            warnings.append("Paper title is missing.")

        # 2. Check PubMed source link
        if not url or "pubmed.ncbi.nlm.nih.gov" not in url:
            warnings.append("PubMed source link is missing or invalid.")

        # 3. Check research information
        required_fields = [
            "study_design",
            "sample_size",
            "objective",
            "methodology",
            "results",
            "limitations"
        ]

        unavailable_phrases = [
            "not stated",
            "not identified",
            "not available",
            "not clearly stated",
            "abstract not available",
            "cannot assess"
        ]

        for field in required_fields:

            value = paper.get(field)

            if not value:
                missing_fields.append(field)
                continue

            if isinstance(value, str):
                if any(
                    phrase in value.lower()
                    for phrase in unavailable_phrases
                ):
                    missing_fields.append(field)

        # 4. Determine evidence completeness
        if not pmid or not title or not url:
            status = "Source information incomplete"

        elif missing_fields:
            status = "Partially complete - manual review required"

        else:
            status = "Information complete - source review required"

        # 5. Store verification result
        result = {
            "pmid": pmid,
            "title": title,
            "url": url,
            "evidence_status": status,
            "missing_fields": missing_fields,
            "warnings": warnings
        }

        verified_papers.append(result)

        for warning in warnings:
            all_warnings.append(
                f"PMID {pmid or 'Unknown'}: {warning}"
            )

        for field in missing_fields:
            all_warnings.append(
                f"PMID {pmid or 'Unknown'}: {field} information is missing or unavailable."
            )

    # 6. Generate verification summary
    total = len(verified_papers)

    complete = sum(
        1 for paper in verified_papers
        if paper["evidence_status"].startswith("Information complete")
    )

    return {
        "total_papers_checked": total,
        "complete_papers": complete,
        "papers_needing_review": total - complete,
        "overall_status": (
            "Review required"
            if all_warnings
            else "No completeness warnings found"
        ),
        "verified_papers": verified_papers,
        "evidence_warnings": all_warnings
    }
