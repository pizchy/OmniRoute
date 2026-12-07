# METASUB OmniRoute deployment preparation

Prepared for OmniRoute 3.8.56. No server has been purchased or deployed by these files.

## Host requirements

Use one persistent Linux/Docker instance with an attached data volume and an HTTPS reverse proxy. Never run multiple replicas against the same SQLite volume. The existing Magic2Web Vercel function is not the gateway host. Confirm hosting cost with the owner before provisioning; free model inference does not make hosting free.

## Start

1. Select an approved host and HTTPS domain. Configure the reverse proxy to forward to `127.0.0.1:20128`, including its existing authentication and TLS setup.
2. Run `python3 prepare-env.py --public-url https://YOUR_APPROVED_GATEWAY_DOMAIN`. This writes new secrets only if `.env` does not exist. Keep `.env` and the persistent data volume backed up together.
3. Run `docker compose -f compose.yaml config --quiet` then `docker compose -f compose.yaml up -d` from this directory. Verify the pinned image exists for the host architecture before launch.
4. Sign in using the initial password from the host's private `.env`. Add an authorized provider account through the dashboard. Never copy production keys to source control.
5. Register a restricted inference/catalog API key for Magic2Web. Exclude administration permissions.

## Free vision routing acceptance

Connect only a provider with documented zero-price image-input/text-output models (for example OpenRouter `:free` variants, within its quota). Do not interpret a free trial, subscription, or an unpriced model as free inference. Do not add paid targets to a fallback combo.

Before enabling the Magic2Web adapter, query the authenticated `/v1/models` catalog. The adapter deliberately requires each selected record to have:

- An exact selected model ID ending in `:free`.
- `pricing.prompt` and `pricing.completion` equal to zero, and no nonzero or unknown additional price field.
- `architecture.input_modalities` containing `image` and `architecture.output_modalities` containing `text`.

If this OmniRoute version does not return pricing or capability metadata, keep the adapter disabled. Resolve that compatibility against authoritative provider metadata first; never bypass the zero-cost check. Model aliases and combo names alone cannot prove cost or image support.

Add only after end-to-end verification, in Magic2Web server-side environment settings:

```
OMNIROUTE_BASE_URL=https://YOUR_APPROVED_GATEWAY_DOMAIN/v1
OMNIROUTE_API_KEY=<restricted server-side key>
OMNIROUTE_FREE_VISION_MODELS=<exact verified catalog ID>,<second exact verified catalog ID>
```

These settings activate free-only routing; the adapter must not fall back to the existing Gemini API when the gateway is configured. Keep them unset until the host, provider account, pricing metadata, image input and JSON output have been tested.

## Verify before production

Test one non-sensitive fixture image, then deliberately make the first test target return 503 and confirm the second target succeeds without showing an intermediate error. Test 429, timeout, invalid JSON, truncated output, and every target unavailable. Confirm zero cost in provider records. Retain a clear final failure if every candidate fails; never mark a failed job as complete.

The Magic2Web integration is a separate reviewable change. No billing, entitlement, layout, or Vault schema changes are required.
