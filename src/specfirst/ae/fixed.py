"""One fixed-width text page from a composed AE grid. Widths count code points."""

from .view import ViewError


def _line(value):
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ViewError("Expected nonblank, printable, single-line text")


def validate_fixed(opts, spec):
    lengths = {"margin": 0, "indent": 0, "rule_width": 1}
    flags = {"gap_after_soc", "gap_between_blocks", "pad_gaps"}
    text = {"statistic", "heading", "header_rule", "rule"}
    keys = {*lengths, *flags, *text, "header", "footer", "gap_before", "widths"}
    if not isinstance(opts, dict) or set(opts) - keys:
        raise ViewError("Invalid fixed layout option")
    widths = opts.get("widths")
    count = len(spec["view"]["arms"]) + (spec.get("total", {}).get("rule", "none") != "none")
    if (not isinstance(widths, list) or len(widths) != count + 1
            or any(type(w) is not int or w < 1 for w in widths)):
        raise ViewError("Expected a positive width for the stub and each visible column")
    for key, minimum in lengths.items():
        if key in opts and (type(opts[key]) is not int or opts[key] < minimum):
            raise ViewError(f"Invalid fixed layout {key}")
    for key in sorted(flags.intersection(opts)):
        if not isinstance(opts[key], bool):
            raise ViewError(f"Expected a boolean for {key}")
    for key in sorted(text.intersection(opts)):
        _line(opts[key])
    for key in ("rule", "header_rule"):
        if key in opts and len(opts[key]) != 1:
            raise ViewError("Expected one printable rule character")
    for key in ("header", "footer", "gap_before"):
        if not isinstance(opts.get(key, []), list):
            raise ViewError(f"Expected a list for {key}")
        for value in opts.get(key, []):
            _line(value)
    if "header_rule" in opts and not opts.get("header"):
        raise ViewError("A header rule requires a page header")
    before = opts.get("gap_before", [])
    if len(set(before)) != len(before) or set(before) - {r["id"] for r in spec.get("summary", [])}:
        raise ViewError("Expected distinct summary request IDs for gap_before")


def render(table, opts):
    """Return LF-terminated text and annotate row positions on the display copy."""
    widths = opts["widths"]
    margin = " " * opts.get("margin", 0)
    indent = " " * opts.get("indent", 2)
    line_width = opts.get("rule_width", sum(widths))
    rule = opts.get("rule", "-") * line_width
    gap = margin + (" " * sum(widths) if opts.get("pad_gaps") else "")
    lines = []

    def prose(values):
        for value in values:
            _line(value)
            lines.append(margin + value)

    def fields(label, values):
        parts = []
        for i, (value, width) in enumerate(zip([label, *values], widths, strict=True)):
            if not value.isprintable() or len(value) > width:
                raise ViewError(f"Invalid text or insufficient width for column {i}")
            parts.append(f"{value:^{width}}" if i else value.ljust(width))
        lines.append(margin + "".join(parts))

    if opts.get("header"):
        border = opts.get("header_rule", "") * line_width
        if border:
            lines.append(border)
        prose(opts["header"])
        if border:
            lines.append(border)
        lines.append("")
    if "heading" in opts:
        prose([opts["heading"] + " " + table["output_id"]])
    prose(table.get("titles", []))
    prose([table[k] for k in ("subtitle", "population") if k in table])
    if lines and lines[-1]:
        lines.append("")
    lines.append(rule)
    fields(table.get("stub", ""), [c["label"] for c in table["columns"]])
    header, *body = table["rows"]
    fields("", [c["text"] for c in header["cells"]])
    header["line"] = len(lines)
    if "statistic" in opts:
        fields(opts["statistic"], [opts["statistic"]] * len(table["columns"]))
    lines.append(margin + rule)
    for i, row in enumerate(body):
        if row.get("request") in opts.get("gap_before", []) or (
            i and opts.get("gap_between_blocks") and body[i-1]["family"] != row["family"]
        ):
            lines.append(gap)
        if "section_label" in row:
            prose([row["section_label"]])
        _line(row["source_label"])
        label = indent * row.get("indent", 0) + row["label"]
        fields(label, [c["text"] for c in row["cells"]])
        row["line"] = len(lines)
        if opts.get("gap_after_soc") and row["role"] in ("soc", "pt") and (
                i + 1 == len(body) or body[i+1]["role"] != "pt"):
            lines.append(gap)
    lines.append(rule)
    for section in (table.get("footnotes"), opts.get("footer")):
        if section:
            lines.append("")
            prose(section)
    if "draft" in table:
        lines.append("")
        prose([table["draft"]])
    return "\n".join([*lines, ""])
