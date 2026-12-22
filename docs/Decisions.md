# Implementation decisions

Maintainers · Reviewed December 22, 2026 · [Architecture](Architecture.md) · [Status](Status.md)

These entries document existing behavior and its current rationale. The dates record the review. For a consequential change, add an entry with the trade-off, evidence and reason to revisit. Keep the original identifier and link both entries when superseding a decision.

## D1 — Why leave an ambiguous exercise blank?

**Accepted · December 22, 2026.** A plausible choice can put a real result on the wrong row. If an exact alias selects two rows, [preview](../src/macrofactor_bridge/service.py) reports both candidates and withholds the write. A person must resolve the [mapping](Configuration.md) and preview again. Revisit if the input supplies a reliable discriminator. Keep [duplicate-row coverage](../tests/test_integration.py) for cases where it is absent.

## D2 — Why create a new workbook after preview?

**Accepted · December 22, 2026.** Files or mappings can change during review. Rechecking inputs and validating a separate candidate costs additional I/O but protects the originals and catches stale previews. [Publication](Local-File-Workflow.md#preview-output-and-report-safety) refuses collisions. The exclusive-copy fallback can expose a partial file during copying. Revisit for new storage providers or concurrent writers, with [failure and collision tests](../tests/test_transfer_safety.py) and [ZIP preservation checks](../tests/test_zip_streaming.py).

## D3 — Why is program import manual?

**Accepted · December 22, 2026.** [Source and output audits](Architecture.md#program-gates) verify a candidate against the reviewed template. Only the receiving application can establish what it accepts. This adds a manual step and keeps the bridge offline. Revisit if a supported validation interface becomes available. Preserve the [batch evidence requirements](Program-Batch.md).
