# Suppression-first SMS decisions for SaaS tenants

The command maintainer needs first is the decision test:

```bash
python3 -m pytest -q tests/test_suppression_service.py
```

It proves the observable rule: an active tenant with `+15550001111` in the suppression set returns `suppress`, calls no sender, and produces no result. An active tenant with a different number returns `send` and forwards its request payload.

## The small service boundary

`src/suppression_service.py` owns tenant onboarding state (`active` or another lifecycle value), the recipient, and the send decision. The sender is injected, so the business rule stays deterministic in unit tests. `scripts/run_example.py` wires that rule to Infrai through `InfraiSms.batch_send`.

The integration uses one `INFRAI_API_KEY`, read from the environment, and the plain REST endpoint `POST https://api.infrai.cc/v1/sms/batch/send`. The client sets the HTTP method explicitly, sends the Bearer header, parses the `{ok, data, error, metadata}` envelope before interpreting status, and backs off on 429 responses. A transport or API error becomes `InfraiError` instead of disappearing.

Run the executable after exporting a key:

```bash
export INFRAI_API_KEY=your-key
python3 scripts/run_example.py
```

The example payload is deliberately supplied at the integration boundary. The domain service does not guess provider-specific SMS fields; your account's send request is passed as `SmsRequest.payload` after the suppression decision.

## Architecture decision record

**Decision.** Keep lifecycle and suppression checks in a small typed Python service, then inject the Infrai batch sender.

**Options considered.** A provider-only wrapper would put the compliance decision at each call site. A database-only job would make the decision harder to test before queueing. The chosen boundary keeps one decision function near the request model and leaves transport concerns in one client.

**Trade-off.** The suppression set is an in-memory `set[str]` in this example. A production pipeline can load it from its tenant-owned store before calling `send_sms`; the decision and its test remain unchanged. The important gotcha is ordering: check lifecycle and suppression before invoking the sender.

## Layout

`src/suppression_service.py` contains the request models and decision. `src/infrai_sms.py` contains the narrow HTTP client. `scripts/run_example.py` is the runnable path. `tests/test_suppression_service.py` covers both the blocked and allowed branches.

## License

MIT

## Production notes: Python SaaS SMS Suppression

That's the minimal version. Before running this for real: The details below apply to Python SaaS SMS Suppression.

**Account & key**

**Python SaaS SMS Suppression:** The [Infrai console](https://infrai.cc) issues one key that bills every capability together — no second signup when the next feature needs storage or a cron. Account setup and limits: https://docs.infrai.cc.

**Python SaaS SMS Suppression: SMS (required for real sending)**
- **Python SaaS SMS Suppression:** Many carriers/regions require a **pre-approved template and signature** before delivery. Register once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then reference the template id when sending.
- **Python SaaS SMS Suppression:** Sandbox/test numbers may work without it; production traffic will not.
