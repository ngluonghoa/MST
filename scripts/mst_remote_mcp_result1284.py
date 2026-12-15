"""Offline MCP result-representation checks; never provider or transport attestation."""
from __future__ import annotations

from hashlib import sha256
from scripts.mst_remote_mcp_discovery1159 import bounded_json_wire_size, DiscoveryError
from scripts.mst_remote_mcp_runtime1189 import rpc_result, decode_message, encode_message
from scripts.mst_remote_mcp_output1274 import _payload_budget


class ResultDenied(ValueError):
    """Fixed, redacted diagnostic."""


def result_envelope(body: bytes, request_id: int) -> dict:
    obj = rpc_result(body, request_id)
    if not set(obj) <= {"structuredContent", "content", "isError", "_meta"}:
        raise ResultDenied("RESULT_FIELDS_UNSUPPORTED")
    if type(obj.get("isError", False)) is not bool or obj.get("isError", False):
        raise ResultDenied("RESULT_ERROR_DENIED")
    if "_meta" in obj and type(obj["_meta"]) is not dict:
        raise ResultDenied("RESULT_METADATA_UNSUPPORTED")
    if "content" in obj and type(obj["content"]) is not list:
        raise ResultDenied("RESULT_CONTENT_CARDINALITY_UNSUPPORTED")
    if "structuredContent" in obj and type(obj["structuredContent"]) is not dict:
        raise ResultDenied("RESULT_STRUCTURED_REQUIRED")
    return obj


def _direct_result_shape(result: object) -> bool:
    if not (type(result) is dict and len(result) <= 4
            and all(type(k) is str for k in result)
            and set(result) <= {"structuredContent", "content", "isError", "_meta"}):
        return False
    try:
        bounded_json_wire_size(result)
    except DiscoveryError:
        return False
    return True


def structured_payload(result: dict) -> dict:
    if not _direct_result_shape(result):
        raise ResultDenied("RESULT_STRUCTURED_REQUIRED")
    if type(result.get("isError", False)) is not bool or result.get("isError", False):
        raise ResultDenied("RESULT_ERROR_DENIED")
    if "_meta" in result and type(result["_meta"]) is not dict:
        raise ResultDenied("RESULT_METADATA_UNSUPPORTED")
    if "content" in result and type(result["content"]) is not list:
        raise ResultDenied("RESULT_CONTENT_CARDINALITY_UNSUPPORTED")
    data = result.get("structuredContent")
    if type(data) is not dict:
        raise ResultDenied("RESULT_STRUCTURED_REQUIRED")
    _payload_budget(data)
    encode_message(data)
    return data


def content_block(result: dict) -> dict | None:
    if not _direct_result_shape(result):
        raise ResultDenied("RESULT_CONTENT_CARDINALITY_UNSUPPORTED")
    if type(result.get("isError", False)) is not bool or result.get("isError", False):
        raise ResultDenied("RESULT_ERROR_DENIED")
    if "_meta" in result and type(result["_meta"]) is not dict:
        raise ResultDenied("RESULT_METADATA_UNSUPPORTED")
    if "structuredContent" in result and type(result["structuredContent"]) is not dict:
        raise ResultDenied("RESULT_STRUCTURED_REQUIRED")
    if "content" not in result:
        return None
    blocks = result["content"]
    if type(blocks) is not list or len(blocks) != 1 or type(blocks[0]) is not dict:
        raise ResultDenied("RESULT_CONTENT_CARDINALITY_UNSUPPORTED")
    text_content(blocks[0])
    return blocks[0]


def text_content(block: dict) -> str:
    if (type(block) is not dict or len(block) != 2 or any(type(k) is not str for k in block)
            or set(block) != {"type", "text"} or type(block.get("type")) is not str
            or block.get("type") != "text" or type(block.get("text")) is not str):
        raise ResultDenied("RESULT_TEXT_BLOCK_UNSUPPORTED")
    text_bytes(block["text"])
    return block["text"]


def text_bytes(text: str) -> bytes:
    if type(text) is not str:
        raise ResultDenied("RESULT_TEXT_DENIED")
    if not 0 < len(text) <= 65536:
        raise ResultDenied("RESULT_TEXT_SIZE_DENIED")
    try:
        body = text.encode("utf-8", errors="strict")
    except UnicodeError:
        raise ResultDenied("RESULT_TEXT_DENIED") from None
    if not 0 < len(body) <= 65536:
        raise ResultDenied("RESULT_TEXT_SIZE_DENIED")
    return body


def decode_text_object(body: bytes) -> dict:
    try:
        obj = decode_message(body)
        _payload_budget(obj)
        encode_message(obj)
    except ValueError:
        raise ResultDenied("RESULT_TEXT_JSON_DENIED") from None
    return obj


def content_matches(data: dict, text_obj: dict) -> str:
    if type(data) is not dict or type(text_obj) is not dict:
        raise ResultDenied("RESULT_REPRESENTATION_MISMATCH")
    _payload_budget(data)
    _payload_budget(text_obj)
    left = encode_message(data)
    right = encode_message(text_obj)
    if left != right:
        raise ResultDenied("RESULT_REPRESENTATION_MISMATCH")
    return sha256(left).hexdigest()


def metadata_presence(result: dict) -> bool:
    if not _direct_result_shape(result):
        raise ResultDenied("RESULT_METADATA_UNSUPPORTED")
    if type(result.get("isError", False)) is not bool or result.get("isError", False):
        raise ResultDenied("RESULT_ERROR_DENIED")
    if "structuredContent" in result and type(result["structuredContent"]) is not dict:
        raise ResultDenied("RESULT_STRUCTURED_REQUIRED")
    if "content" in result and type(result["content"]) is not list:
        raise ResultDenied("RESULT_CONTENT_CARDINALITY_UNSUPPORTED")
    if "_meta" not in result:
        return False
    meta = result["_meta"]
    if type(meta) is not dict or meta:
        # Extensions have not been reviewed; never interpret or forward them.
        raise ResultDenied("RESULT_METADATA_UNSUPPORTED")
    return True


def checked_representation(body: bytes, request_id: int) -> tuple[dict, dict]:
    result = result_envelope(body, request_id)
    data = structured_payload(result)
    metadata = metadata_presence(result)
    block = content_block(result)
    digest = None
    if block is not None:
        text_obj = decode_text_object(text_bytes(text_content(block)))
        digest = content_matches(data, text_obj)
    return data, {"content_present": block is not None,
                  "content_agreement_verified": digest is not None,
                  "content_structured_sha256": digest,
                  "empty_result_metadata_present": metadata}


