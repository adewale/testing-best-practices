"""Replay a benign skill-content move through the pinned native materializer."""
import json
from pathlib import Path
import sys
import tempfile

SOURCE = Path(__file__).resolve().parents[3] / "sources" / "skill-eval-harness"
sys.path[:0] = [str(SOURCE), str(SOURCE / "tests")]
from helpers import make_eval_repo
import skill_benchmark as harness

INTRO = "---\nname: sample\ndescription: Use this guide to format a date.\n---\n# Dates\n\n"
TARGET = "## Display\n\n- Print the four-digit year.\n- Retain the month.\n\n"
KEEP = "## Calendar\n\nKeep the calendar legend.\n"
LINK = "Read the [format guide](references/format.md).\n"
ROOT_FILE = "skills/sample/SKILL.md"
REF = "references/format.md"

def treatment(label, mechanism, target):
    return {"id":label, "removed_component":label, "mechanism":mechanism, "target":target}

def execute(tmp, mechanism, target, moved):
    entry = INTRO + ("" if moved else TARGET) + KEEP + LINK
    guide = "# Format\n\n" + (TARGET if moved else "") + KEEP
    manifest_path = make_eval_repo(tmp, skill_name="sample", skill_text=entry,
        references={REF:guide, "references/units.md":"# Units\n\nUse days.\n"})
    manifest = harness.validate_manifest(manifest_path)
    ablation = treatment("remove-format", mechanism, target)
    try:
        result = harness.materialize_ablation(harness.repo_root_for_manifest(manifest_path),
            manifest, ablation, tmp / "arm-output")
    except harness.AblationError as exc:
        return {"error":str(exc)}
    main = Path(result["skill_files"][ROOT_FILE])
    reference = main.parent / REF
    return {"entry_unchanged":main.read_text()==entry,
            "entry_contains_year_rule":"Print the four-digit year" in main.read_text(),
            "entry_kept_calendar":KEEP in main.read_text(),
            "reference_exists":reference.exists(),
            "reference_unchanged":reference.exists() and reference.read_text()==guide,
            "sibling_unchanged":(main.parent/"references/units.md").read_text()=="# Units\n\nUse days.\n"}

def main():
    outcomes = {}
    with tempfile.TemporaryDirectory(prefix="reference-section-audit-") as td:
        for mechanism,target in (("section",{"heading":"## Display"}),
                ("list_item",{"section":"## Display","contains":["four-digit year"]})):
            in_entry = execute(Path(td)/(mechanism+"-entry"), mechanism, target, False)
            assert not in_entry["entry_contains_year_rule"] and in_entry["entry_kept_calendar"]
            assert in_entry["reference_unchanged"] and in_entry["sibling_unchanged"]
            outcomes[mechanism+"_in_entry"] = in_entry
            in_reference = execute(Path(td)/(mechanism+"-reference"), mechanism, target, True)
            assert "error" in in_reference and "Display" in in_reference["error"]
            outcomes[mechanism+"_moved_to_reference"] = in_reference
        ref_as_root = execute(Path(td)/"declared-root", "section",
            {"skill_root":"skills/sample/"+REF, "heading":"## Display"}, True)
        assert "error" in ref_as_root and "skill_paths" in ref_as_root["error"]
        outcomes["reference_as_undeclared_skill_root"] = ref_as_root
        whole = execute(Path(td)/"whole-reference","reference", {"path":REF,"remove":"content"}, True)
        assert whole["entry_unchanged"] and whole["sibling_unchanged"] and not whole["reference_exists"]
        outcomes["whole_reference_control"] = whole
    print(json.dumps(outcomes, indent=2))

if __name__ == "__main__":
    main()
