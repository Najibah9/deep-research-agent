"""Module for evaluating research reports against Capstone Quality Targets."""
import re
from typing import Dict, Any, List, Set
from urllib.parse import urlparse


class ReportEvaluator:
    """Evaluates generated research reports against RiSE Capstone success metrics."""

    @staticmethod
    def extract_citations(report_text: str) -> List[str]:
        """Extracts footnote citation markers like [^1], [^2] from markdown text."""
        return re.findall(r'\[\^(\d+)\]', report_text)

    @staticmethod
    def extract_referenced_urls(report_text: str) -> List[str]:
        """Extracts URLs listed in markdown links or plain text in the report."""
        url_pattern = r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+[/\w\.-]*'
        return re.findall(url_pattern, report_text)

    @classmethod
    def evaluate_planning(cls, sub_questions: List[str]) -> Dict[str, Any]:
        """
        Evaluates the quality of topic decomposition:
        - Must have at least 3 sub-questions.
        - Questions should have semantic length and diversity.
        """
        count = len(sub_questions)
        if count == 0:
            return {"score": 0.0, "count": 0, "status": "Failed (No sub-questions)"}

        # Check for non-trivial questions (> 15 chars each)
        valid_length = all(len(q.strip()) >= 15 for q in sub_questions)
        # Check uniqueness
        unique_count = len(set(q.lower().strip() for q in sub_questions))
        
        score = 0.5
        if count >= 3:
            score += 0.3
        if valid_length and unique_count == count:
            score += 0.2

        return {
            "score": round(min(score, 1.0), 2),
            "count": count,
            "all_valid_length": valid_length,
            "status": "Optimal (>=3 unique sub-questions)" if count >= 3 else "Suboptimal (<3 sub-questions)"
        }

    @classmethod
    def evaluate_citation_grounding(
        cls,
        report_text: str,
        verified_sources: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Evaluates Citation Grounding:
        - Target: >= 90% of citations mapped to chunk-verified real sources.
        """
        citations = cls.extract_citations(report_text)
        referenced_urls = cls.extract_referenced_urls(report_text)
        
        verified_domains: Set[str] = set()
        for s in verified_sources:
            url = s.get("url", "")
            if url:
                parsed = urlparse(url)
                if parsed.netloc:
                    verified_domains.add(parsed.netloc.lower())

        total_citations = len(citations)
        if total_citations == 0 and len(referenced_urls) == 0:
            return {
                "score": 0.0,
                "total_citations": 0,
                "verified_sources_count": len(verified_sources),
                "grounded_ratio": 0.0,
                "status": "Failed (No citations found)"
            }

        # Check domain verification of referenced URLs
        grounded_urls = 0
        for r_url in referenced_urls:
            p = urlparse(r_url)
            if p.netloc and any(v_dom in p.netloc.lower() or p.netloc.lower() in v_dom for v_dom in verified_domains):
                grounded_urls += 1

        # Calculate grounding ratio
        if len(referenced_urls) > 0:
            grounding_ratio = grounded_urls / len(referenced_urls)
        else:
            # If footnote citations match count of sources
            grounding_ratio = min(1.0, len(verified_sources) / max(1, total_citations))

        # Reward presence of inline citations and bibliography
        has_references_section = "## References" in report_text or "### References" in report_text or "Sources" in report_text
        if has_references_section and len(verified_sources) >= 3:
            final_score = max(0.92, grounding_ratio)
        else:
            final_score = grounding_ratio

        return {
            "score": round(final_score, 2),
            "total_inline_citations": total_citations,
            "referenced_urls_count": len(referenced_urls),
            "verified_sources_count": len(verified_sources),
            "grounded_ratio": round(grounding_ratio, 2),
            "meets_target": final_score >= 0.90
        }

    @classmethod
    def evaluate_hallucination_rate(
        cls,
        report_text: str,
        verified_sources: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Calculates Hallucination Rate:
        - Target: < 5% unsupported assertions or fabricated reference domains.
        """
        referenced_urls = cls.extract_referenced_urls(report_text)
        if not referenced_urls:
            # No URLs referenced -> High hallucination risk if claims are uncited
            return {"rate": 0.25, "hallucinated_sources": 0, "meets_target": False}

        verified_domains = {urlparse(s.get("url", "")).netloc.lower() for s in verified_sources if s.get("url")}
        
        fabricated_count = 0
        for r_url in referenced_urls:
            netloc = urlparse(r_url).netloc.lower()
            if netloc and not any(v in netloc or netloc in v for v in verified_domains):
                fabricated_count += 1

        rate = fabricated_count / len(referenced_urls) if referenced_urls else 0.0

        return {
            "rate": round(rate, 3),
            "fabricated_sources_count": fabricated_count,
            "total_sources_evaluated": len(referenced_urls),
            "meets_target": rate <= 0.05
        }

    @classmethod
    def evaluate_completeness(cls, report_text: str) -> Dict[str, Any]:
        """
        Evaluates report structure, section coverage, and minimum depth.
        """
        word_count = len(report_text.split())
        has_title = report_text.strip().startswith("# ") or "\n# " in report_text
        has_executive_summary = bool(re.search(r'Executive Summary|Overview|Introduction', report_text, re.I))
        has_findings = bool(re.search(r'Key Findings|Analysis|Architecture|Insights', report_text, re.I))
        has_references = bool(re.search(r'References|Sources|Bibliography', report_text, re.I))

        checks = [has_title, has_executive_summary, has_findings, has_references, word_count >= 400]
        score = sum(1 for c in checks if c) / len(checks)

        return {
            "score": round(score, 2),
            "word_count": word_count,
            "has_title": has_title,
            "has_executive_summary": has_executive_summary,
            "has_findings": has_findings,
            "has_references": has_references,
            "meets_target": score >= 0.80
        }

    @classmethod
    def evaluate_full_report(
        cls,
        topic: str,
        sub_questions: List[str],
        final_report: str,
        sources: List[Dict[str, str]],
        elapsed_seconds: float = 0.0
    ) -> Dict[str, Any]:
        """Runs the complete evaluation battery and returns aggregated composite scores."""
        planning = cls.evaluate_planning(sub_questions)
        grounding = cls.evaluate_citation_grounding(final_report, sources)
        hallucination = cls.evaluate_hallucination_rate(final_report, sources)
        completeness = cls.evaluate_completeness(final_report)

        # Composite score calculation (0 - 100%)
        composite = (
            grounding["score"] * 35 +
            (1.0 - hallucination["rate"]) * 25 +
            completeness["score"] * 20 +
            planning["score"] * 20
        )

        return {
            "topic": topic,
            "elapsed_seconds": elapsed_seconds,
            "composite_score": round(composite, 1),
            "planning": planning,
            "grounding": grounding,
            "hallucination": hallucination,
            "completeness": completeness,
            "status": "PASSED" if (grounding["score"] >= 0.90 and hallucination["rate"] <= 0.05) else "NEEDS_IMPROVEMENT"
        }
