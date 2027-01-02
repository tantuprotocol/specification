# Observation selection

## Feasible sets and costs

For a read, the target is [effect, reply] at the selected action. For future, start all states in one block. Repeatedly group by the ordered vector of [effect, reply, successor block] for every action until stable. Number groups by first occurrence starting at zero on every pass. The target is the final block number. The quotient is the minimum autonomous memory for all declared futures without reacquisition. Use it only within its authorized boundary. A read alone MUST NOT justify forgetting history. If targets split an allow class, HOLD.

Consider every static subset of columns in ascending integer mask order with column zero the low bit. A subset is feasible exactly when equal tuples of known and selected values always imply equal targets. For C and M separately, rank distinct selected tuples by first appearance in state order. Width is the least integer b with 2^b at least the tuple count. K is the sum of selected probe costs. Keep the least mask for each nondominated [C,M,K] triple. Choose the lexicographically least triple in order, then the least mask. If none is feasible, HOLD. The plan MUST be fixed independently of the actual hidden state.

## Observation encoding

Use each selected tuple in column order. Encode C and M ranks as unsigned most significant bit first, with exactly the agreed width. Zero bits means no symbol and no wait. A missing nonempty symbol is a HOLD. Reject out-of-range ranks, wrong widths, unknown observations and impossible combinations. Look up the sole target from known, ranks and selected K values. Recheck the binding before reading, transmitting, retaining and releasing. Separate authenticated framing and trusted evidence are required. A bit string alone proves nothing. Writes MUST independently check the live fence atomically with the effect. This profile grants no write authority.

## Missing observation symbols

| Agreed width | Observation | Result |
| --- | --- | --- |
| Zero | No symbol | Continue without waiting for a symbol. Permission checks may still require a call. |
| One bit | 0 | Decode rank zero. |
| One bit | Nothing received | HOLD. A timeout cannot supply a bit. |
