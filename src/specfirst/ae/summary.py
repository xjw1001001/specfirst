"""Lower additional summary rows to the house's existing analysis methods."""

from copy import deepcopy

from specfirst.compile import compiler

FAMILY = "tfl-ae-summary"
SOC = "tfl-ae-soc-pt"


def reads(doc, code):
    """Use the compiled house predicates, including the dependencies of native rows."""
    def find(kind, name):
        return next((x for x in doc[kind] if x["id"] == name), None)

    analysis = find("analyses", "An_AESUM_" + code)
    return {c for d, c in compiler.analysis_reads(analysis, find) if d == "ADAE"}


def _new_analysis(template, aid, label, subset, events):
    item = deepcopy(template)
    item.update(id=aid, name=label, dataSubsetId=subset)
    if events:
        item.update(methodId="Mth_EventCount", variable="AESEQ")
        item.pop("referencedAnalysisOperations")
    else:
        for ref in item["referencedAnalysisOperations"]:
            if ref["analysisId"] == template["id"]:
                ref["analysisId"] = aid
    return item


def extend(compiled, house, rows, flags):
    """Keep row order and ARD links, including for alternating subjects and events."""
    doc = compiled.ars
    layout = compiled.layouts[FAMILY]
    header, body = layout["rows"]
    blocks = []
    templates = {a["id"]: a for a in doc["analyses"] if a["id"].startswith("An_AESUM_")}
    variants = ["", "_Tot"] if "An_AESUM_N_Tot" in templates else [""]
    ordered = [templates["An_AESUM_N" + suffix] for suffix in variants]
    if any(row.get("measure") == "events" for row in rows):
        methods = house.read(house.ars["common"])["reporting_event"]["methods"]
        if not any(m["id"] == "Mth_EventCount" for m in doc["methods"]):
            doc["methods"].append(next(m for m in methods if m["id"] == "Mth_EventCount"))

    previous = None
    for index, row in enumerate(rows, 1):
        label = row.get("label", row["id"])
        measure = row.get("measure", "subjects")
        if measure == "population":
            # The ADSL analyses already exist for every header, including totals.
            aid = "An_AESUM_N"
        elif "native" in row:
            aid = "An_AESUM_" + row["native"]
            ordered.extend(templates[aid + suffix] for suffix in variants)
        else:
            aid = f"An_AESUM_View{index}"
            subset = "Dss_TEAE"
            if row["id"] in flags:
                subset = f"Dss_AE_View{index}"
                doc["dataSubsets"].append({
                    "id": subset, "name": label, "level": 1, "order": 1,
                    "condition": {"dataset": "ADAE", "variable": flags[row["id"]],
                                  "comparator": "EQ", "value": ["Y"]},
                })
            for suffix in variants:
                template = templates["An_AESUM_ANY" + suffix]
                ordered.append(_new_analysis(template, aid + suffix, label, subset,
                                             measure == "events"))
        if measure != previous:
            if measure == "population":
                block = {"kind": "analyses", "cell": "{n}",
                         "parts": {"n": {"operation": "Mth_Count_n", "pattern": "XX"}}}
            elif measure == "events":
                block = {"kind": "analyses", "cell": "{e}",
                         "parts": {"e": {"operation": "Mth_EventCount_n", "pattern": "XX"}}}
            else:
                block = deepcopy(body)
            blocks.append({**block, "analyses": []})
            previous = measure
        blocks[-1]["analyses"].append({"id": aid, "label": label})

    doc["analyses"] = [a for a in doc["analyses"] if a["id"] not in templates] + ordered
    contents = doc["mainListOfContents"]["contentsList"]["listItems"]
    item = next(x for x in contents if x["outputId"] == layout["output"])
    item["sublist"]["listItems"] = [
        {"name": a["name"], "level": 2, "order": i, "analysisId": a["id"]}
        for i, a in enumerate(ordered, 1)
    ]
    layout["rows"] = [header, *blocks]
    compiler.prune_ars(doc)
    compiled.files[f"layout/{FAMILY}.json"] = compiler.canonical_json(layout)
    compiled.files["ars/reporting-event.json"] = compiler.canonical_json(doc)
