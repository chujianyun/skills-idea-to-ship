"""The samples below verify bookkeeping, not model preferences."""
import sys
import unittest
from argparse import Namespace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import experiments as xp
from eval_workspace import read, write
import test_eval_workspace as fixtures


class ExperimentTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.WorkspaceTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.root
        self.out = self.root / "packets"

    def packets(self):
        return [self.out / row["folder"] for row in read(self.out / "key.json")["packets"]]

    def test_routes_hide_targets_and_classify_each_error(self):
        cases = self.root / "cases.json"
        other = self.root / "other"
        other.mkdir()
        (other / "SKILL.md").write_text("---\nname: other\ndescription: task\n---\nHIDDEN BODY")
        write(cases, [{"id": i, "prompt": "do something", "expected": name}
                      for i, name in enumerate(("other", "sample", None, None))])
        args = Namespace(cases=cases, skills=[self.fixture.skill, other], out=self.out)
        xp.routes(args)
        for folder, selected in zip(self.packets(), ("sample", None, "other", None)):
            request = read(folder / "request.json")
            self.assertEqual(set(request), {"skills", "prompt"})
            self.assertNotIn("HIDDEN BODY", str(request))
            write(folder / "answer.json", {"selected": selected})
        result = xp.score(args)
        for label in ("wrong_skill", "missed", "false_positive", "correct"):
            self.assertEqual(result[label], 1)
        (self.packets()[0] / "request.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "changed"):
            xp.score(args)

    def make_pair(self):
        iteration, manifest = self.fixture.prepare()
        for i, item in enumerate(manifest["runs"]):
            self.fixture.complete(iteration, item)
            (iteration / item["path"] / "outputs/text.md").write_text(["blue", "red"][i])
        args = Namespace(iteration=iteration, case="1", repeat=1, file="text.md", out=self.out)
        xp.blind(args)
        return args

    def test_missing_route_answer_is_not_a_negative_selection(self):
        cases = self.root / "cases.json"
        write(cases, [{"id": 1, "prompt": "do something", "expected": None}])
        args = Namespace(cases=cases, skills=[self.fixture.skill], out=self.out)
        xp.routes(args)
        with self.assertRaises(FileNotFoundError):
            xp.score(args)

    def test_swap_and_unblind_consistent_content(self):
        args = self.make_pair()
        first, second = self.packets()
        self.assertEqual(read(first / "request.json")["A"], read(second / "request.json")["B"])
        for folder in (first, second):
            request = read(folder / "request.json")
            self.assertEqual(set(request), {"A", "B", "prompt", "criteria"})
            write(folder / "answer.json", {"winner": "A" if request["A"] == "blue" else "B",
                                           "evidence": "prefer blue"})
        self.assertEqual(xp.score(args)["observation"], "with_skill")

    def test_position_bias_ties_and_missing_evidence(self):
        args = self.make_pair()
        for choice, expected in (("A", "inconclusive"), ("tie", "tie")):
            for folder in self.packets():
                write(folder / "answer.json", {"winner": choice, "evidence": "example"})
            self.assertEqual(xp.score(args)["observation"], expected)
        write(self.packets()[0] / "answer.json", {"winner": "tie", "evidence": ""})
        with self.assertRaises(ValueError):
            xp.score(args)

    def test_no_read_outside_outputs(self):
        iteration, manifest = self.fixture.prepare()
        for item in manifest["runs"]:
            self.fixture.complete(iteration, item)
        with self.assertRaisesRegex(ValueError, "Unknown output"):
            xp.blind(Namespace(iteration=iteration, case="1", repeat=1, file="../run.json", out=self.out))


if __name__ == "__main__":
    unittest.main()
