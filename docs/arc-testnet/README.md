# Inspect the Arc Testnet payout

On November 19, 2026, HALTSEAL used Circle developer-controlled wallets to send 1 test USDC. A subsequent process recovered the original transaction after the caller discarded the transfer response. HALTSEAL's run record counted zero additional transfer requests during recovery.

[Open the transaction on Arc Testnet](https://explorer.testnet.arc.io/tx/0x9a83ed0fe07f019b1182759c468abdaad94ec3c4a3184c08c4b85f37ac4706ad) · [HALTSEAL's run note](https://haltseal.com/pay-again/)

The public explorer displays **Success** in block **73,060,084** on November 19, 2026 at **18:25:59 UTC**. Its native and ERC-20 logs both show the same payment from `0xfE5023aBe5ac54C659F377cacc4201f1B3af75eF` to `0xD6b3d5075C0aBED5CC55Fc23E9cB2573C40e42d6`.

## Read the onchain evidence

Run `python3 verify_arc_receipt.py` from this directory. Python 3 and network access to Arc Testnet are sufficient. The two JSON-RPC reads use Arc's public endpoint. No wallet or API credentials are required.

The example checks the Arc Testnet chain ID, the original transaction hash, the public block number, a successful receipt and one native USDC Transfer event for exactly 1 test USDC between the two published addresses. It prints the block number and the addresses reported by that event. Arc can mirror an ERC-20 transfer in a second log. Reading only the native event stream avoids double counting. The native stream uses 18 decimals. The USDC ERC-20 interface uses six.

The chain records value movement. The original approval, the lost HTTP response, the identity of the caller, and the number of Circle Wallets transfer requests are offchain. Those observations come from HALTSEAL's controlled run. The public receipt by itself cannot establish them. An unavailable or contradictory receipt produces a nonzero exit code.

[Arc network details](https://docs.arc.io/arc/references/connect-to-arc) · [Arc event indexing](https://docs.arc.io/integrate/infrastructure/indexing-events)
