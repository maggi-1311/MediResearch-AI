
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import requests

from research_sources.pubmed import search_pubmed
from agents.screening_agent import screen_papers
from agents.information_extraction_agent import extract_information
from agents.comparative_analysis_agent import compare_papers
from agents.evidence_verification_agent import verify_evidence
from agents.report_generation_agent import generate_research_report


app = FastAPI(
    title="MediResearch AI",
    description="Medical Research Assistant",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to MediResearch AI",
        "status": "Backend is running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


# 1. PubMed Search API
@app.get("/research/search")
def research_search(
    query: str = Query(..., min_length=2),
    limit: int = Query(10, ge=1, le=50)
):
    try:
        papers = search_pubmed(
            query=query,
            max_results=limit
        )

        return {
            "query": query,
            "total": len(papers),
            "papers": papers
        }

    except requests.RequestException as error:
        raise HTTPException(
            status_code=502,
            detail=f"PubMed API request failed: {error}"
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Research search failed: {error}"
        )


# 2. Paper Screening API
@app.get("/research/screen")
def research_screen(
    query: str = Query(..., min_length=2),
    limit: int = Query(10, ge=1, le=50)
):
    try:
        papers = search_pubmed(
            query=query,
            max_results=limit
        )

        screening_result = screen_papers(
            query=query,
            papers=papers
        )

        return {
            "query": query,
            "total_retrieved": len(papers),
            "total_screened": screening_result["total_screened"],
            "relevant_count": len(screening_result["relevant_papers"]),
            "excluded_count": len(screening_result["excluded_papers"]),
            "relevant_papers": screening_result["relevant_papers"],
            "excluded_papers": screening_result["excluded_papers"]
        }

    except requests.RequestException as error:
        raise HTTPException(
            status_code=502,
            detail=f"PubMed API request failed: {error}"
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Paper screening failed: {error}"
        )


# 3. Information Extraction API
@app.get("/research/extract")
def research_extract(
    query: str = Query(..., min_length=2),
    limit: int = Query(10, ge=1, le=50)
):
    try:
        papers = search_pubmed(
            query=query,
            max_results=limit
        )

        screening_result = screen_papers(
            query=query,
            papers=papers
        )

        relevant_papers = screening_result["relevant_papers"]

        extracted_papers = [
            extract_information(paper)
            for paper in relevant_papers
        ]

        return {
            "query": query,
            "total_retrieved": len(papers),
            "total_screened": screening_result["total_screened"],
            "relevant_count": len(relevant_papers),
            "extracted_count": len(extracted_papers),
            "extracted_papers": extracted_papers
        }

    except requests.RequestException as error:
        raise HTTPException(
            status_code=502,
            detail=f"PubMed API request failed: {error}"
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Information extraction failed: {error}"
        )


# 4. Comparative Analysis API
@app.get("/research/compare")
def research_compare(
    query: str = Query(..., min_length=2),
    limit: int = Query(3, ge=1, le=10)
):
    try:
        papers = search_pubmed(
            query=query,
            max_results=limit
        )

        screening_result = screen_papers(
            query=query,
            papers=papers
        )

        relevant_papers = screening_result["relevant_papers"]

        comparison_result = compare_papers(
            query=query,
            papers=relevant_papers
        )

        return {
            "query": query,
            "total_retrieved": len(papers),
            "total_screened": screening_result["total_screened"],
            "relevant_count": len(relevant_papers),
            "extracted_count": 0,
            "comparison_method": "Python-based comparison",
            "comparative_analysis": comparison_result
        }

    except requests.RequestException as error:
        raise HTTPException(
            status_code=502,
            detail=f"PubMed API request failed: {error}"
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Comparative analysis failed: {error}"
        )


# 5. Evidence Verification API
@app.get("/research/verify")
def research_verify(
    query: str = Query(..., min_length=2),
    limit: int = Query(3, ge=1, le=10)
):
    try:
        # Step 1: Retrieve papers
        papers = search_pubmed(
            query=query,
            max_results=limit
        )

        # Step 2: Screen papers
        screening_result = screen_papers(
            query=query,
            papers=papers
        )

        relevant_papers = screening_result["relevant_papers"]

        # Step 3: Compare relevant papers
        comparison_result = compare_papers(
            query=query,
            papers=relevant_papers
        )

        # Step 4: Verify comparison information
        verification_result = verify_evidence(
            comparison_result["paper_comparisons"]
        )

        # Step 5: Return complete results
        return {
            "query": query,
            "total_retrieved": len(papers),
            "total_screened": screening_result["total_screened"],
            "relevant_count": len(relevant_papers),
            "comparative_analysis": comparison_result,
            "evidence_verification": verification_result
        }

    except requests.RequestException as error:
        raise HTTPException(
            status_code=502,
            detail=f"PubMed API request failed: {error}"
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Evidence verification failed: {error}"
        )


# 6. Research Report Generation API
@app.get("/research/report")
def research_report(
    query: str = Query(..., min_length=2),
    limit: int = Query(5, ge=1, le=10)
):
    try:
        # Step 1: Retrieve papers
        papers = search_pubmed(
            query=query,
            max_results=limit
        )

        # Step 2: Screen papers
        screening_result = screen_papers(
            query=query,
            papers=papers
        )

        relevant_papers = screening_result["relevant_papers"]

        # Step 3: Comparative analysis
        comparison_result = compare_papers(
            query=query,
            papers=relevant_papers
        )

        # Step 4: Evidence verification
        verification_result = verify_evidence(
            comparison_result["paper_comparisons"]
        )

        # Step 5: Screening statistics
        screening_stats = {
            "total_retrieved": len(papers),
            "screened": screening_result["total_screened"],
            "relevant": len(relevant_papers),
            "excluded": len(screening_result["excluded_papers"])
        }

        # Step 6: Generate PDF report
        report_result = generate_research_report(
            query=query,
            screening_stats=screening_stats,
            comparative_analysis=comparison_result,
            evidence_verification=verification_result
        )

        # Step 7: Return downloadable PDF
        return FileResponse(
            path=report_result["file_path"],
            media_type="application/pdf",
            filename=report_result["filename"]
        )

    except requests.RequestException as error:
        raise HTTPException(
            status_code=502,
            detail=f"PubMed API request failed: {error}"
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Report generation failed: {error}"
        )
