"""Content-addressed synthetic benchmark review archive; no external data authority."""
from dataclasses import asdict
import json

from .synthetic_benchmark_bundle1099 import ReviewInput1099
from .synthetic_portfolio669 import _encode678


def fixture_bytes1109(inputs: ReviewInput1099) -> bytes:
    if type(inputs) is not ReviewInput1099:
        raise ValueError("MST_1109_EXACT_REVIEW_INPUT")
    inputs.__post_init__()
    data = json.dumps(asdict(inputs),default=_encode678,sort_keys=True,
                      separators=(",",":")).encode("utf-8")
    if not 1 <= len(data) <= 16777216:
        raise ValueError("MST_1109_BOUNDED_FIXTURE_BYTES")
    return data


from dataclasses import dataclass
from .synthetic_manifest849 import Input855


@dataclass(frozen=True)
class ArchiveInput1110:
    review: ReviewInput1099
    manifest_input: Input855

    def __post_init__(self) -> None:
        if type(self.manifest_input) is not Input855:
            raise ValueError("MST_1110_EXACT_MANIFEST_INPUT")
        self.manifest_input.__post_init__()
        if self.manifest_input.dataset_bytes!=fixture_bytes1109(self.review):
            raise ValueError("MST_1110_EXACT_SYNTHETIC_FIXTURE_BINDING")
