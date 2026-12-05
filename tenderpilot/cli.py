"""Command line interface: python -m tenderpilot.cli analyze <file.pdf> --out <dir>"""
import argparse
import json
import os
import sys

from .pipeline import analyze
from . import reporter, qa as qa_mod


def _public(result):
    return {k: v for k, v in result.items() if not k.startswith("_")}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="tenderpilot")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pa = sub.add_parser("analyze")
    pa.add_argument("pdf")
    pa.add_argument("--out", default="outputs")
    pq = sub.add_parser("ask")
    pq.add_argument("analysis_json")
    pq.add_argument("question")
    args = ap.parse_args(argv)

    if args.cmd == "analyze":
        result = analyze(args.pdf)
        paths = reporter.save_all(result, args.out)
        base = os.path.splitext(os.path.basename(args.pdf))[0]
        jpath = os.path.join(args.out, base + "_analysis.json")
        with open(jpath, "w", encoding="utf-8") as fh:
            json.dump(_public(result), fh, indent=2, ensure_ascii=False)
        print(f"Analysed {args.pdf}: {result['meta']['page_count']} pages, "
              f"{len(result['facts'])} facts, {len(result['matrix'])} matrix rows, "
              f"score {result['gonogo']['score']} ({result['gonogo']['recommendation']})")
        for k, v in paths.items():
            print(f"  {k}: {v}")
        print(f"  analysis_json: {jpath}")
        return 0
    if args.cmd == "ask":
        # Re-analyse from the PDF path recorded in the JSON for full sentence search
        with open(args.analysis_json, encoding="utf-8") as fh:
            stored = json.load(fh)
        pdf = stored["meta"].get("_pdf_path")
        if pdf and os.path.exists(pdf):
            result = analyze(pdf)
        else:
            result = stored
            result["_sentences"] = []
        print(json.dumps(qa_mod.answer(result, args.question), indent=2, ensure_ascii=False))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
