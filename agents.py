from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from band_layer import BandLayer


class BaseAgent(ABC):
    name = "Base Agent"

    def __init__(self, band: BandLayer) -> None:
        self.band = band

    def read_band(self, channel: str) -> list[dict[str, Any]]:
        return self.band.read_messages(channel)

    def post_band(
        self,
        channel: str,
        message_type: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        return self.band.post_message(
            channel,
            {
                "agent": self.name,
                "type": message_type,
                "payload": payload,
            },
        )

    @abstractmethod
    def run(self, channel: str, request_data: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError


class TriageAgent(BaseAgent):
    name = "Triage Agent"

    def run(self, channel: str, request_data: dict[str, Any]) -> dict[str, Any]:
        messages = self.read_band(channel)
        amount = request_data["amount"]

        missing_fields = [
            field
            for field in [
                "department",
                "item_name",
                "vendor_name",
                "business_justification",
            ]
            if not request_data.get(field)
        ]

        priority = "high" if amount >= 50000 else "medium" if amount >= 10000 else "normal"
        payload = {
            "read_message_count": len(messages),
            "priority": priority,
            "missing_fields": missing_fields,
            "triage_status": "complete" if not missing_fields else "needs_information",
            "summary": f"{request_data['department']} requests {request_data['item_name']}",
        }
        return self.post_band(channel, "triage.completed", payload)


class BudgetAnalysisAgent(BaseAgent):
    name = "Budget Analysis Agent"

    def run(self, channel: str, request_data: dict[str, Any]) -> dict[str, Any]:
        messages = self.read_band(channel)
        amount = request_data["amount"]
        budget = request_data["department_budget"]

        utilization = amount / budget if budget else 1
        score = 10
        findings = []

        if amount > budget:
            score += 65
            budget_status = "over_budget"
            findings.append("Requested amount exceeds available department budget.")
        elif utilization >= 0.75:
            score += 35
            budget_status = "tight_budget"
            findings.append("Request uses at least 75% of available budget.")
        elif utilization >= 0.5:
            score += 20
            budget_status = "moderate_budget_use"
            findings.append("Request uses at least 50% of available budget.")
        else:
            budget_status = "within_budget"
            findings.append("Request is comfortably within available budget.")

        if amount >= 50000:
            score += 15
            findings.append("Large purchase amount requires stronger oversight.")

        payload = {
            "read_message_count": len(messages),
            "budget_risk_score": min(score, 100),
            "budget_risk_level": risk_level(score),
            "budget_status": budget_status,
            "budget_utilization": round(utilization, 2),
            "remaining_budget": budget - amount,
            "findings": findings,
        }
        return self.post_band(channel, "budget.analysis.completed", payload)


class VendorRiskAgent(BaseAgent):
    name = "Vendor Risk Agent"

    def run(self, channel: str, request_data: dict[str, Any]) -> dict[str, Any]:
        messages = self.read_band(channel)
        score = 10
        findings = []
        status = request_data["vendor_status"]
        country = request_data["vendor_country"].strip().lower()

        if status == "new":
            score += 35
            findings.append("New vendor requires onboarding and due diligence.")
        elif status == "conditional":
            score += 25
            findings.append("Vendor has conditional approval status.")
        else:
            findings.append("Vendor is already approved.")

        if country in {"unknown", "restricted", "sanctioned"}:
            score += 45
            findings.append("Vendor country requires enhanced risk review.")

        if request_data["amount"] >= 25000:
            score += 15
            findings.append("Purchase amount increases vendor exposure.")

        payload = {
            "read_message_count": len(messages),
            "vendor_risk_score": min(score, 100),
            "vendor_risk_level": risk_level(score),
            "vendor_status": status,
            "findings": findings,
        }
        return self.post_band(channel, "vendor.risk.completed", payload)


class ComplianceReviewAgent(BaseAgent):
    name = "Compliance Review Agent"

    def run(self, channel: str, request_data: dict[str, Any]) -> dict[str, Any]:
        messages = self.read_band(channel)
        amount = request_data["amount"]
        category = request_data["category"]
        quote_attached = request_data["quote_attached"] == "yes"
        issues = []
        score = 5

        if amount >= 10000 and not quote_attached:
            score += 55
            issues.append("Purchases of $10,000 or more require an attached quote.")

        if category in {"Software", "Professional Services"} and amount >= 25000:
            score += 25
            issues.append("Category and amount require legal or security review.")

        if request_data["business_justification"] and len(request_data["business_justification"]) < 25:
            score += 10
            issues.append("Business justification is short and may need clarification.")

        payload = {
            "read_message_count": len(messages),
            "compliance_risk_score": min(score, 100),
            "compliance_risk_level": risk_level(score),
            "quote_attached": quote_attached,
            "status": "blocked" if any("attached quote" in issue for issue in issues) else "review_required" if issues else "clear",
            "issues": issues or ["No compliance exceptions detected."],
        }
        return self.post_band(channel, "compliance.review.completed", payload)


class DecisionAgent(BaseAgent):
    name = "Decision Agent"

    def run(self, channel: str, request_data: dict[str, Any]) -> dict[str, Any]:
        messages = self.read_band(channel)
        payload_by_type = {message["type"]: message["payload"] for message in messages}

        triage = payload_by_type.get("triage.completed", {})
        budget = payload_by_type.get("budget.analysis.completed", {})
        vendor = payload_by_type.get("vendor.risk.completed", {})
        compliance = payload_by_type.get("compliance.review.completed", {})

        weighted_risk_score = min(
            round(
                budget.get("budget_risk_score", 0) * 0.35
                + vendor.get("vendor_risk_score", 0) * 0.3
                + compliance.get("compliance_risk_score", 0) * 0.35
            ),
            100,
        )
        total_risk_score = max(
            weighted_risk_score,
            budget.get("budget_risk_score", 0),
            vendor.get("vendor_risk_score", 0),
            compliance.get("compliance_risk_score", 0),
        )

        reasons = []
        if triage.get("triage_status") == "needs_information":
            decision = "Rejected"
            reasons.append("Request is missing required information.")
        elif compliance.get("status") == "blocked":
            decision = "Rejected"
            reasons.extend(compliance.get("issues", []))
        elif budget.get("budget_status") == "over_budget":
            decision = "Need Manager Approval"
            reasons.append("Requested amount exceeds available department budget.")
            reasons.append("Manager approval is required before procurement can proceed.")
        elif (
            total_risk_score >= 55
            or request_data["amount"] >= 50000
            or compliance.get("status") == "review_required"
        ):
            decision = "Need Manager Approval"
            reasons.append("Risk or policy threshold requires manager approval.")
            if request_data["amount"] >= 50000:
                reasons.append("Amount is at or above the $50,000 threshold.")
            if compliance.get("status") == "review_required":
                reasons.extend(compliance.get("issues", []))
        else:
            decision = "Approved"
            reasons.append("Risk score and policy checks are within approval limits.")

        payload = {
            "read_message_count": len(messages),
            "decision": decision,
            "risk_score": total_risk_score,
            "risk_level": risk_level(total_risk_score),
            "reasons": reasons,
        }
        return self.post_band(channel, "decision.finalized", payload)


def risk_level(score: int | float) -> str:
    if score >= 70:
        return "high"
    if score >= 40:
        return "medium"
    return "low"


def run_procurement_agents(
    band: BandLayer,
    channel: str,
    request_data: dict[str, Any],
) -> dict[str, Any]:
    agents: list[BaseAgent] = [
        TriageAgent(band),
        BudgetAnalysisAgent(band),
        VendorRiskAgent(band),
        ComplianceReviewAgent(band),
        DecisionAgent(band),
    ]

    final_message = {}
    for agent in agents:
        final_message = agent.run(channel, request_data)

    return final_message
