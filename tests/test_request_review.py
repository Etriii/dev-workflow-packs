"""Exercise request-review's recorded invariants with realistic review states."""

from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch


SCRIPT = Path(__file__).resolve().parents[1] / "packs/developer-skills/skills/request-review/scripts/review_state.py"
SPEC = importlib.util.spec_from_file_location("review_state", SCRIPT)
review_state = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review_state)


def example(root: Path) -> dict:
    """Fictional multilingual source and three-repository reviewed scope."""
    return {
        "schema_version": 1,
        "repositories": [
            {"name": "web", "path": str(root / "Workspace with spaces/web"), "availability": "available"},
            {"name": "data", "path": str(root / "Workspace with spaces/data"), "availability": "available"},
            {"name": "api", "path": str(root / "external-api"), "availability": "available"},
        ],
        "sources": [
            {"id": "CHAT", "kind": "chat", "reference": "chat feedback", "items": [
                {"id": "S1", "original": "Expired announcements makita sa PACD, ug make its banner look like staff."},
                {"id": "S2", "original": "Hindi ko sure unsay UI sa queue monitor; same access sa signed ticket link?"},
            ]},
            {"id": "PDF", "kind": "pdf", "reference": "requirements.pdf", "pages": [
                {"number": 1, "status": "readable", "methods": ["text", "render", "visual"]},
                {"number": 2, "status": "partial", "methods": ["render", "visual", "ocr"], "unreadable": "small diagram label"},
                {"number": 3, "status": "unreadable", "methods": ["render", "visual"], "unreadable": "scanned handwritten note"},
            ], "items": [
                {"id": "S3", "original": "Expired announcements remain visible on PACD.", "page": 1},
                {"id": "S4", "original": "Ticket link displays personal queue progress.", "page": 2},
            ]},
        ],
        "requests": [
            {"id": "REQ-01", "source_ids": ["S1", "S3"], "english": "Hide expired announcements from PACD active banner.", "category": "Announcements", "type": "Bug report", "assessment": "Suspected defect", "readiness": "Ready to plan", "scope": "included", "locations": [{"kind": "page", "name": "PACD dashboard", "repository": "web", "route": "/pacd/dashboard", "access": "Signed-in PACD staff", "conditions": "Assigned division only"}], "evidence": [{"level": "source", "finding": "Query does not filter expired records."}], "files": [{"repository": "api", "path": "app/notices.py", "existing": True, "action": "Proposed modification", "purpose": "Fix", "lines": "20-27"}], "acceptance": ["Expired notices absent from active banner and present in archive."], "dependencies": [], "unresolved_facts": []},
            {"id": "REQ-02", "source_ids": ["S1"], "english": "Make the PACD banner visually consistent with staff banner.", "category": "Announcements", "type": "Improvement", "assessment": "Proposed change", "readiness": "Ready to plan", "scope": "included", "locations": [{"kind": "page", "name": "PACD dashboard", "repository": "web", "route": "/pacd/dashboard", "access": "Signed-in PACD staff"}], "evidence": [{"level": "source", "finding": "PACD and staff banners use different components."}], "files": [{"repository": "web", "path": "src/Banner.vue", "existing": True, "action": "Proposed modification", "purpose": "Improvement"}], "acceptance": ["PACD banner uses agreed layout without changing staff access."], "dependencies": [], "unresolved_facts": []},
            {"id": "REQ-03", "source_ids": ["S2", "S4"], "english": "Show personal queue progress through a valid signed ticket link; monitor presentation remains undecided.", "category": "Queue", "type": "New feature", "assessment": "Partially implemented", "readiness": "Needs clarification", "scope": "included", "locations": [{"kind": "page", "name": "Ticket status", "repository": "web", "route": "/ticket/status", "access": "Public with a valid signed ticket link"}], "evidence": [{"level": "source", "finding": "Signed token guard exists; queue progress UI is incomplete."}], "files": [{"repository": "web", "path": "src/QueueStatus.vue", "existing": False, "action": "Proposed addition", "purpose": "New"}], "acceptance": ["Valid signed ticket shows only its own queue progress."], "dependencies": [], "unresolved_facts": ["Monitor UI choice not established"]},
        ],
        "decisions": [
            {"id": "D1", "request_ids": ["REQ-01"], "question": "Where should expired notices remain available?", "options": [
                {"id": "1", "label": "Archive only", "effect": "Keeps history outside active banner"},
                {"id": "2", "label": "Active with label", "effect": "Shows expiry in active view"},
                {"id": "3", "label": "Hide everywhere", "effect": "Removes normal navigation"},
            ], "recommended": "1", "rationale": "Existing archive already supports retrieval", "selected": "1", "origin": "default applied", "unresolved_facts": []},
            {"id": "D2", "request_ids": ["REQ-03"], "question": "Which queue monitor UI?", "options": [
                {"id": "1", "label": "Compact status", "effect": "Shows ticket's own progress"},
                {"id": "2", "label": "Full monitor", "effect": "Shows division-wide queue"},
            ], "recommended": "1", "rationale": "Signed-link access is personal", "selected": None, "origin": "pending", "unresolved_facts": ["Monitor data visibility policy unknown"]},
        ],
    }


def handoff(state: dict) -> str:
    parts = ["# Reviewed requirements"]
    parts += [f"{r['name']} {r['path']}" for r in state["repositories"]]
    for source in state["sources"]:
        parts.append(source["reference"])
        parts += [page.get("unreadable", "") for page in source.get("pages", [])]
        for item in source["items"]:
            text = f"{item['original']} page {item['page']}" if "page" in item else item["original"]
            if "checklist" in item:
                mapping = " ".join(req["id"] for req in state["requests"] if item["id"] in req["source_ids"])
                locator = item["checklist"]["locator"]
                repeat = item["checklist"].get("repeat_of")
                parts.append(f"| `{item['id']}` | {locator} {text} | {mapping} | {f'`{repeat}`' if repeat else ''} |")
            else:
                parts.append(f"{item['id']} {text}")
    for request in state["requests"]:
        parts.append(f"{request['id']} {request['english']} {request['scope']} {' '.join(request['source_ids'])}")
        parts += request["acceptance"] + request["dependencies"] + request["unresolved_facts"]
        parts += [" ".join(str(value) for value in location.values()) for location in request["locations"]]
        parts += [evidence["finding"] for evidence in request["evidence"]]
        parts += [file["path"] for file in request["files"]]
    parts += [item["reason"] for item in state.get("priorities", [])]
    parts.append("## Questions and answers")
    for decision in state["decisions"]:
        parts.append(f"{decision['id']} {decision['origin']} {decision['question']} {decision.get('selected') or ''} {decision['rationale']}")
        parts += [option["label"] for option in decision["options"]]
        if decision.get("delegation"):
            parts.append(decision["delegation"])
    return "\n".join(parts) + "\n"


class ReviewStateTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / "Workspace with spaces/web/src").mkdir(parents=True)
        (self.root / "Workspace with spaces/data").mkdir(parents=True)
        (self.root / "external-api/app").mkdir(parents=True)
        (self.root / "Workspace with spaces/web/src/Banner.vue").write_text("banner", encoding="utf-8")
        (self.root / "external-api/app/notices.py").write_text("notices", encoding="utf-8")
        self.state = example(self.root)

    def test_compound_translation_duplicate_mapping_pdf_inventory_and_external_repo(self):
        result = review_state.validate_state(self.state, check_files=True)
        self.assertEqual(result, {"requests": 3, "sources": 2, "decisions": 2})
        self.assertEqual(self.state["requests"][0]["source_ids"], ["S1", "S3"])
        self.assertEqual(self.state["requests"][1]["source_ids"], ["S1"])

    def test_unmapped_source_or_missing_pdf_page_fails(self):
        state = deepcopy(self.state)
        state["sources"][1]["items"].append({"id": "S5", "original": "Another caption", "page": 2})
        with self.assertRaisesRegex(review_state.ReviewError, "omitted"):
            review_state.validate_state(state)
        state["sources"][1]["items"][-1]["page"] = 4
        with self.assertRaisesRegex(review_state.ReviewError, "uninventoried"):
            review_state.validate_state(state)

    def test_partial_and_unreadable_pdf_pages_require_detail(self):
        state = deepcopy(self.state)
        del state["sources"][1]["pages"][1]["unreadable"]
        with self.assertRaisesRegex(review_state.ReviewError, "unreadable detail"):
            review_state.validate_state(state)

    def test_default_provenance_and_later_explicit_answer(self):
        state = deepcopy(self.state)
        state["decisions"][0]["selected"] = "2"
        with self.assertRaisesRegex(review_state.ReviewError, "Default must select"):
            review_state.validate_state(state)
        state["decisions"][0]["origin"] = "selected by user"
        state["decisions"][0]["revisions"] = [{"prior": "1", "origin": "default applied", "reason": "Later user answer"}]
        state["requests"][0]["acceptance"] = ["Expired notices appear in active banner with an Expired label."]
        review_state.validate_state(state)

    def test_factual_unknown_cannot_be_defaulted(self):
        state = deepcopy(self.state)
        state["decisions"][1]["origin"] = "default applied"
        state["decisions"][1]["selected"] = "1"
        with self.assertRaisesRegex(review_state.ReviewError, "factual blocker"):
            review_state.validate_state(state)

    def test_factual_question_reuses_decisions_and_preserves_prior_answers_and_order(self):
        request_order = [request["id"] for request in self.state["requests"]]
        prior_answer = deepcopy(self.state["decisions"][0])
        self.state["decisions"].append({
            "id": "Q-03", "request_ids": ["REQ-03"],
            "question": "Can you provide the official queue visibility policy?",
            "options": [], "recommended": None, "rationale": "Policy evidence is unavailable",
            "selected": None, "origin": "pending",
            "unresolved_facts": ["Monitor data visibility policy unknown"],
        })
        saved = self.root / "review-state.json"
        saved.write_text(json.dumps(self.state, ensure_ascii=False), encoding="utf-8")
        state = json.loads(saved.read_text(encoding="utf-8"))
        self.assertEqual(review_state.validate_state(state)["decisions"], 3)

        question = state["decisions"][-1]
        question["selected"] = "Use the policy in the supplied office handbook."
        question["origin"] = "selected by user"
        review_state.validate_state(state)
        self.assertEqual(question["unresolved_facts"], ["Monitor data visibility policy unknown"])
        self.assertEqual(state["decisions"][0], prior_answer)
        self.assertEqual([request["id"] for request in state["requests"]], request_order)

        question["origin"] = "default applied"
        with self.assertRaisesRegex(review_state.ReviewError, "Default must select"):
            review_state.validate_state(state)

    def test_local_fix_without_deployment_proof_and_excluded_dependency_remain_recorded(self):
        state = deepcopy(self.state)
        state["requests"][0]["assessment"] = "Already satisfied"
        state["requests"][0]["readiness"] = "Already satisfied"
        state["requests"][0]["evidence"].append({"level": "history", "finding": "Local fix predates review; deployment unverified."})
        state["requests"][1]["scope"] = "excluded"
        state["requests"][1]["readiness"] = "Deferred or excluded by the user"
        state["requests"][2]["dependencies"] = ["REQ-02"]
        state["revision_of"] = "previous-review"
        saved = self.root / "review-state.json"
        saved.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        loaded = json.loads(saved.read_text(encoding="utf-8"))
        review_state.validate_state(loaded, check_files=True)
        self.assertEqual(loaded["requests"][1]["source_ids"], ["S1"])
        self.assertEqual(loaded["requests"][2]["dependencies"], ["REQ-02"])

    def test_proposed_and_existing_paths_are_distinct(self):
        state = deepcopy(self.state)
        state["requests"][2]["files"][0]["lines"] = "1-9"
        with self.assertRaisesRegex(review_state.ReviewError, "cannot have inspected lines"):
            review_state.validate_state(state)
        del state["requests"][2]["files"][0]["lines"]
        state["requests"][0]["files"][0]["path"] = "../other/notices.py"
        with self.assertRaisesRegex(review_state.ReviewError, "repository-relative"):
            review_state.validate_state(state)
        state = deepcopy(self.state)
        state["requests"][2]["files"][0]["path"] = "src/Banner.vue"
        with self.assertRaisesRegex(review_state.ReviewError, "already exists"):
            review_state.validate_state(state, check_files=True)

    def test_missing_existing_file_and_missing_member_are_distinct(self):
        state = deepcopy(self.state)
        state["requests"][0]["files"][0]["path"] = "app/missing.py"
        with self.assertRaisesRegex(review_state.ReviewError, "Existing file missing"):
            review_state.validate_state(state, check_files=True)
        state["repositories"][2]["availability"] = "unavailable"
        review_state.validate_state(state, check_files=True)

    def test_handoff_preserves_sources_ids_english_decisions_and_repositories(self):
        body = handoff(self.state)
        review_state.validate_handoff(self.state, body)
        with self.assertRaisesRegex(review_state.ReviewError, "omits source item"):
            review_state.validate_handoff(self.state, body.replace(self.state["sources"][0]["items"][0]["original"], ""))
        with self.assertRaisesRegex(review_state.ReviewError, "location or access"):
            review_state.validate_handoff(self.state, body.replace("Public with a valid signed ticket link", ""))

    def checklist(self):
        state = deepcopy(self.state)
        pdf = state["sources"][1]
        pdf["pages"][0]["checklist_counts"] = {"checkbox": 1}
        pdf["pages"][1]["checklist_counts"] = {"field": 1, "checkbox": 1}
        pdf["pages"][2]["checklist_counts"] = {}
        pdf["items"][0]["checklist"] = {"kind": "checkbox", "locator": "I.1 / box 1"}
        pdf["items"][1]["checklist"] = {"kind": "field", "locator": "II / form / field 1"}
        pdf["items"].append({"id": "S5", "page": 2, "original": pdf["items"][0]["original"],
                             "checklist": {"kind": "checkbox", "locator": "III / box 1", "repeat_of": "S3"}})
        state["requests"][0]["source_ids"].append("S5")
        state["requests"][2]["locations"] = [{"kind": "deliverable", "name": "Evaluation form"}]
        state["priorities"] = [{"request_id": "REQ-03", "reason": "Needed before the evaluation form can be finalized."}]
        return state

    def test_checklist_reconciles_source_counts_and_keeps_repeated_occurrences(self):
        state = self.checklist()
        review_state.validate_state(state)
        body = handoff(state)
        review_state.validate_handoff(state, body)
        with self.assertRaisesRegex(review_state.ReviewError, "appear once in source order"):
            review_state.validate_handoff(state, body.replace("| `S5` |", "| S5 |"))
        with self.assertRaisesRegex(review_state.ReviewError, "missing its repeat reference"):
            review_state.validate_handoff(state, body.replace("| `S3` |\n", "| S3 |\n"))
        with self.assertRaisesRegex(review_state.ReviewError, "end with Questions and answers"):
            review_state.validate_handoff(state, body + "## Notes\n")
        state["sources"][1]["items"].pop()
        state["requests"][0]["source_ids"].remove("S5")
        with self.assertRaisesRegex(review_state.ReviewError, "Checklist tally mismatch"):
            review_state.validate_state(state)

    def test_checklist_does_not_merge_independent_checks_or_unrelated_repeats(self):
        state = self.checklist()
        state["requests"][0]["source_ids"].append("S4")
        with self.assertRaisesRegex(review_state.ReviewError, "Independent checklist row"):
            review_state.validate_state(state)
        state["requests"][0]["source_ids"].remove("S4")
        state["requests"][2]["source_ids"].append("S5")
        with self.assertRaisesRegex(review_state.ReviewError, "original request mapping"):
            review_state.validate_state(state)

    def test_complete_display_check_requires_inventory_and_wording_in_each_row(self):
        with self.assertRaisesRegex(review_state.ReviewError, "no checklist rows"):
            review_state.audit_checklist(self.state)

        state = self.checklist()
        body = handoff(state).replace("# Reviewed requirements", "# Checklist review")
        ledger = self.root / "review-state.json"
        draft = self.root / "displayed.md"
        ledger.write_text(json.dumps(state), encoding="utf-8")
        draft.write_text(body, encoding="utf-8")
        command = (sys.executable, "-B", str(SCRIPT), "validate", str(ledger), "--checklist-review", str(draft))
        good = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(good.returncode, 0, good.stderr)
        self.assertEqual(json.loads(good.stdout)["checklist_coverage"]["source_rows"], 3)

        wording = state["sources"][1]["items"][0]["original"]
        draft.write_text(body.replace(wording, "Paraphrase of this check", 1), encoding="utf-8")
        bad = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("missing its original wording: S3", bad.stderr)

    def test_pdf_audit_detects_checkbox_omitted_from_both_inventory_and_tally(self):
        state = self.checklist()
        wording = state["sources"][1]["items"][0]["original"]
        document = MagicMock(is_pdf=True)
        document.__enter__.return_value = document
        document.__len__.return_value = 3
        document.__iter__.return_value = [SimpleNamespace(get_text=lambda *, sort: f"☐ {wording}\n"),
                                         SimpleNamespace(get_text=lambda *, sort: f"☑ {wording}\n"),
                                         SimpleNamespace(get_text=lambda *, sort: "")]
        with patch.dict(sys.modules, {"pymupdf": SimpleNamespace(open=lambda path: document, FileDataError=RuntimeError)}):
            source = self.root / "requirements.pdf"
            self.assertEqual(review_state.audit_checklist(state, source)["pdf_text_checkboxes_verified"], 2)
            state["sources"][1]["pages"].pop()
            review_state.validate_state(state)
            with self.assertRaisesRegex(review_state.ReviewError, "PDF has 3 physical pages"):
                review_state.audit_checklist(state, source)
            document.__len__.return_value = 2
            document.__iter__.return_value = document.__iter__.return_value[:2]
            state["sources"][1]["items"].pop()
            state["sources"][1]["pages"][1]["checklist_counts"] = {"field": 1}
            state["requests"][0]["source_ids"].remove("S5")
            review_state.validate_state(state)
            with self.assertRaisesRegex(review_state.ReviewError, "page 2, text checkbox 1 is missing"):
                review_state.audit_checklist(state, source)

    def test_delegated_decision_requires_user_instruction_and_does_not_resolve_facts(self):
        decision = self.state["decisions"][1]
        decision.update(origin="decided by reviewer", selected="1")
        with self.assertRaisesRegex(review_state.ReviewError, "user delegation"):
            review_state.validate_state(self.state)
        decision["delegation"] = "Choose the presentation using the existing scope."
        with self.assertRaisesRegex(review_state.ReviewError, "delegated answer"):
            review_state.validate_state(self.state)
        decision["unresolved_facts"] = []
        review_state.validate_state(self.state)

    def test_chat_modes_and_quoted_file_tokens(self):
        document = self.root / "requirements with spaces.pdf"
        document.write_bytes(b"%PDF-1.4\n")
        path = str(document)
        self.assertEqual(review_state.parse_request([])["mode"], "default")
        self.assertEqual(review_state.parse_request([path, "--detailed"])["mode"], "detailed")
        self.assertEqual(review_state.parse_request(["--detailed", path])["source"], path)
        self.assertEqual(review_state.parse_request(["--summary"])["mode"], "summary")
        with self.assertRaises(review_state.ReviewError):
            review_state.parse_request(["--summary", path])
        with self.assertRaises(review_state.ReviewError):
            review_state.parse_request(["--questions"])
        with self.assertRaisesRegex(review_state.ReviewError, "not found"):
            review_state.parse_request(["missing requirements.pdf"])

    def test_client_modes_reuse_review_without_document_input(self):
        self.assertEqual(review_state.parse_request(["--client"]), {"mode": "client", "source": None})
        for tokens in (["--client", "--detailed"], ["--detailed", "--client"], ["--", "--client", "--detailed"]):
            with self.subTest(tokens=tokens):
                self.assertEqual(review_state.parse_request(tokens), {"mode": "client-detailed", "source": None})

    def test_client_rejects_new_input_conflicting_modes_and_duplicate_flags(self):
        document = self.root / "requirements with spaces.pdf"
        document.write_bytes(b"%PDF-1.4\n")
        for tokens in (
            ["--client", str(document)], [str(document), "--client", "--detailed"],
            ["--client", "missing.pdf"], ["--client", "--summary"], ["--summary", "--client"],
            ["--client", "--summary", "--detailed"], ["--client", "--client"],
            ["--client", "--detailed", "--detailed"], ["--client", "--unknown"],
        ):
            with self.subTest(tokens=tokens), self.assertRaises(review_state.ReviewError):
                review_state.parse_request(tokens)

    def test_file_mode_requires_a_follow_up_without_other_flags(self):
        self.assertEqual(review_state.parse_request(["--file"]), {"mode": "file", "source": None})
        self.assertEqual(review_state.parse_request(["--", "--file"])["mode"], "file")
        for other in ("--file", "--summary", "--client", "--detailed", "requirements.pdf"):
            with self.subTest(other=other), self.assertRaisesRegex(review_state.ReviewError, "use it by itself"):
                review_state.parse_request([other, "--file"])


class ReviewStoreTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.state = example(self.root)
        self.pdf = self.root / "requirements with spaces.pdf"
        self.pdf.write_bytes(b"%PDF-1.4\noriginal source\n")

    def run_store(self, *args, draft=None, body=None):
        state = self.state if draft is None else draft
        draft_file = self.root / "draft.json"
        body_file = self.root / "draft.md"
        draft_file.write_text(json.dumps(state), encoding="utf-8")
        body_file.write_text(handoff(state) if body is None else body, encoding="utf-8")
        return subprocess.run([sys.executable, "-B", str(SCRIPT.with_name("review_store.py")), str(draft_file),
                               str(body_file), "--workspace", str(self.root), *args], capture_output=True, text=True)

    def save(self, *args, draft=None):
        result = self.run_store(*args, draft=draft)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], capture_output=True, check=True)

    @unittest.skipUnless(shutil.which("git"), "Git is needed to verify generated paths")
    def test_ordered_versions_keep_prior_answers_and_shared_pdf(self):
        self.git("init", "-q")
        ignore = self.root / ".gitignore"
        ignore.write_bytes(b"# Existing comment\r\n*.local\r\n")
        first = self.save("--title", "Capstone Review", "--source-pdf", str(self.pdf), "--session-id", "session-1")
        path = Path(first["state"])
        self.assertRegex(first["review_id"], r"^\d{8}T\d{6}Z-capstone-review-[0-9a-f]{8}$")
        self.assertEqual(path.parent.name, "v001")
        self.assertTrue(first["git_ignored"])
        self.assertEqual(ignore.read_bytes(), b"# Existing comment\r\n*.local\r\n/.request-reviews/\r\n")
        self.git("check-ignore", "-q", "--", path.relative_to(self.root).as_posix())
        before = path.read_bytes()
        first_state = json.loads(before)
        self.assertEqual(first_state["session_id"], "session-1")
        self.assertTrue(self.save("--review", first["review_id"], draft=first_state)["reused"])

        revised = deepcopy(first_state)
        revised["decisions"][1].update(origin="selected by user", selected="2")
        second = self.save("--review", first["review_id"], "--session-id", "session-2", draft=revised)
        second_file = Path(second["state"])
        second_state = json.loads(second_file.read_bytes())
        self.assertEqual(second_file.parent.name, "v002")
        self.assertEqual(second_state["revision_of"], "v001/review-state.json")
        self.assertEqual(second_state["session_id"], "session-2")
        self.assertEqual(second_state["source_pdf"], first_state["source_pdf"])
        self.assertEqual((path.parent.parent / second_state["source_pdf"]).read_bytes(), self.pdf.read_bytes())
        self.assertIn("requirements%20with%20spaces.pdf", Path(second["handoff"]).read_text(encoding="utf-8"))
        self.assertEqual(path.read_bytes(), before)
        self.assertIn("stale", self.run_store("--review", first["review_id"], draft=revised).stderr)
        self.assertEqual(ignore.read_bytes().count(b"/.request-reviews/"), 1)

        review = path.parent.parent
        archived = (review / second_state["source_pdf"]).read_bytes()
        self.pdf.write_bytes(b"%PDF-1.4\nrevised source\n")
        third = self.save("--review", review.name, "--source-pdf", str(self.pdf), draft=second_state)
        self.assertEqual(third["version"], 3)
        third_state = json.loads(Path(third["state"]).read_bytes())
        self.assertEqual((review / second_state["source_pdf"]).read_bytes(), archived)
        self.assertEqual((review / third_state["source_pdf"]).read_bytes(), self.pdf.read_bytes())
        self.git("check-ignore", "-q", "--", (review / third_state["source_pdf"]).relative_to(self.root).as_posix())

    def test_legacy_review_resumes_without_moving_original(self):
        run = self.root / ".request-reviews" / "20261122T120000Z-legacy"
        run.mkdir(parents=True)
        original = run / "review-state.json"
        original.write_text(json.dumps(self.state), encoding="utf-8")
        (run / "reviewed-requirements.md").write_text(handoff(self.state), encoding="utf-8")
        (run / "requirements.pdf").write_bytes(self.pdf.read_bytes())
        self.assertTrue(self.save("--review", run.name)["reused"])
        updated = deepcopy(self.state)
        updated["decisions"][1].update(origin="selected by user", selected="2")
        result = self.save("--review", run.name, draft=updated)
        revision = Path(result["state"])
        self.assertEqual(revision.relative_to(run).as_posix(), "v002/review-state.json")
        saved = json.loads(revision.read_bytes())
        self.assertEqual(saved["revision_of"], "review-state.json")
        self.assertEqual(saved["source_pdf"], "requirements.pdf")
        self.assertEqual(json.loads(original.read_bytes()), self.state)

    def test_automatic_saves_follow_one_review_and_only_capture_material_changes(self):
        if shutil.which("git"):
            self.git("init", "-q")
        first = self.save("--title", "Updated review", "--keep-updated", "--source-pdf", str(self.pdf))
        self.assertTrue(first["auto_save"])
        first_path = Path(first["state"])
        first_state = json.loads(first_path.read_bytes())
        review = first_path.parent.parent
        self.assertEqual(json.loads((review / "save-policy.json").read_bytes()), {"auto_save": True})
        if first["git_ignored"]:
            self.git("check-ignore", "-q", "--", (review / "save-policy.json").relative_to(self.root).as_posix())

        other = self.save("--title", "Manual review")
        self.assertFalse(other["auto_save"])
        other_path = Path(other["state"])
        self.assertFalse((other_path.parent.parent / "save-policy.json").exists())
        other_state = json.loads(other_path.read_bytes())
        denied = self.run_store("--review", other["review_id"], "--auto-save", draft=other_state)
        self.assertIn("disabled for this review", denied.stderr)

        view_only = self.run_store("--review", review.name, "--auto-save", draft=first_state,
                                   body=handoff(first_state) + "\nPresentation note.\n")
        self.assertEqual(view_only.returncode, 0, view_only.stderr)
        self.assertTrue(json.loads(view_only.stdout)["reused"])
        self.assertFalse((review / "v002").exists())

        changed = deepcopy(first_state)
        changed["decisions"][0].update(origin="selected by user", selected="2")
        changed["decisions"][1].update(origin="selected by user", selected="2")
        second = self.save("--review", review.name, "--auto-save", "--session-id", "fresh-chat", draft=changed)
        self.assertEqual(second["version"], 2)
        second_path = Path(second["state"])
        previous = second_path.read_bytes()
        second_state = json.loads(previous)
        self.assertEqual(second_state["source_pdf"], first_state["source_pdf"])
        self.assertIn("stale", self.run_store("--review", review.name, "--auto-save", draft=changed).stderr)

        pause = subprocess.run([sys.executable, "-B", str(SCRIPT.with_name("review_store.py")), "--workspace",
                                str(self.root), "--review", review.name, "--pause-auto-save"],
                               capture_output=True, text=True)
        self.assertEqual(pause.returncode, 0, pause.stderr)
        self.assertFalse(json.loads(pause.stdout)["auto_save"])
        self.assertEqual(second_path.read_bytes(), previous)
        self.assertFalse((review / "v003").exists())
        self.assertIn("disabled for this review", self.run_store("--review", review.name, "--auto-save", draft=second_state).stderr)

        manual = self.save("--review", review.name, draft=second_state)
        self.assertTrue(manual["reused"])
        self.assertFalse(manual["auto_save"])
        resumed = self.save("--review", review.name, "--keep-updated", draft=second_state)
        self.assertEqual(resumed["version"], 2)
        self.assertTrue(resumed["reused"])
        self.assertTrue(resumed["auto_save"])

    @unittest.skipUnless(shutil.which("git"), "Git is needed to detect tracked output")
    def test_tracked_generated_directory_and_invalid_ids_are_refused(self):
        self.git("init", "-q")
        output = self.root / ".request-reviews"
        output.mkdir()
        (output / "tracked.txt").touch()
        self.git("add", "--", ".request-reviews/tracked.txt")
        result = self.run_store("--title", "Unrelated review")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("tracked or unverified", result.stderr)
        self.assertFalse((self.root / ".gitignore").exists())
        self.assertIn("Invalid review ID", self.run_store("--review", "../outside").stderr)


class ReviewExportTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def run_export(self, *args, env=None):
        return subprocess.run([sys.executable, "-B", str(SCRIPT.with_name("review_export.py")), "--workspace",
                               str(self.root), *args], capture_output=True, text=True, env=env)

    def export(self, *args, env=None):
        result = self.run_export(*args, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_markdown_export_preserves_long_render_exactly_and_reuses_path(self):
        if shutil.which("git"):
            subprocess.run(["git", "-C", str(self.root), "init", "-q"], check=True)
        original = self.root / "displayed.md"
        body = ("# Revisión\r\n\r\n" + "| REQ-01 | Example |  \r\n" * 1800 + "\r\n## Questions and answers").encode("utf-8")
        original.write_bytes(body)
        result = self.export("--markdown", str(original))
        exported = Path(result["file"])
        self.assertEqual(exported.name, "review.md")
        self.assertEqual(exported.read_bytes(), body)
        self.assertEqual(self.export("--markdown", str(original))["file"], result["file"])
        self.assertEqual(list((self.root / ".request-reviews").iterdir()), [self.root / ".request-reviews/exports"])
        if shutil.which("git"):
            self.assertTrue(result["git_ignored"])
            subprocess.run(["git", "-C", str(self.root), "check-ignore", "-q", "--",
                            exported.relative_to(self.root).as_posix()], check=True)

    def test_codex_reads_selected_completed_parts_without_reconstructing_them(self):
        thread = "80a675fc-4dda-4186-8fb6-6e1ac7e2d1c3"
        codex = self.root / "codex"
        transcripts = codex / "sessions/2026/12/13"
        transcripts.mkdir(parents=True)
        events = []

        def record(event_type, **payload):
            events.append(json.dumps({"type": event_type, "payload": payload}))

        def reply(turn, text, *, complete=True, hidden=""):
            record("event_msg", type="task_started", turn_id=turn)
            record("response_item", type="message", role="assistant", phase="commentary", content=[{"text": "progress"}])
            record("response_item", type="message", role="assistant", phase="final_answer", content=[{"text": text + hidden}])
            if complete:
                record("event_msg", type="task_complete", turn_id=turn, last_agent_message=text)

        first = "# Checklist — item coverage\n\n`I.1 / box 1`  "
        second = "## Questions and answers\n\nQ-01 remains pending."
        reply("first", first)
        reply("unrelated", "Answer to an intervening question")
        reply("second", second, hidden="<oai-mem-citation>hidden runtime metadata</oai-mem-citation>")
        reply("unexpected-part", "Only a prefix", hidden=" of a different final reply.")
        reply("still-streaming", "Unfinished text", complete=False)
        (transcripts / f"rollout-example-{thread}.jsonl").write_text("\n".join(events) + "\n{", encoding="utf-8")
        env = {**os.environ, "CODEX_HOME": str(codex), "CODEX_THREAD_ID": thread}
        latest = self.run_export("--latest-codex-view", env=env)
        self.assertNotEqual(latest.returncode, 0)
        self.assertIn("Exact Markdown is unavailable", latest.stderr)
        exported = self.export("--codex-turn", "second", env=env)
        self.assertEqual(Path(exported["file"]).read_bytes(), second.encode("utf-8"))
        parts = self.export("--codex-turn", "first", "--codex-turn", "second", env=env)
        self.assertEqual(parts["parts"], 2)
        self.assertEqual(Path(parts["file"]).read_bytes(), f"{first}\n\n{second}".encode("utf-8"))
        missing = self.run_export("--codex-turn", "first", "--codex-turn", "still-streaming", env=env)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("completed Codex turn", missing.stderr)


if __name__ == "__main__":
    unittest.main()
