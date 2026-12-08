import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.mst_remote_mcp_evidence1239 import main,EvidenceDenied
class ExportContextTests(unittest.TestCase):
    def test_reject_non_hosted_context(self):
        with patch.dict("os.environ",{},clear=True),self.assertRaises(EvidenceDenied):
            main()
    def test_manual_workflow_only(self):
        p=Path(__file__).resolve().parents[1]/".github/workflows/mst-remote-mcp-evidence-manual.yml"
        s=p.read_text()
        self.assertIn("workflow_dispatch:",s)
        self.assertIn("inputs.confirm == 'DISCOVER_ONLY'",s)
        self.assertIn("persist-credentials: false",s)
        self.assertIn("contents: read",s)
        self.assertNotIn("secrets.",s)
        self.assertNotIn("pull_request:",s)
