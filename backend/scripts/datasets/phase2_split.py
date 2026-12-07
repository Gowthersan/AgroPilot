"""Deterministic public-development split; unknown plots are never invented."""
from collections import Counter, defaultdict
from hashlib import sha256

SEED = "agropilot-phase2-public-v1"
RATIOS = {"train": 0.70, "validation": 0.15, "test": 0.15}


def assign_splits(records):
    groups = defaultdict(list)
    for row in records:
        row["split"] = "excluded"
        if row["eligible_primary"]:
            groups[row["leakage_group_id"]].append(row)
    strata = defaultdict(list)
    for group_id, rows in sorted(groups.items()):
        pretrain = any(row["recommended_use"] == "pretraining" for row in rows)
        original_test = any(row.get("original_split") == "test" and row["source"] == "plantdoc" for row in rows)
        domains = {row["domain"] for row in rows}
        if len(domains) > 1 or (pretrain and original_test):
            for row in rows:
                row["eligible_primary"] = False
                row.setdefault("exclusion_reasons", []).append("conflicting_split_constraints")
            continue
        if pretrain:
            split = "pretrain"
        elif any(row["domain"] == "out_of_domain" for row in rows):
            split = "ood_validation" if int(sha256(f"{SEED}/{group_id}".encode()).hexdigest(), 16) % 2 else "ood_test"
        elif original_test:
            split = "test"
        else:
            key = tuple(sorted({row["class_key"] for row in rows}))
            strata[key].append((group_id, rows))
            continue
        for row in rows:
            row["split"] = split
    for key, groups_in_class in sorted(strata.items()):
        ordered = sorted(groups_in_class, key=lambda item: sha256(f"{SEED}/{item[0]}".encode()).hexdigest())
        total = sum(len(rows) for _, rows in ordered)
        assigned = Counter()
        for _, rows in ordered:
            split = max(RATIOS, key=lambda name: (RATIOS[name] * total - assigned[name], RATIOS[name]))
            for row in rows:
                row["split"] = split
            assigned[split] += len(rows)
    # Excluded variants inherit the kept family's split for auditing, but remain unusable.
    family_split = {r["leakage_group_id"]: r["split"] for r in records if r["eligible_primary"]}
    for row in records:
        row["family_split"] = family_split.get(row["leakage_group_id"], "excluded")
        row["evaluation_scope"] = "public_development_not_field"
    return dict(Counter(row["split"] for row in records if row["eligible_primary"]))


def verify_split_contract(records):
    groups = defaultdict(set)
    for row in records:
        if not row["eligible_primary"]:
            if row["split"] != "excluded":
                raise ValueError("Excluded image entered a partition")
            continue
        if row["split"] not in {*RATIOS, "pretrain", "ood_validation", "ood_test"}:
            raise ValueError("Missing/invalid partition")
        groups[row["leakage_group_id"]].add(row["split"])
        if row["recommended_use"] == "pretraining" and row["split"] != "pretrain":
            raise ValueError("Pretraining source entered development evaluation")
        if row["domain"] == "out_of_domain" and not row["split"].startswith("ood_"):
            raise ValueError("OOD mixed into disease taxonomy training")
        if row["domain"] == "in_domain" and row["split"].startswith("ood_"):
            raise ValueError("Disease image entered OOD evaluation")
        if row["source"] == "plantdoc" and row.get("original_split") == "test" and row["split"] != "test":
            raise ValueError("Original PlantDoc test moved to another partition")
    if any(len(splits) > 1 for splits in groups.values()):
        raise ValueError("Leakage group crosses partitions")
