"""Read the historical HALTSEAL Arc Testnet receipt with Python's standard library."""

import json
import re
import sys
from urllib.request import Request, urlopen


RPC = "https://rpc.testnet.arc.io"
CHAIN_ID = 5_042_002
TX = "0x9a83ed0fe07f019b1182759c468abdaad94ec3c4a3184c08c4b85f37ac4706ad"
BLOCK = 73_060_084
SENDER = "0xfe5023abe5ac54c659f377cacc4201f1b3af75ef"
RECIPIENT = "0xd6b3d5075c0abed5cc55fc23e9cb2573c40e42d6"
NATIVE_USDC = "0xfffffffffffffffffffffffffffffffffffffffe"
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
ONE_NATIVE_USDC = 10**18


def rpc_read(method, params):
    request = Request(RPC, data=json.dumps({
        "jsonrpc": "2.0", "id": 1, "method": method, "params": params,
    }).encode(), headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=12) as response:
        reply = json.load(response)
    if reply.get("id") != 1 or "error" in reply or "result" not in reply:
        raise ValueError(f"RPC did not return a result for {method}")
    return reply["result"]


def party(topic):
    if not isinstance(topic, str) or not re.fullmatch(r"0x0{24}[0-9a-fA-F]{40}", topic):
        raise ValueError("Invalid address topic")
    return "0x" + topic[-40:].lower()


def check(chain, receipt):
    if int(chain, 16) != CHAIN_ID:
        raise ValueError("Wrong chain")
    if not isinstance(receipt, dict) or receipt.get("transactionHash") != TX:
        raise ValueError("Original receipt unavailable or hash mismatch")
    if receipt.get("status") != "0x1" or not receipt.get("blockNumber"):
        raise ValueError("Receipt does not show a successful mined transaction")
    if int(receipt["blockNumber"], 16) != BLOCK:
        raise ValueError("Block differs from the published receipt")

    matches = []
    for log in receipt["logs"]:
        topics = log.get("topics", [])
        if log.get("address", "").lower() != NATIVE_USDC or topics[:1] != [TRANSFER]:
            continue
        if log.get("removed") is True or log.get("transactionHash") != TX:
            raise ValueError("Canonical log unavailable or hash mismatch")
        if not re.fullmatch(r"0x[0-9a-fA-F]{64}", log.get("data", "")) or len(topics) != 3:
            raise ValueError("Malformed native USDC Transfer event")
        if int(log["data"], 16) == ONE_NATIVE_USDC:
            sender, receiver = party(topics[1]), party(topics[2])
            if sender == receiver or "0x" + "0" * 40 in (sender, receiver):
                raise ValueError("Self-transfer, mint, or burn")
            matches.append((sender, receiver))
    if len(matches) != 1:
        raise ValueError(f"Expected one 1 test USDC event, observed {len(matches)}")
    if matches[0] != (SENDER, RECIPIENT):
        raise ValueError("Event addresses differ from the published receipt")
    return {"network": "Arc Testnet", "transaction": TX, "block": int(receipt["blockNumber"], 16),
            "amount_test_usdc": "1", "from": matches[0][0], "to": matches[0][1]}


if __name__ == "__main__":
    try:
        chain_id = rpc_read("eth_chainId", [])
        receipt = rpc_read("eth_getTransactionReceipt", [TX])
        print(json.dumps(check(chain_id, receipt), indent=2))
    except (OSError, TypeError, KeyError, ValueError) as error:
        sys.exit(f"Receipt could not be verified: {error}")
