# cycles-evidence — Changelog

Keep-a-Changelog format. Most recent first. Each entry corresponds to an `info.version` bump in `cycles-evidence-v0.2.yaml` (formerly `drafts/cycles-evidence-v0.1.yaml`).

New entries are added directly to this file. See `scripts/validate_changelogs.py` for the CI check that keeps this in sync with the spec.

---

## v0.2.3 — 2026-12-08

- `ReservationCreateRequestMirror.overage_policy` accepts an explicit `null`,
  matching `ReservationCreateRequest` in cycles-protocol-v0 0.1.25.19, where a
  null policy is treated as absent and inherited. Envelope wire shape and
  `schema_version` are unchanged; existing envelopes remain valid.

## v0.2.2 — 2026-07-28

_(revision 2026-07-28 — classify `remaining_ttl_ms` as non-attested transport metadata)_

- **Reserve-response mirror contract clarified for the additive runtime
  `remaining_ttl_ms` field.** The field is a volatile observation used for
  heartbeat scheduling, not stable decision data, and is deliberately omitted
  from `ReservationCreateResponseMirror` alongside `cycles_evidence`.
  Evidence emitters compute the reserve `evidence_id` over the response without
  either transport-only field. This lets a same-key create replay recompute a
  safe current TTL without changing the original reserve evidence identity.
- Envelope wire shape and `schema_version` are unchanged; existing evidence
  remains valid byte-for-byte.

## v0.2.1 — 2026-07-10

_(revision 2026-07-10 — ErrorResponseMirror re-cut against canonical ErrorCode 0.1.25.13)_

- **`ErrorResponseMirror.error` enum re-cut** against the canonical
  `ErrorCode` enum in `cycles-protocol-v0.yaml` revision 0.1.25.13, per the
  MIRROR CONTRACT ("New canonical constraints MUST be reflected here ...
  before evidence consumers may rely on them"). Adds `LIMIT_EXCEEDED`
  (canonical since runtime revision 0.1.25.12 — the mirror had drifted) and
  `TENANT_CLOSED` (canonical as of runtime revision 0.1.25.13, the
  closed-tenant 409 mutation guard binding). Until this re-cut, an `error`
  envelope wrapping a 429 LIMIT_EXCEEDED or 409 TENANT_CLOSED ErrorResponse
  could not validate against the mirror.
- Envelope WIRE shape unchanged; `schema_version` stays
  `cycles-evidence/v0.1`. Existing envelopes remain valid byte-for-byte —
  the enum widening is additive to the validation surface only. Also drops
  the stale canonical line-number pointer (L429-L446) from the mirror
  description in favor of citing the canonical revision.

## v0.2.0 — 2026-06-24

_(normative cut — promote the CyclesEvidence envelope from `drafts/` to a numbered spec at repo root)_

- Promotes `drafts/cycles-evidence-v0.1.yaml` to `cycles-evidence-v0.2.yaml`
  at the repo root and makes it NORMATIVE. Promotion gate: the Cycles server
  emits CyclesEvidence envelopes and serves the signer JWK Set
  (`getEvidenceJwks`), AND a cross-system consumer integrates against the
  envelope shape — including signer-key authority resolution — end to end.
  That consumer integration is APS's verify-path wiring in
  aeoess/agent-passport-system#47; this cut lands on that PR's merge.
- Makes the signer-key authority-resolution layer NORMATIVE: the
  `did:cycles:<sha256(server_id)>#<kid>` form of `signer_did`, the
  `CyclesEvidenceJwks` / `CyclesEvidenceJwk` key set served at the
  `server_id`-relative `/.well-known/cycles-jwks.json`, the window-bound
  deterministic key selection (`cycles_nbf_ms` / `cycles_exp_ms`), the
  raw-hex ↔ JWK bridge, and the five DISTINCT verification dispositions
  (`authentic` / `binding_only` / `signer_authority_failed` /
  `signer_resolution_failed` / `signature_invalid`). Previously specified as
  an additive draft layer (cycles-protocol#103).
- The envelope WIRE shape is UNCHANGED. The `schema_version` discriminator
  stays `cycles-evidence/v0.1`; v0.1 envelopes (and the 13 golden fixtures)
  remain valid byte-for-byte. v0.2 is an editorial revision of the document,
  not a wire-breaking change — a verifier that does no resolution still
  yields `binding_only` against an unchanged v0.1 envelope.
- Adds this changelog (`info.x-changelog` now points at
  `./changelogs/cycles-evidence-v0.2.md`).

### Provenance (pre-promotion, under `drafts/cycles-evidence-v0.1.yaml`)

The envelope shape, the JCS (RFC 8785) + sha256 content-hash recipe, the
empty-string-sentinel `evidence_id` / `signature` derivation, the per-artifact
payloads (decide / reserve / commit / release / error), and the response
mirrors were developed and reviewed as the `cycles-evidence/v0.1` draft
(runcycles/cycles-protocol#90). The signer-key resolution layer was added to
that draft and design-agreed with APS on cycles-protocol#103 / #112 before
this normative cut.
