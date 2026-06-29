from __future__ import annotations

from collections import Counter
from typing import Any

from .artifact_manager import ArtifactManager
from .ingestion import extract_source_content
from .llm_client import call_llm, parse_llm_json_or_fallback
from .prompt_builder import PromptTemplateManager

LAYER_NAMES = {
    1: "Data Ingestion",
    2: "Evidence Extraction",
    3: "Cross-Source Synthesis",
    4: "Mechanism Mapping",
    5: "Gap Analysis",
    6: "Analogy and Transfer",
    7: "Hypothesis Generation",
    8: "Falsification and Testing",
    9: "Ranking and Prioritization",
    10: "Scientific Opportunity and Research Roadmap",
}

TEMPLATE_BY_LAYER = {
    2: "literature_extraction.txt",
    3: "synthesis.txt",
    4: "mechanism_mapping.txt",
    5: "gap_analysis.txt",
    6: "analogy_generation.txt",
    7: "hypothesis_generation.txt",
    8: "falsification.txt",
    9: "ranking.txt",
    10: "scientific_opportunity_generation.txt",
}


def layer1_ingestion(sources: list[dict[str, Any]], manager: ArtifactManager) -> dict[str, Any]:
    extracted = [extract_source_content(s) for s in sources]
    inventory = [{k: v for k, v in s.items() if k != "content"} for s in extracted]
    artifact = manager.build_artifact(
        1, LAYER_NAMES[1], inventory,
        {"data_inventory": inventory, "extracted_source_count": len(extracted), "sources_with_content": extracted},
        summary=f"Registered and extracted {len(extracted)} scientific input source(s).",
        limitations=["Text extraction quality depends on source format and OCR availability.", "Visual semantic extraction is intentionally basic until connected to a vision model."],
        provenance={"source_ids": [s.get("source_id") for s in extracted]},
        next_layer_inputs={"sources_with_content": extracted},
    )
    manager.save_both(artifact)
    return artifact


def heuristic_evidence_from_source(source: dict[str, Any]) -> dict[str, Any]:
    content = source.get("content")
    text = str(content)[:5000]
    observations = []
    measurements = []
    variables = []
    if isinstance(content, dict):
        if "columns" in content:
            variables = content.get("columns", [])
            measurements.append({"type": "tabular_summary", "value": content.get("numeric_describe", {}), "source_id": source.get("source_id")})
        if "size" in content:
            observations.append({"observation": f"Image loaded with size {content.get('size')}", "source_id": source.get("source_id")})
    else:
        for line in text.splitlines()[:80]:
            clean = line.strip()
            if len(clean) > 30:
                observations.append({"observation": clean[:300], "source_id": source.get("source_id")})
                if len(observations) >= 8:
                    break
    return {
        "source_id": source.get("source_id"),
        "source_type": source.get("source_type"),
        "claims": [],
        "observations": observations,
        "measurements": measurements,
        "assumptions": [],
        "methods": [],
        "variables": variables,
        "uncertainties": [],
        "limitations": [],
        "conclusions": [],
        "llm_enrichment": None,
    }


def run_llm_layer(layer_number: int, prior_artifacts: list[dict[str, Any]], manager: ArtifactManager, desired_methods: str, undesired_methods: str, schema: dict[str, Any] | None = None) -> dict[str, Any]:
    ptm = PromptTemplateManager()
    prompt = ptm.build(
        TEMPLATE_BY_LAYER.get(layer_number, "artifact_generation.txt"),
        LAYER_NAMES[layer_number],
        prior_artifacts[-1].get("next_layer_inputs", prior_artifacts[-1].get("structured_results")),
        prior_artifacts,
        desired_methods,
        undesired_methods,
        "Markdown sections with evidence/inference/speculation clearly separated.",
        schema,
    )
    raw = call_llm(prompt)
    fallback = {"llm_placeholder_result": raw, "generated_items": []}
    parsed = parse_llm_json_or_fallback(raw, fallback)
    structured = heuristic_structured_layer(layer_number, prior_artifacts, parsed)
    artifact = manager.build_artifact(
        layer_number, LAYER_NAMES[layer_number], collect_input_sources(prior_artifacts), structured,
        summary=structured.get("summary", f"Layer {layer_number} artifact generated with heuristic logic and LLM placeholder output."),
        uncertainties=structured.get("uncertainties", ["LLM placeholder used; replace call_llm for domain-rich reasoning."]),
        assumptions=structured.get("assumptions", []),
        limitations=structured.get("limitations", ["First working version emphasizes stable architecture over domain-specific inference."]),
        provenance={"parent_artifact_ids": [a.get("artifact_id") for a in prior_artifacts], "llm_response": parsed},
        next_layer_inputs=structured,
    )
    manager.save_both(artifact)
    if layer_number in {7, 8, 9, 10}:
        rows = structured.get("candidate_hypotheses") or structured.get("ranked_hypotheses") or structured.get("questions") or []
        if isinstance(rows, list):
            manager.save_csv(rows, f"layer_{layer_number}_{artifact['artifact_id']}")
    return artifact


def layer2_evidence(layer1: dict[str, Any], manager: ArtifactManager, desired_methods: str, undesired_methods: str) -> dict[str, Any]:
    sources = layer1["next_layer_inputs"].get("sources_with_content", [])
    extracted = [heuristic_evidence_from_source(s) for s in sources]
    artifact = manager.build_artifact(
        2, LAYER_NAMES[2], collect_input_sources([layer1]),
        {"source_evidence": extracted, "summary": "Extracted initial claims, observations, measurements, and variables."},
        summary="Extracted structured evidence using deterministic parsing; LLM enrichment hook is available.",
        uncertainties=["Claims in prose are not fully semantically classified until a real LLM is connected."],
        provenance={"parent_artifact_ids": [layer1.get("artifact_id")]},
        next_layer_inputs={"source_evidence": extracted},
    )
    manager.save_both(artifact)
    return artifact


def collect_input_sources(artifacts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for art in artifacts:
        out.extend(art.get("input_sources", []))
    seen = set(); unique = []
    for s in out:
        key = s.get("source_id") or s.get("file_name") or str(s)
        if key not in seen:
            seen.add(key); unique.append(s)
    return unique


def heuristic_structured_layer(layer: int, prior: list[dict[str, Any]], parsed: dict[str, Any]) -> dict[str, Any]:
    evidence = prior[-1].get("next_layer_inputs", {})
    if layer == 3:
        vars_ = []
        for item in evidence.get("source_evidence", []):
            vars_.extend(item.get("variables", []))
        repeated = [v for v, c in Counter(vars_).items() if c > 1]
        return {"summary": "Compared extracted evidence across sources.", "convergent_findings": [], "conflicting_findings": [], "repeated_variables": repeated, "cross_source_links": [], "disagreements": [], "possible_explanations_for_disagreement": [], "llm_result": parsed}
    if layer == 4:
        return {"summary": "Constructed candidate mechanism placeholders.", "candidate_mechanisms": [], "variable_relationships": [], "causal_links": [], "model_relationships": [], "confidence_scores": [], "supporting_evidence": [], "llm_result": parsed}
    if layer == 5:
        return {"summary": "Identified initial knowledge gaps and unresolved tensions.", "knowledge_gaps": ["Connect a real LLM or domain rules to convert evidence into specific gaps."], "missing_measurements": [], "unexplained_results": [], "weak_assumptions": [], "under_tested_variables": [], "unresolved_contradictions": [], "llm_result": parsed}
    if layer == 6:
        return {"summary": "Generated analogy-transfer scaffold.", "analogies": [], "transferred_mechanisms": [], "external_scientific_domains": [], "relevance_scores": [], "risks_of_false_analogy": [], "testable_implications": [], "llm_result": parsed}
    if layer == 7:
        hyps = [candidate_hypothesis(i) for i in range(1, 6)]
        return {"summary": "Generated candidate hypothesis templates ready for LLM/domain enrichment.", "candidate_hypotheses": hyps, "llm_result": parsed}
    if layer == 8:
        tests = [{"hypothesis_id": f"H{i}", "falsification_tests": ["Define a measurable prediction; reject if effect direction or magnitude fails pre-registered criterion."], "proposed_experiments": [], "proposed_simulations": [], "controls": [], "statistical_checks": ["Power analysis", "Sensitivity analysis", "Multiple-comparison control"]} for i in range(1, 6)]
        return {"summary": "Created falsification and testing scaffold.", "falsification_tests": tests, "llm_result": parsed}
    if layer == 9:
        ranked = [{"hypothesis_id": f"H{i}", "novelty": 3, "plausibility": 3, "testability": 4, "feasibility": 4, "expected_information_gain": 4, "scientific_impact": 3, "artifact_risk": 3, "priority_rank": i, "score_rationale": "Placeholder scoring; replace with domain-informed ranking."} for i in range(1, 6)]
        return {"summary": "Ranked hypothesis placeholders across required dimensions.", "ranked_hypotheses": ranked, "prioritization_summary": "Use real evidence extraction to update scores.", "llm_result": parsed}
    if layer == 10:
        questions = [{"question": f"Testable unanswered question {i}", "why_it_matters": "Clarifies an unresolved mechanism or evidence gap.", "current_evidence": [], "knowledge_gap_addressed": "To be filled from enriched evidence.", "existing_tools": ["Existing datasets", "Simulation", "Targeted experiment"], "expected_information_gain": 4, "feasibility_score": 4, "novelty_score": 3, "scientific_impact_score": 3, "priority_rank": i, "source_references": [], "artifact_references": [a.get("artifact_id") for a in prior]} for i in range(1, 11)]
        return {"summary": "Produced final opportunity roadmap scaffold.", "prioritized_scientific_opportunities": [], "questions": questions, "mechanistic_hypotheses": [candidate_hypothesis(i) for i in range(1, 6)], "most_immediately_testable": questions[:3], "requires_new_data_collection": questions[3:6], "addressable_through_simulation": questions[6:8], "addressable_by_reanalysis": questions[8:], "recommended_next_action": "Run the highest-priority dataset reanalysis or simulation that directly falsifies the top-ranked hypothesis.", "supported_conclusions": [], "speculative_ideas": questions, "llm_result": parsed}
    return {"summary": "Generated layer artifact.", "llm_result": parsed}


def candidate_hypothesis(i: int) -> dict[str, Any]:
    return {
        "hypothesis_id": f"H{i}",
        "hypothesis_title": f"Candidate mechanistic hypothesis {i}",
        "mechanistic_explanation": "Placeholder: connect variables, conditions, and observations with a falsifiable mechanism.",
        "evidence_supporting_it": [],
        "evidence_against_it": [],
        "key_assumptions": [],
        "novel_prediction": "A measurable variable changes under a specified perturbation or parameter regime.",
        "testable_variables": [],
        "proposed_experiment": "Specify controlled perturbation and measurement endpoint.",
        "proposed_simulation": "Run parameter sweep and compare predicted signatures to data.",
        "proposed_dataset_reanalysis": "Reanalyze existing dataset for predicted pattern and confounders.",
        "visual_data_check": "Check images/plots for predicted spatial, temporal, or morphological signature where relevant.",
        "falsification_criterion": "Reject if pre-specified predicted effect is absent or contradicted by controlled evidence.",
        "expected_result_if_true": "Prediction appears consistently across independent evidence streams.",
        "expected_result_if_false": "Prediction fails under adequate controls and sensitivity checks.",
        "feasibility_score": 4,
        "novelty_score": 3,
        "scientific_impact_score": 3,
        "expected_information_gain_score": 4,
        "confidence_score": 2,
        "required_data_or_tools": [],
        "source_references": [],
        "artifact_references": [],
    }


def run_full_pipeline(sources: list[dict[str, Any]], desired_methods: str, undesired_methods: str, manager: ArtifactManager | None = None) -> list[dict[str, Any]]:
    manager = manager or ArtifactManager()
    artifacts = []
    l1 = layer1_ingestion(sources, manager); artifacts.append(l1)
    l2 = layer2_evidence(l1, manager, desired_methods, undesired_methods); artifacts.append(l2)
    for layer in range(3, 11):
        artifacts.append(run_llm_layer(layer, artifacts, manager, desired_methods, undesired_methods))
    return artifacts
