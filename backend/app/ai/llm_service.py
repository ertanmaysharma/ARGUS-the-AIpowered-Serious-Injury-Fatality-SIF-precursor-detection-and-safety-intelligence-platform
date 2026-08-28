import os
import json
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class LLMService:
    """LLM abstraction layer. Falls back to deterministic demo reasoning."""

    def __init__(self):
        self.provider = os.environ.get("LLM_PROVIDER", "demo")
        self.api_key = os.environ.get("LLM_API_KEY", "")
        self.model = os.environ.get("LLM_MODEL", "gpt-4")
        self.use_demo = not self.api_key or self.provider == "demo"

    def generate(self, prompt, context=None):
        if self.use_demo:
            return self._demo_generate(prompt, context)
        return self._api_generate(prompt, context)

    def analyze_evidence(self, evidence_data, incident_data):
        if self.use_demo:
            return self._demo_analyze_evidence(evidence_data, incident_data)
        return self.generate(f"Analyze this evidence for incident: {incident_data.get('title', '')}")

    def reason_about_incident(self, incident_data, evidence_list, rag_context):
        if self.use_demo:
            return self._demo_reason(incident_data, evidence_list, rag_context)
        prompt = f"Investigate incident: {incident_data.get('title')}. Evidence: {len(evidence_list)} items."
        return self.generate(prompt, {"evidence": evidence_list, "rag": rag_context})

    def generate_findings(self, incident_data, evidence_list, correlations):
        if self.use_demo:
            return self._demo_findings(incident_data, evidence_list, correlations)
        return self.generate("Generate findings based on evidence and correlations.")

    def generate_report(self, investigation_data, findings, timeline, risk_score):
        if self.use_demo:
            return self._demo_report(investigation_data, findings, timeline, risk_score)
        return self.generate("Generate investigation report.")

    def summarize_events(self, events):
        if self.use_demo:
            return self._demo_summarize(events)
        return self.generate("Summarize these events: " + json.dumps([e for e in events[:5]]))

    def _api_generate(self, prompt, context=None):
        # Placeholder for actual API calls
        logger.warning(f"LLM API called but provider={self.provider}. Falling back to demo.")
        return self._demo_generate(prompt, context)

    def _demo_generate(self, prompt, context=None):
        return {
            "response": "Based on analysis of the available evidence, the incident appears to involve unauthorized access to a restricted area. Multiple evidence sources corroborate the timeline of events.",
            "confidence": 0.82,
            "model": "demo-mode",
        }

    def _demo_analyze_evidence(self, evidence_data, incident_data):
        return {
            "analysis": "Video analysis detected a person approaching the restricted area. Object detection identified a person with high confidence. The timeline correlates with access log entries.",
            "detections_summary": "1 person detected, 1 vehicle in background",
            "confidence": 0.85,
            "key_observations": [
                "Person detected near entrance at timestamp 22:41:03",
                "Movement pattern suggests deliberate approach",
                "No badge visible during approach",
            ],
        }

    def _demo_reason(self, incident_data, evidence_list, rag_context):
        return {
            "reasoning": "Multiple evidence sources have been correlated. CCTV footage shows a person entering the restricted area. Access logs show badge usage within 2 seconds of the detection. Historical records indicate a similar pattern from a previous incident.",
            "conclusions": [
                {"conclusion": "Unauthorized access to restricted area confirmed", "confidence": 0.88, "status": "CONFIRMED"},
                {"conclusion": "Badge 7842 was used by an unauthorized individual", "confidence": 0.75, "status": "LIKELY"},
                {"conclusion": "Individual may be connected to previous incident", "confidence": 0.60, "status": "POSSIBLE"},
            ],
            "confidence": 0.82,
        }

    def _demo_findings(self, incident_data, evidence_list, correlations):
        return [
            {
                "title": "Unauthorized Access to Restricted Zone",
                "description": "CCTV footage confirms an individual entered restricted Zone B at 22:41:03 without visible authorization. Access badge 7842 was used 2 seconds later, suggesting tailgating or credential sharing.",
                "confidence": 0.88,
                "status": "CONFIRMED",
                "evidence_refs": [e.get("id") for e in evidence_list[:3] if isinstance(e, dict)],
                "reasoning": "Direct visual evidence from CCTV combined with access log correlation provides strong support for this finding.",
            },
            {
                "title": "Credential Sharing Suspected",
                "description": "Badge 7842 is registered to a different individual than the person detected on CCTV, suggesting possible credential sharing or theft.",
                "confidence": 0.72,
                "status": "LIKELY",
                "evidence_refs": [],
                "reasoning": "Discrepancy between badge registration and visual identification supports this conclusion.",
            },
            {
                "title": "Pattern Match with Historical Incident",
                "description": "The access pattern mirrors a previous incident (Case #2024-0042) where the same badge was used by an unauthorized individual.",
                "confidence": 0.65,
                "status": "POSSIBLE",
                "evidence_refs": [],
                "reasoning": "RAG retrieval found historical incident with similar badge usage pattern. Temporal and behavioral similarity noted.",
            },
        ]

    def _demo_report(self, investigation_data, findings, timeline, risk_score):
        now = datetime.now(timezone.utc).isoformat()
        return {
            "title": f"Investigation Report - Incident #{investigation_data.get('incident_id', 'N/A')}",
            "executive_summary": "ARGUS autonomous investigation identified unauthorized access to a restricted area. Multiple evidence sources (CCTV, access logs, historical records) were correlated to build a comprehensive picture of the incident. The investigation confidently confirms unauthorized access with a risk score indicating significant severity.",
            "incident_overview": "An alert was triggered for unauthorized person detected in restricted area at 22:41. ARGUS initiated autonomous investigation, collecting and analyzing evidence from multiple sources including CCTV footage, access control logs, and historical incident records.",
            "timeline_section": "22:40:58 - Camera detects person approaching; 22:41:03 - Person enters restricted zone; 22:41:05 - Badge 7842 used at door reader; 22:41:11 - Door opens; 22:41:15 - Security alert triggered",
            "evidence_collected": f"Total evidence items: {len(evidence_list)}. Sources: CCTV video, access logs, historical incident data. All evidence processed through vision pipeline and log analysis.",
            "evidence_correlation": "Temporal correlation within 2-second windows linked CCTV detection with badge usage. Entity correlation linked badge registration to employee records. Historical pattern matching identified similar incidents.",
            "entities_involved": "Person (unidentified CCTV subject), Badge 7842 (registered to Employee X), Restricted Zone B, Access Control System",
            "key_findings": "\n".join(f"- {f['title']}: {f['description']}" for f in findings[:5]) if findings else "Findings pending",
            "risk_assessment": f"Risk Score: {risk_score}/100. Factors include restricted location access, evidence strength, and historical recurrence pattern.",
            "confidence_level": "HIGH (0.82) - Multiple independent evidence sources corroborate findings",
            "recommended_actions": "1. Review badge 7842 holder identity. 2. Check additional camera angles. 3. Interview relevant personnel. 4. Review access policy for Zone B. 5. Consider temporary access restriction pending investigation.",
            "evidence_references": "Evidence IDs referenced in findings above. All original evidence preserved in system.",
            "human_review_status": "PENDING",
        }

    def _demo_summarize(self, events):
        return {
            "summary": "Multiple correlated events detected within a 17-second window, involving person detection, badge access, and door activation in a restricted area.",
            "event_count": len(events),
        }
