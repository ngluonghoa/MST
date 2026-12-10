import unittest

from scripts.mst_remote_mcp_http1219 import (
    ResponseEnvelope, HttpDenied, notification_response, rpc_response, response_header,
)
from test_mst_remote_mcp_1219 import reply


class ResponseEnvelopeConsumptionTests(unittest.TestCase):
    def test_invalid_status_rewrite_is_not_numeric_equality(self):
        ack = ResponseEnvelope(202, (), b"")
        object.__setattr__(ack, "status", 202.0)
        with self.assertRaises(HttpDenied):
            notification_response(ack)
        r = reply()
        object.__setattr__(r, "status", 200.0)
        with self.assertRaises(HttpDenied):
            rpc_response(r, 1)

    def test_mutated_headers_and_mutable_body_are_denied(self):
        r = reply()
        object.__setattr__(r, "headers", (("bad name", "fixture"),))
        with self.assertRaises(HttpDenied):
            response_header(r, "Content-Type")
        q = reply()
        object.__setattr__(q, "body", bytearray(q.body))
        with self.assertRaises(HttpDenied):
            rpc_response(q, 1)
