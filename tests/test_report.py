from risky.models import Risk, SpecialistReport
from risky.report import mermaid_label, render_specialist, risk_mitigation_diagram


def test_mermaid_label_escapes_breaking_characters_and_truncates():
    label = mermaid_label('Use "quotes" <b>[x]</b> {y}\n`z`' + "a" * 100)
    assert not any(c in label for c in '"<>[]{}`\n')
    assert len(label) <= 70 and label.endswith("…")


def test_no_diagram_without_links():
    assert risk_mitigation_diagram([("R1", "t", "high")], []) is None
    assert risk_mitigation_diagram([("R1", "t", "high")], [("act", ["R7"])]) is None


def test_diagram_links_and_severity_classes():
    d = risk_mitigation_diagram([("R1", "a", "high"), ("R2", "b", "low")], [("fix", ["R1", "R2"])])
    assert d is not None
    assert d.splitlines()[0] == "flowchart LR"
    assert 'R1["R1: a"]:::high' in d
    assert "R1 --> M1" in d and "R2 --> M1" in d
    assert "classDef high" in d and "classDef low" in d and "classDef critical" not in d


def test_specialist_render_uses_safe_node_ids():
    report = SpecialistReport(
        domain="security",
        risks=[Risk("SEC-1", "Leak", "desc", "high", "high", ["Encrypt"])],
        open_questions=["Where is data stored?"],
    )
    md = render_specialist(report)
    assert 'SEC_1["SEC-1: Leak"]:::critical' in md and "SEC_1 --> M1" in md
