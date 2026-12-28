"""Check visible homepage numbers against the original resume YAML."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
NUMBER = re.compile(r"\d+(?:[,.]\d+)*%?")
# The requested intermediate PatchGate result is recorded as 21.00 in
# verified-coding-agent/docs/experiments.md (budget_check).
# The explicit Agent v2 label is documented in
# verifiable-sql-agent/docs/experiments.md (38.40% with the guard enabled).
CHART_NUMBERS = {
    "patchgate-budget-result": {"21.0"},
    "querywitness-v2-label": {"2"},
}


class BodyNumbers(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_body = False
        self.chart_item = None
        self.numbers = []

    def handle_starttag(self, tag, attrs):
        if tag == "body":
            self.in_body = True
        if self.in_body and tag in {"span", "strong"}:
            self.chart_item = dict(attrs).get("id")

    def handle_endtag(self, tag):
        if tag == "body":
            self.in_body = False
        if tag in {"span", "strong"}:
            self.chart_item = None

    def handle_data(self, data):
        if self.in_body:
            self.numbers.extend(
                (self.getpos()[0], number, self.chart_item)
                for number in NUMBER.findall(data)
            )


def main():
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("yaml", type=Path, help="Path to the original resume YAML")
    resume = arguments.parse_args().yaml.read_text(encoding="utf-8-sig")
    resume_numbers = set(NUMBER.findall(resume))

    page = BodyNumbers()
    page.feed((ROOT / "index.html").read_text(encoding="utf-8-sig"))
    page.close()
    if not page.numbers:
        arguments.exit(1, "No numbers found in the page body.\n")

    unexpected = [
        (line, number) for line, number, chart_item in page.numbers
        if number not in resume_numbers and number not in CHART_NUMBERS.get(chart_item, ())
    ]
    if unexpected:
        for line, number in unexpected:
            print(f"index.html:{line}: number {number!r} is missing from the source YAML")
        return 1

    print(f"Checked {len(page.numbers)} body number occurrences against the YAML and chart exception.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
