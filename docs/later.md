# Later and decided

Small things we chose to leave for later, and decisions we have already made.

## Decided
- **Rounding:** amounts round half-up to the nearest paisa (`round_paisa`). Pinned by a test.
- **Claimed units:** if a customer claims more units than were ordered, the amount uses the ordered
  quantity (never pay more than was bought). This goes beyond the written policy.

## Later
| Item | Revisit when |
|---|---|
| Item/quantity picker in the customer screen (reduces `NEED_INFO`). The engine keeps its own R5/R10 checks, because the API can be called without the screen. | Streamlit/API step |
| Fraction of a minute late (30m30s). Leaning: any fraction past a threshold counts as the next minute. Data has none. | Writing the minutes-late helper |
| Boundaries dev does not settle, decided from policy wording: exactly 24h after delivery is inside the window (R6), exactly 30 days old counts as a recent claim (R14), exactly 30 min past promised is `ON_THE_WAY` (R7). Each needs a boundary test. | Writing R6, R14, R7/R8 |
| Mapping "raita" to "Boondi Raita": who resolves item names (Python vs model). | Extraction step |
| `Order` validator: `total == sum(unit_price * quantity)` (true for all 117 orders today). | Any time |
| A loader that reads only `input` and never parses `expected`, for a stricter agent-side separation. | Building the agent runner |
| `Decision` and extracted-complaint ("facts") models: the output and input of the rules. | Right before R1 |
| `Decision` check that `reason_code` fits `action` (the policy table ties each code to exactly one action). | After R1–R16 exist |
| Explicit `select` list under `[tool.ruff]`. Rules such as TRY and FURB are on from a config outside the repo. | Before CI |

## Holdout exposure
On 2027-01-01, the expected answers of 5 holdout cases (TC-008, 018, 040, 080, 082) were displayed
during a boundary review. They were not used to decide anything. Mention this when reporting the
holdout score.
