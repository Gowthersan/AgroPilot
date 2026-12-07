"""Apply auditable visual-QC decisions without adjudicating disease annotations."""
from collections import defaultdict

from unified_quality import assign_leakage_groups


def curate(records, metrics, decisions, candidates):
    by_id = {r["id"]: r for r in records}
    inspected = {r["id"]: r for r in metrics}
    candidate_keys = {(tuple(sorted((p["left"], p["right"]))), p.get("method", "")) for p in candidates}
    reviewed = {}
    for decision in decisions:
        key = (tuple(sorted((decision["left"], decision["right"]))), decision.get("method", ""))
        if key not in candidate_keys or decision["decision"] not in {"duplicate", "different", "same_subject", "uncertain"}:
            raise ValueError("Invalid visual QC decision or unknown candidate")
        if key in reviewed and reviewed[key] != decision["decision"]:
            raise ValueError("Contradictory visual QC decisions")
        reviewed[key] = decision["decision"]
    for row in records:
        row["v1_eligible_primary"] = row["eligible_primary"]
        row["exclusion_reasons"] = [] if row["eligible_primary"] else ["v1_exclusion_or_variant"]
        row["qc_review_status"] = "not_selected_variant"
        if row["id"] in inspected:
            result = inspected[row["id"]]
            row.update({key: value for key, value in result.items() if key != "id"})
            row["qc_review_status"] = "automated_screening"
            if result["automatic_unusable"]:
                row["eligible_primary"] = False
                row["exclusion_reasons"].append("unusable_technical_screen")
    parent = {r["id"]: r["id"] for r in records}

    def root(identifier):
        while parent[identifier] != identifier:
            parent[identifier] = parent[parent[identifier]]
            identifier = parent[identifier]
        return identifier

    for decision in decisions:
        if decision["left"] not in by_id or decision["right"] not in by_id:
            raise ValueError("Unknown image in visual QC decisions")
        for identifier in (decision["left"], decision["right"]):
            by_id[identifier]["qc_review_status"] = "agent_visual_review"
        if decision["decision"] == "duplicate":
            a, b = root(decision["left"]), root(decision["right"])
            parent[max(a, b)] = min(a, b)
    groups = defaultdict(list)
    for row in records:
        groups[root(row["id"])].append(row)
    for rows in groups.values():
        if len(rows) == 1:
            continue
        conflict = len({r["class_key"] for r in rows}) > 1
        eligible = sorted((r for r in rows if r["eligible_primary"]), key=lambda r: r["id"])
        keep = eligible[0]["id"] if eligible else None
        for row in rows:
            if conflict or (row["eligible_primary"] and row["id"] != keep):
                row["eligible_primary"] = False
                row["exclusion_reasons"].append("perceptual_label_conflict" if conflict else "perceptual_duplicate")
            row["perceptual_duplicate_group"] = root(row["id"])
    assign_leakage_groups(records, candidates)
    return records
