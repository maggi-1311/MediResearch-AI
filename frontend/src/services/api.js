
const API_BASE_URL = "http://127.0.0.1:8000";

// 1. Search research papers
export async function searchResearchPapers(query, limit = 10) {
  const response = await fetch(
    `${API_BASE_URL}/research/search?query=${encodeURIComponent(query)}&limit=${limit}`
  );

  if (!response.ok) {
    throw new Error("Failed to retrieve research papers.");
  }

  return await response.json();
}

// 2. Screen research papers
export async function screenResearchPapers(query, limit = 5) {
  const response = await fetch(
    `${API_BASE_URL}/research/screen?query=${encodeURIComponent(query)}&limit=${limit}`
  );

  if (!response.ok) {
    throw new Error("Failed to screen research papers.");
  }

  return await response.json();
}

// 3. Compare research papers using Python
export async function compareResearchPapers(query, limit = 5) {
  const response = await fetch(
    `${API_BASE_URL}/research/compare?query=${encodeURIComponent(query)}&limit=${limit}`
  );

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(
      errorData.detail || "Failed to compare research papers."
    );
  }

  return await response.json();
}

// 4. Verify evidence completeness
export async function verifyResearchEvidence(query, limit = 5) {
  const response = await fetch(
    `${API_BASE_URL}/research/verify?query=${encodeURIComponent(query)}&limit=${limit}`
  );

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(
      errorData.detail || "Failed to verify research evidence."
    );
  }

  return await response.json();
}

// 5. Generate and download research PDF report
export async function downloadResearchReport(query, limit = 5) {
  const response = await fetch(
    `${API_BASE_URL}/research/report?query=${encodeURIComponent(query)}&limit=${limit}`
  );

  if (!response.ok) {
    let errorMessage = "Failed to generate research report.";

    try {
      const errorData = await response.json();
      errorMessage = errorData.detail || errorMessage;
    } catch {
      // Keep the default error message
    }

    throw new Error(errorMessage);
  }

  // Convert API response into a downloadable PDF
  const pdfBlob = await response.blob();

  const downloadUrl = window.URL.createObjectURL(pdfBlob);

  const link = document.createElement("a");
  link.href = downloadUrl;
  link.download = `MediResearch_Report_${Date.now()}.pdf`;

  document.body.appendChild(link);
  link.click();

  link.remove();
  window.URL.revokeObjectURL(downloadUrl);

  return true;
}
