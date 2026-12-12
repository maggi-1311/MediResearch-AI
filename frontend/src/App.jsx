
import { useState } from "react";

import {
  Activity,
  BookOpen,
  Brain,
  ChartNoAxesCombined,
  FileText,
  FlaskConical,
  LayoutDashboard,
  Search,
  Settings,
  ShieldCheck,
  Microscope,
  ArrowRight,
  Clock3,
  Menu,
  X,
  Sparkles
} from "lucide-react";

import {
  screenResearchPapers,
  compareResearchPapers,
  verifyResearchEvidence,
  downloadResearchReport
} from "./services/api";

import "./App.css";

// Sidebar navigation
const navigation = [
  { name: "Dashboard", icon: LayoutDashboard },
  { name: "Research Workspace", icon: Search },
  { name: "Research Papers", icon: BookOpen },
  { name: "Paper Analysis", icon: ChartNoAxesCombined },
  { name: "Research Gaps", icon: Brain },
  { name: "Reports", icon: FileText }
];

// Sample research topics
const samplePapers = [
  {
    title: "Artificial Intelligence in Breast Cancer Detection",
    journal: "Sample research paper",
    year: "2025",
    tag: "Medical AI"
  },
  {
    title: "Deep Learning Applications in Medical Imaging",
    journal: "Sample research paper",
    year: "2024",
    tag: "Deep Learning"
  },
  {
    title: "Machine Learning for Early Disease Prediction",
    journal: "Sample research paper",
    year: "2024",
    tag: "Prediction"
  }
];

function App() {
  const [activePage, setActivePage] = useState("Dashboard");

  const [query, setQuery] = useState("");
  const [mobileMenu, setMobileMenu] = useState(false);

  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");

  // Research paper states
  const [papers, setPapers] = useState([]);
  const [excludedPapers, setExcludedPapers] = useState([]);
  const [screeningStats, setScreeningStats] = useState(null);

  // Comparative analysis states
  const [comparisonData, setComparisonData] = useState(null);
  const [comparisonStats, setComparisonStats] = useState(null);

  // Evidence verification state
  const [evidenceVerification, setEvidenceVerification] = useState(null);

  const [loading, setLoading] = useState(false);
  const [reportLoading, setReportLoading] = useState(false);
  const [searchedQuery, setSearchedQuery] = useState("");

  // Start research
  async function startResearch(event) {
    event.preventDefault();

    if (!query.trim()) {
      setNotice("Please enter a medical research question first.");
      return;
    }

    const searchQuery = query.trim();

    // Reset previous results
    setNotice("");
    setError("");

    setPapers([]);
    setExcludedPapers([]);
    setScreeningStats(null);

    setComparisonData(null);
    setComparisonStats(null);
    setEvidenceVerification(null);

    setLoading(true);
    setSearchedQuery(searchQuery);

    try {
      // STEP 1: Search and screen research papers
      setNotice("Searching PubMed and screening research papers...");

      const screeningData = await screenResearchPapers(
        searchQuery,
        5
      );

      setPapers(screeningData.relevant_papers || []);

      setExcludedPapers(
        screeningData.excluded_papers || []
      );

      setScreeningStats({
        retrieved: screeningData.total_retrieved,
        screened: screeningData.total_screened,
        relevant: screeningData.relevant_count,
        excluded: screeningData.excluded_count
      });

      // Check whether relevant papers were found
      if (!screeningData.relevant_count) {
        setNotice("No relevant papers were found for this search.");
        return;
      }

      // STEP 2: Compare research papers using Python
      setNotice("Comparative Analysis Agent is comparing research papers...");

      const comparisonResult = await compareResearchPapers(
        searchQuery,
        5
      );

      setComparisonData(
        comparisonResult.comparative_analysis
      );

      setComparisonStats({
        retrieved: comparisonResult.total_retrieved,
        screened: comparisonResult.total_screened,
        compared:
          comparisonResult.comparative_analysis
            ?.total_papers_compared || 0
      });

      // STEP 3: Verify evidence completeness
      setNotice("Evidence Verification Agent is checking research papers...");

// Step 3: Verify research evidence
const verificationResult = await verifyResearchEvidence(searchQuery, 5);

setEvidenceVerification(
  verificationResult.evidence_verification || null
);
      setNotice(
        "Research screening, comparative analysis and evidence verification completed successfully."
      );

    } catch (err) {
      setError(
        err.message || "Research processing failed."
      );
    } finally {
      setLoading(false);
    }
  }

  // Download research PDF report
  async function handleDownloadReport() {
    if (!searchedQuery) {
      setError("Please complete a research search first.");
      return;
    }

    try {
      setReportLoading(true);
      setError("");
      setNotice("Generating your PDF research report...");

      await downloadResearchReport(searchedQuery, 5);

      setNotice("Research report downloaded successfully.");
    } catch (err) {
      setError(err.message || "Failed to download research report.");
      setNotice("");
    } finally {
      setReportLoading(false);
    }
  }

  // Sidebar navigation
  function selectPage(page) {
    setActivePage(page);
    setMobileMenu(false);
    setNotice("");
  }

  return (
    <div className="app">

      {/* SIDEBAR */}
      <aside className={`sidebar ${mobileMenu ? "sidebar-open" : ""}`}>

        <div className="brand">

          <div className="brand-icon">
            <Microscope size={25} />
          </div>

          <div>
            <h2>MediResearch</h2>
            <span>AI RESEARCH ASSISTANT</span>
          </div>

          <button
            className="mobile-close"
            onClick={() => setMobileMenu(false)}
            aria-label="Close menu"
          >
            <X size={20} />
          </button>

        </div>

        <div className="nav-heading">
          WORKSPACE
        </div>

        <nav className="navigation">

          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.name}
                className={`nav-item ${
                  activePage === item.name ? "active" : ""
                }`}
                onClick={() => selectPage(item.name)}
              >
                <Icon size={19} />
                <span>{item.name}</span>
              </button>
            );
          })}

        </nav>

        <div className="sidebar-bottom">

          <div className="help-card">

            <div className="help-icon">
              <FlaskConical size={20} />
            </div>

            <strong>Research made easier</strong>

            <p>
              Discover and understand medical research with AI assistance.
            </p>

          </div>

          <button className="nav-item settings-item">
            <Settings size={19} />
            <span>Settings</span>
          </button>

          <div className="version">
            MediResearch AI · Version 1.0
          </div>

        </div>

      </aside>

      {/* MOBILE OVERLAY */}
      {mobileMenu && (
        <div
          className="mobile-overlay"
          onClick={() => setMobileMenu(false)}
        />
      )}

      {/* MAIN CONTENT */}
      <main className="main">

        {/* TOP BAR */}
        <header className="topbar">

          <button
            className="mobile-menu"
            onClick={() => setMobileMenu(true)}
            aria-label="Open menu"
          >
            <Menu size={22} />
          </button>

          <div className="breadcrumb">
            Workspace <span>/</span> {activePage}
          </div>

          <div className="topbar-right">

            <div className="system-status">
              <span className="status-dot"></span>
              System ready
            </div>

            <div className="profile">
              MR
            </div>

          </div>

        </header>

        {/* PAGE CONTENT */}
        <div className="page-content">

          {activePage === "Dashboard" && (
            <>

              {/* WELCOME SECTION */}
              <section className="welcome-section">

                <div>

                  <div className="eyebrow">
                    <Sparkles size={15} />
                    AI-POWERED MEDICAL RESEARCH
                  </div>

                  <h1>
                    Welcome to MediResearch AI
                  </h1>

                  <p>
                    Discover research, analyze scientific evidence and
                    explore new possibilities in medical science.
                  </p>

                </div>

                <div className="welcome-art">
                  <Microscope size={70} strokeWidth={1.1} />
                  <div className="art-circle"></div>
                </div>

              </section>

              {/* RESEARCH SEARCH BOX */}
              <section className="research-box">

                <div className="section-label">
                  <Search size={19} />
                  START A NEW RESEARCH
                </div>

                <h2>
                  What would you like to research?
                </h2>

                <p>
                  Enter a medical or healthcare research question to begin.
                </p>

                <form onSubmit={startResearch}>

                  <div className="search-input-wrap">

                    <Search size={20} />

                    <input
                      value={query}
                      onChange={(event) =>
                        setQuery(event.target.value)
                      }
                      placeholder="Example: How is AI used in breast cancer detection?"
                    />

                    <button type="submit" disabled={loading}>
                      {loading ? "Processing..." : "Start Research"}
                      <ArrowRight size={17} />
                    </button>

                  </div>

                </form>

                {notice && (
                  <div className="notice">
                    {notice}
                  </div>
                )}

                {loading && (
                  <div className="notice">
                    Please wait. Research processing may take some time.
                  </div>
                )}

                {error && (
                  <div className="notice">
                    {error}
                  </div>
                )}

                <div className="suggestions">

                  <span>Try an example:</span>

                  <button
                    type="button"
                    onClick={() =>
                      setQuery("AI applications in breast cancer detection")
                    }
                  >
                    Breast cancer detection
                  </button>

                  <button
                    type="button"
                    onClick={() =>
                      setQuery("Deep learning in medical imaging")
                    }
                  >
                    Medical imaging
                  </button>

                  <button
                    type="button"
                    onClick={() =>
                      setQuery("Machine learning for disease prediction")
                    }
                  >
                    Disease prediction
                  </button>

                </div>

              </section>

              {/* SCREENING STATISTICS */}
              {screeningStats && (
                <section className="stats-grid">

                  {[
                    ["Retrieved", screeningStats.retrieved],
                    ["Screened", screeningStats.screened],
                    ["Relevant", screeningStats.relevant],
                    ["Excluded", screeningStats.excluded]
                  ].map(([label, value]) => (

                    <div className="stat-card" key={label}>
                      <div>
                        <span>{label}</span>
                        <h3>{value}</h3>
                      </div>
                    </div>

                  ))}

                </section>
              )}

              {/* RELEVANT RESEARCH PAPERS */}
              {papers.length > 0 && (
                <section className="content-card results-card">

                  <div className="card-heading">

                    <div>
                      <h3>Relevant Research Papers</h3>
                      <p>
                        Search results for: {searchedQuery}
                      </p>
                    </div>

                    <BookOpen size={21} />

                  </div>

                  <p>
                    Found <strong>{papers.length}</strong> relevant papers.
                  </p>

                  <div className="paper-list">

                    {papers.map((paper) => (

                      <div className="paper-item" key={paper.pmid}>

                        <div className="paper-icon">
                          <BookOpen size={19} />
                        </div>

                        <div className="paper-info">

                          <strong>{paper.title}</strong>

                          <p>
                            {paper.authors?.length
                              ? paper.authors.join(", ")
                              : "Authors not available"}
                            {" · "}
                            {paper.year}
                          </p>

                          <p>
                            {paper.abstract}
                          </p>

                          <span>
                            PubMed · PMID: {paper.pmid}
                          </span>

                          <p>
                            <a
                              href={paper.url}
                              target="_blank"
                              rel="noopener noreferrer"
                            >
                              View original paper on PubMed
                            </a>
                          </p>

                        </div>

                      </div>

                    ))}

                  </div>

                </section>
              )}

              {/* COMPARATIVE RESEARCH ANALYSIS */}
              {comparisonData && (
                <section className="content-card results-card">

                  <div className="card-heading">

                    <div>
                      <h3>Comparative Research Analysis</h3>
                      <p>
                        Python-based comparison of relevant research papers
                      </p>
                    </div>

                    <ChartNoAxesCombined size={23} />

                  </div>

                  {/* COMPARISON STATISTICS */}
                  {comparisonStats && (
                    <div className="stats-grid">

                      <div className="stat-card">
                        <div>
                          <span>Papers Retrieved</span>
                          <h3>{comparisonStats.retrieved}</h3>
                        </div>
                      </div>

                      <div className="stat-card">
                        <div>
                          <span>Papers Screened</span>
                          <h3>{comparisonStats.screened}</h3>
                        </div>
                      </div>

                      <div className="stat-card">
                        <div>
                          <span>Papers Compared</span>
                          <h3>{comparisonStats.compared}</h3>
                        </div>
                      </div>

                    </div>
                  )}

                  {/* EXECUTIVE SUMMARY */}
                  <h4>Executive Summary</h4>

                  <p>
                    {comparisonData.executive_summary ||
                      "No executive summary available."}
                  </p>

                  {/* SIMILARITIES */}
                  <h4>Similarities</h4>

                  {comparisonData.similarities?.length > 0 ? (

                    <ul>
                      {comparisonData.similarities.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>

                  ) : (
                    <p>No similarities identified.</p>
                  )}

                  {/* DIFFERENCES */}
                  <h4>Differences</h4>

                  {comparisonData.differences?.length > 0 ? (

                    <ul>
                      {comparisonData.differences.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>

                  ) : (
                    <p>No clear differences identified.</p>
                  )}

                  {/* RESEARCH GAPS */}
                  <h4>Potential Research Gaps</h4>

                  {comparisonData.research_gaps?.length > 0 ? (

                    <ul>
                      {comparisonData.research_gaps.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>

                  ) : (
                    <p>
                      No research gaps identified from the available information.
                    </p>
                  )}

                  {/* INDIVIDUAL PAPER COMPARISONS */}
                  <h4>Individual Paper Comparisons</h4>

                  {comparisonData.paper_comparisons?.length > 0 ? (

                    <div className="paper-list">

                      {comparisonData.paper_comparisons.map((paper) => (

                        <div className="paper-item" key={paper.pmid}>

                          <div className="paper-icon">
                            <BookOpen size={19} />
                          </div>

                          <div className="paper-info">

                            <strong>{paper.title}</strong>

                            <p>
                              PubMed · PMID: {paper.pmid} · {paper.year}
                            </p>

                            <div className="extraction-details">

                              <p>
                                <strong>Study Design:</strong>{" "}
                                {paper.study_design}
                              </p>

                              <p>
                                <strong>Sample Size:</strong>{" "}
                                {paper.sample_size}
                              </p>

                              <p>
                                <strong>Research Objective:</strong>{" "}
                                {paper.objective}
                              </p>

                              <p>
                                <strong>Methodology:</strong>{" "}
                                {paper.methodology}
                              </p>

                              <p>
                                <strong>Results:</strong>{" "}
                                {paper.results}
                              </p>

                              <p>
                                <strong>Limitations:</strong>{" "}
                                {paper.limitations}
                              </p>

                            </div>

                            <p>
                              <a
                                href={paper.url}
                                target="_blank"
                                rel="noopener noreferrer"
                              >
                                View original paper on PubMed
                              </a>
                            </p>

                          </div>

                        </div>

                      ))}

                    </div>

                  ) : (
                    <p>No individual paper comparisons available.</p>
                  )}

                  {/* COMPARISON EVIDENCE WARNINGS */}
                  <h4>Evidence Warnings</h4>

                  {comparisonData.evidence_warnings?.length > 0 ? (

                    <ul>
                      {comparisonData.evidence_warnings.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>

                  ) : (
                    <p>No evidence warnings returned.</p>
                  )}

                  <p className="sample-note">
                    This comparison is based on available PubMed metadata
                    and abstracts. Missing information is not assumed.
                    Verify findings against the original research publications.
                  </p>

                </section>
              )}

              {/* EVIDENCE VERIFICATION */}
              {evidenceVerification && (
                <section className="content-card results-card">

                  <div className="card-heading">

                    <div>
                      <h3>Evidence Verification</h3>
                      <p>
                        Completeness and source information checks for research papers
                      </p>
                    </div>

                    <ShieldCheck size={23} />

                  </div>

                  {/* VERIFICATION STATISTICS */}
                  <div className="stats-grid">

                    <div className="stat-card">
                      <div>
                        <span>Papers Checked</span>
                        <h3>
                          {evidenceVerification.total_papers_checked ?? 0}
                        </h3>
                      </div>
                    </div>

                    <div className="stat-card">
                      <div>
                        <span>Complete Papers</span>
                        <h3>
                          {evidenceVerification.complete_papers ?? 0}
                        </h3>
                      </div>
                    </div>

                    <div className="stat-card">
                      <div>
                        <span>Needs Review</span>
                        <h3>
                          {evidenceVerification.papers_needing_review ?? 0}
                        </h3>
                      </div>
                    </div>

                  </div>

                  {/* OVERALL STATUS */}
                  <h4>Overall Verification Status</h4>

                  <p>
                    <strong>
                      {evidenceVerification.overall_status || "Status unavailable"}
                    </strong>
                  </p>

                  {/* INDIVIDUAL PAPER VERIFICATION */}
                  <h4>Paper-wise Evidence Checks</h4>

                  {evidenceVerification.verified_papers?.length > 0 ? (

                    <div className="paper-list">

                      {evidenceVerification.verified_papers.map((paper) => (

                        <div className="paper-item" key={paper.pmid || paper.title}>

                          <div className="paper-icon">
                            <ShieldCheck size={19} />
                          </div>

                          <div className="paper-info">

                            <strong>{paper.title || "Title unavailable"}</strong>

                            <p>
                              PubMed · PMID: {paper.pmid || "Unavailable"}
                            </p>

                            <p>
                              <strong>Evidence Status:</strong>{" "}
                              {paper.evidence_status || "Status unavailable"}
                            </p>

                            <p>
                              <strong>Missing Fields:</strong>{" "}
                              {paper.missing_fields?.length
                                ? paper.missing_fields
                                    .map((field) =>
                                      field.replaceAll("_", " ")
                                    )
                                    .join(", ")
                                : "No missing fields identified"}
                            </p>

                            {paper.warnings?.length > 0 && (
                              <>
                                <strong>Source Warnings:</strong>

                                <ul>
                                  {paper.warnings.map((warning, index) => (
                                    <li key={index}>{warning}</li>
                                  ))}
                                </ul>
                              </>
                            )}

                            {paper.url && (
                              <p>
                                <a
                                  href={paper.url}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                >
                                  View original paper on PubMed
                                </a>
                              </p>
                            )}

                          </div>

                        </div>

                      ))}

                    </div>

                  ) : (
                    <p>No individual verification results available.</p>
                  )}

                  {/* VERIFICATION WARNINGS */}
                  <h4>Evidence Verification Warnings</h4>

                  {evidenceVerification.evidence_warnings?.length > 0 ? (

                    <ul>
                      {evidenceVerification.evidence_warnings.map((warning, index) => (
                        <li key={index}>{warning}</li>
                      ))}
                    </ul>

                  ) : (
                    <p>No completeness warnings returned.</p>
                  )}

                  <p className="sample-note">
                    This agent checks information completeness and source metadata.
                    It does not independently establish the scientific accuracy
                    of research findings. Always review the original publications.
                  </p>

                </section>
              )}

              {/* DOWNLOAD RESEARCH REPORT */}
              {searchedQuery && papers.length > 0 && (
                <section className="content-card results-card">
                  <div className="card-heading">
                    <div>
                      <h3>Research Report</h3>
                      <p>
                        Download your research analysis as a PDF document.
                      </p>
                    </div>
                    <FileText size={23} />
                  </div>

                  <button
                    type="button"
                    onClick={handleDownloadReport}
                    disabled={reportLoading || loading}
                  >
                    {reportLoading
                      ? "Generating PDF..."
                      : "Download Research Report"}
                  </button>
                </section>
              )}

              {/* EXCLUDED PAPERS */}
              {excludedPapers.length > 0 && (
                <section className="content-card">

                  <div className="card-heading">

                    <div>
                      <h3>Excluded Papers</h3>
                      <p>
                        Papers that did not match the screening keywords
                      </p>
                    </div>

                    <FileText size={21} />

                  </div>

                  <div className="paper-list">

                    {excludedPapers.map((paper) => (

                      <div className="paper-item" key={paper.pmid}>

                        <div className="paper-icon">
                          <FileText size={19} />
                        </div>

                        <div className="paper-info">

                          <strong>{paper.title}</strong>

                          <p>{paper.year}</p>

                          <span>
                            Excluded by keyword screening
                          </span>

                          <p>
                            <a
                              href={paper.url}
                              target="_blank"
                              rel="noopener noreferrer"
                            >
                              View original paper on PubMed
                            </a>
                          </p>

                        </div>

                      </div>

                    ))}

                  </div>

                </section>
              )}

              {/* DASHBOARD OVERVIEW */}
              <section className="stats-grid">

                <div className="stat-card">

                  <div className="stat-icon blue">
                    <BookOpen size={21} />
                  </div>

                  <div>
                    <span>Relevant papers</span>
                    <h3>{papers.length}</h3>

                    <small>
                      {papers.length > 0
                        ? "Papers passed screening"
                        : "Not searched yet"}
                    </small>
                  </div>

                </div>

                <div className="stat-card">

                  <div className="stat-icon purple">
                    <Brain size={21} />
                  </div>

                  <div>
                    <span>AI agents</span>
                    <h3>8</h3>
                    <small>Planned agent roles</small>
                  </div>

                </div>

                <div className="stat-card">

                  <div className="stat-icon green">
                    <ShieldCheck size={21} />
                  </div>

                  <div>
                    <span>Evidence checks</span>

                    <h3>
                      {evidenceVerification
                        ? evidenceVerification.total_papers_checked
                        : "—"}
                    </h3>

                    <small>
                      {evidenceVerification
                        ? "Papers checked"
                        : "Awaiting research"}
                    </small>
                  </div>

                </div>

                <div className="stat-card">

                  <div className="stat-icon orange">
                    <FileText size={21} />
                  </div>

                  <div>
                    <span>Reports generated</span>
                    <h3>0</h3>
                    <small>No reports yet</small>
                  </div>

                </div>

              </section>

              {/* RESEARCH WORKFLOW AND RECENT RESEARCH */}
              <section className="lower-grid">

                <div className="content-card">

                  <div className="card-heading">

                    <div>
                      <h3>Research workflow</h3>
                      <p>
                        How MediResearch AI processes your question
                      </p>
                    </div>

                    <Activity size={21} />

                  </div>

                  <div className="workflow">

                    {[
                      ["01", "Search research papers", "PubMed and Europe PMC"],
                      ["02", "Screen relevant studies", "Filter papers by relevance"],
                      ["03", "Extract key information", "Analyze available paper details"],
                      ["04", "Analyze and compare papers", "Python-based comparison"],
                      ["05", "Verify evidence completeness", "Check missing information and source details"],
                      ["06", "Generate research report", "Summary, gaps and references"]
                    ].map(([number, title, description]) => (

                      <div className="workflow-step" key={number}>

                        <div className="step-number">
                          {number}
                        </div>

                        <div>
                          <strong>{title}</strong>
                          <p>{description}</p>
                        </div>

                      </div>

                    ))}

                  </div>

                </div>

                <div className="content-card">

                  <div className="card-heading">

                    <div>
                      <h3>Recent research</h3>
                      <p>Example topics to explore</p>
                    </div>

                    <Clock3 size={21} />

                  </div>

                  <div className="paper-list">

                    {samplePapers.map((paper) => (

                      <div className="paper-item" key={paper.title}>

                        <div className="paper-icon">
                          <BookOpen size={19} />
                        </div>

                        <div className="paper-info">

                          <strong>{paper.title}</strong>

                          <p>
                            {paper.journal} · {paper.year}
                          </p>

                          <span>{paper.tag}</span>

                        </div>

                      </div>

                    ))}

                  </div>

                  <p className="sample-note">
                    These are illustrative examples, not retrieved papers.
                  </p>

                </div>

              </section>

            </>
          )}

          {/* OTHER PAGES */}
{/* REPORTS PAGE */}
{activePage === "Reports" && (
  <section className="content-card results-card">

    <div className="card-heading">
      <div>
        <h3>Research Reports</h3>
        <p>
          Generate and download PDF reports from your medical research.
        </p>
      </div>

      <FileText size={23} />
    </div>

    {searchedQuery ? (
      <>
        <h4>Latest Research</h4>

        <p>
          Research topic: <strong>{searchedQuery}</strong>
        </p>

        <p>
          Relevant papers found: <strong>{papers.length}</strong>
        </p>

        <button
          type="button"
          onClick={handleDownloadReport}
          disabled={reportLoading || loading}
        >
          {reportLoading
            ? "Generating PDF..."
            : "Download Research Report"}
        </button>
      </>
    ) : (
      <>
        <p>
          No research report is available yet.
          Start a research search to generate your first report.
        </p>

        <button
          type="button"
          onClick={() => selectPage("Dashboard")}
        >
          <ArrowRight size={17} />
          Start Research
        </button>
      </>
    )}

  </section>
)}

{/* OTHER PAGES */}
{activePage !== "Dashboard" && activePage !== "Reports" && (

  <section className="placeholder-page">

    <div className="placeholder-icon">
      <FlaskConical size={32} />
    </div>

    <h1>{activePage}</h1>

    <p>
      This section is part of the MediResearch AI workspace.
      We'll implement its functionality in the upcoming stages.
    </p>

    <button onClick={() => selectPage("Dashboard")}>
      <ArrowRight size={17} />
      Return to Dashboard
    </button>

  </section>

)}
          {/* FOOTER */}
          <footer className="footer">

            MediResearch AI · AI-assisted literature research

            <span>
              For research support, not medical diagnosis or treatment.
            </span>

          </footer>

        </div>

      </main>

    </div>
  );
}

export default App;