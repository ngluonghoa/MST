import unittest
from dataclasses import replace
from pathlib import Path
from scripts.mst_remote_mcp_observed1244 import *

BODY = "{\"acceptance_authority\":false,\"attempt\":1,\"checkout\":\"88f1dab27b96eed74f2e32ffe3abf0368ea970bc\",\"providers\":[{\"provider\":\"SSI\",\"reason\":\"PUBLIC_METADATA_UNQUALIFIED\",\"status\":\"HOLD\"},{\"projection\":{\"authenticated\":false,\"authorization\":{\"authorization_endpoint\":\"https://mcp.dnse.com.vn/oauth2/authorize\",\"code_challenge_methods_supported\":[\"S256\"],\"grant_types_supported\":[\"authorization_code\",\"refresh_token\"],\"issuer\":\"https://mcp.dnse.com.vn\",\"registration_endpoint\":\"https://mcp.dnse.com.vn/oauth2/register\",\"response_types_supported\":[\"code\"],\"token_endpoint\":\"https://mcp.dnse.com.vn/oauth2/token\",\"token_endpoint_auth_methods_supported\":[\"none\"]},\"authorization_url\":\"https://mcp.dnse.com.vn/.well-known/oauth-authorization-server\",\"cache_publication_authorized\":false,\"live_market_data_read\":false,\"provider\":\"DNSE\",\"resource\":{\"authorization_servers\":[\"https://mcp.dnse.com.vn\"],\"resource\":\"https://mcp.dnse.com.vn/mcp\"},\"resource_url\":\"https://mcp.dnse.com.vn/.well-known/oauth-protected-resource/mcp\",\"retention_authorized\":false,\"status\":\"PUBLIC_METADATA_ONLY\",\"trading_authorized\":false},\"projection_sha256\":\"8d93a664a66c09c9657d927f96170d4a04d864c1c061fbd10fbf81d26d8120d3\"},{\"projection\":{\"authenticated\":false,\"authorization\":{\"authorization_endpoint\":\"https://ai.vcbs.com.vn/api/oauth/authorize\",\"code_challenge_methods_supported\":[\"S256\"],\"grant_types_supported\":[\"authorization_code\"],\"issuer\":\"https://ai.vcbs.com.vn/api\",\"registration_endpoint\":\"https://ai.vcbs.com.vn/api/oauth/register\",\"response_types_supported\":[\"code\"],\"token_endpoint\":\"https://ai.vcbs.com.vn/api/oauth/token\",\"token_endpoint_auth_methods_supported\":[\"none\"]},\"authorization_url\":\"https://ai.vcbs.com.vn/.well-known/oauth-authorization-server/api\",\"cache_publication_authorized\":false,\"live_market_data_read\":false,\"provider\":\"VCBS\",\"resource\":{\"authorization_servers\":[\"https://ai.vcbs.com.vn/api\"],\"resource\":\"https://ai.vcbs.com.vn/api/mcp\"},\"resource_url\":\"https://ai.vcbs.com.vn/.well-known/oauth-protected-resource/api/mcp\",\"retention_authorized\":false,\"status\":\"PUBLIC_METADATA_ONLY\",\"trading_authorized\":false},\"projection_sha256\":\"8197e78b8b94ec18f322c9b74b99189a8c4c949d45f1f54adce89e6306888b0b\"}],\"run\":48048536198,\"schema\":\"mst.public_mcp.metadata.v1\"}".encode("ascii")
def bundle():
    return observed_bundle(RUN, JOB, ARTIFACT, CHECKOUT, BODY)

class ObservedBundleTests(unittest.TestCase):
    def test_exact_public_projection_and_identity(self):
        self.assertEqual(require_bundle(bundle()), bundle())
        for bad in (replace(bundle(), job=1), replace(bundle(), artifact=1),
                    replace(bundle(), body=BODY+b" "), replace(bundle(), run=True)):
            with self.assertRaises(ObservedDenied):
                require_bundle(bad)
