"""
Transparent, rule-based safety + recovery + value engine.

Deliberately NOT an LLM call: e-waste safety classification must be
auditable and reproducible, so every rule lives here in plain Python data
structures that a reviewer (or an SIH judge) can read top to bottom.

All three concerns share ONE lookup keyed by class name so they can never
drift out of sync:
    - recovery category   (Reusable / Recyclable / Hazardous / Needs Review)
    - risk level + safety guidance
    - indicative recovery value range (INR, per detected unit)

To add a new component class: add it to backend/config.py CLASS_NAMES AND
add a matching entry below. Nothing else needs to change.
"""
from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass(frozen=True)
class ComponentRule:
    category: str            # Reusable | Recyclable | Hazardous | Needs Review
    risk_level: str          # None | Low | Medium | High | Critical
    safety_guidance: str
    recovery_action: str
    value_min: float         # indicative INR, per unit, LOW estimate
    value_max: float         # indicative INR, per unit, HIGH estimate


# ---------------------------------------------------------------------------
# Centralized rule table
# ---------------------------------------------------------------------------
RULES: Dict[str, ComponentRule] = {
    "battery": ComponentRule(
        category="Hazardous",
        risk_level="High",
        safety_guidance=(
            "Treat as hazardous. Do not puncture, crush, short-circuit, or expose to "
            "heat. Leaking, swollen, or damaged batteries should be isolated "
            "immediately and handed to an authorized hazardous-waste/e-waste "
            "collection point. Use gloves and eye protection when handling."
        ),
        recovery_action="Route to certified hazardous e-waste collector — do not disassemble.",
        value_min=5, value_max=40,
    ),
    "pcb": ComponentRule(
        category="Recyclable",
        risk_level="Medium",
        safety_guidance=(
            "Printed circuit boards may contain lead solder and other metals. "
            "Avoid inhaling dust when handling broken boards; wear gloves and a mask "
            "if breaking the board down further."
        ),
        recovery_action="Send to a certified PCB/e-waste recycler for metal recovery.",
        value_min=20, value_max=150,
    ),
    "copper_wire": ComponentRule(
        category="Recyclable",
        risk_level="Low",
        safety_guidance=(
            "Generally low risk. Avoid burning insulation to expose copper — this "
            "releases toxic fumes and is illegal in most jurisdictions."
        ),
        recovery_action="Strip insulation mechanically (not by burning) and sell as scrap copper.",
        value_min=30, value_max=90,
    ),
    "ram": ComponentRule(
        category="Reusable",
        risk_level="Low",
        safety_guidance="Low risk. Handle by the edges to avoid static damage or personal injury.",
        recovery_action="Test functionality; resell/reuse if working, otherwise recycle for gold/metal content.",
        value_min=50, value_max=400,
    ),
    "hard_disk": ComponentRule(
        category="Reusable",
        risk_level="Low",
        safety_guidance=(
            "Low physical risk. NOTE: may contain sensitive data — ensure data "
            "is wiped/destroyed per organizational policy before reuse or resale."
        ),
        recovery_action="Wipe data, test functionality; reuse if working, else recycle for rare-earth magnets and metal.",
        value_min=100, value_max=800,
    ),
    "connector": ComponentRule(
        category="Recyclable",
        risk_level="Low",
        safety_guidance="Low risk. Sharp pins on some connectors — handle carefully.",
        recovery_action="Sort by connector type; recycle for plastic/metal content.",
        value_min=2, value_max=15,
    ),
    "capacitor": ComponentRule(
        category="Needs Review",
        risk_level="Medium",
        safety_guidance=(
            "Large capacitors can retain electrical charge even when unpowered. "
            "Do not touch terminals directly. Older electrolytic capacitors may "
            "leak; some legacy types may contain hazardous dielectric fluid — "
            "have a trained technician discharge and inspect before handling."
        ),
        recovery_action="Have a trained technician safely discharge before recycling.",
        value_min=1, value_max=20,
    ),
    "ic": ComponentRule(
        category="Recyclable",
        risk_level="Low",
        safety_guidance="Low risk. Handle by the edges to avoid pin damage.",
        recovery_action="Sort and recycle; some ICs may be reusable if desoldered without damage.",
        value_min=1, value_max=25,
    ),
    "speaker": ComponentRule(
        category="Reusable",
        risk_level="Low",
        safety_guidance="Low risk. Contains a magnet — keep away from magnetic storage media.",
        recovery_action="Test functionality; reuse if working, else recycle for magnet/copper coil.",
        value_min=10, value_max=100,
    ),
    "display": ComponentRule(
        category="Reusable",
        risk_level="Medium",
        safety_guidance=(
            "Screens can shatter and cause cuts. Older LCD backlights may contain "
            "mercury; handle broken screens with gloves and avoid inhaling dust."
        ),
        recovery_action="Test functionality; reuse if working, else send to specialized display recycler.",
        value_min=50, value_max=500,
    ),
}

RISK_ORDER = ["None", "Low", "Medium", "High", "Critical"]
CATEGORY_PRIORITY = ["Hazardous", "Needs Review", "Recyclable", "Reusable"]


def get_rule(component_name: str) -> ComponentRule:
    """Look up the rule for a component; default to a safe 'Needs Review' if unknown."""
    return RULES.get(
        component_name,
        ComponentRule(
            category="Needs Review",
            risk_level="Medium",
            safety_guidance="Unrecognized component — have it manually reviewed by a trained handler.",
            recovery_action="Manual review required.",
            value_min=0, value_max=0,
        ),
    )


def worst_risk(levels: List[str]) -> str:
    """Return the highest-severity risk level from a list."""
    if not levels:
        return "None"
    return max(levels, key=lambda lvl: RISK_ORDER.index(lvl) if lvl in RISK_ORDER else 0)


def dominant_category(categories: List[str]) -> str:
    """Pick the most safety-relevant category to headline a multi-component scan."""
    if not categories:
        return "Needs Review"
    for cat in CATEGORY_PRIORITY:
        if cat in categories:
            return cat
    return categories[0]
