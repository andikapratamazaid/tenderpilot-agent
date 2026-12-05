"""TenderPilot pipeline: orchestrates the five agent stages."""
import os

from . import parser as parser_mod
from . import extractors, matrix as matrix_mod, gonogo, reporter


def analyze(pdf_path: str) -> dict:
    parsed = parser_mod.parse_pdf(pdf_path)
    sentences = parsed["sentences"]
    facts = extractors.extract_commercial(sentences)
    facts += extractors.llm_extract(sentences)  # no-op without API key
    requirements = extractors.extract_requirements(sentences)
    project_info = extractors.extract_project_info(sentences)
    matrix_rows = matrix_mod.build_matrix(facts, requirements)
    assessment = gonogo.assess(facts, requirements, parsed["page_count"])
    result = {
        "meta": {
            "file_name": os.path.basename(pdf_path),
            "page_count": parsed["page_count"],
            "sections": parsed["sections"],
            "project_info": project_info,
            "fact_count": len(facts),
            "requirement_count": len(requirements),
        },
        "facts": facts,
        "requirements": requirements,
        "matrix": matrix_rows,
        "gonogo": assessment,
        "_sentences": sentences,
        "_parsed": parsed,
    }
    return result


def analyze_to_files(pdf_path: str, outdir: str) -> dict:
    result = analyze(pdf_path)
    paths = reporter.save_all(result, outdir)
    result["output_files"] = paths
    return result
