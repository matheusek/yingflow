from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests


@dataclass(frozen=True)
class SolanaRpcClient:
    """
    Minimal Solana JSON-RPC client using HTTP POST.

    Default endpoint is the public mainnet-beta RPC; for serious collection use a paid endpoint.
    """

    endpoint: str = "https://api.mainnet-beta.solana.com"
    timeout_s: float = 20.0

    def call(self, method: str, params: Optional[list] = None) -> Any:
        payload: Dict[str, Any] = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params or [],
        }
        r = requests.post(self.endpoint, json=payload, timeout=self.timeout_s)
        r.raise_for_status()
        out = r.json()
        if "error" in out:
            raise RuntimeError(f"Solana RPC error: {out['error']}")
        return out["result"]

    def get_recent_performance_samples(self, limit: int = 1) -> List[dict]:
        return self.call("getRecentPerformanceSamples", [int(limit)])

    def get_recent_prioritization_fees(self) -> List[dict]:
        """
        Returns recent prioritization fees for the cluster if supported by the endpoint.
        Not all RPCs expose it (public RPC can rate-limit or disable).
        """

        return self.call("getRecentPrioritizationFees", [])

    def get_epoch_info(self) -> dict:
        return self.call("getEpochInfo", [])

