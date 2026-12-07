# Maxillian — AI Phone Assistant

A small web application foundation for an AI call companion. It includes a responsive dashboard and a server-side Azure OpenAI chat endpoint. The phone-provider integration is deliberately not enabled yet; no calls are placed or answered by this starter.

## Run locally

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` with your Azure OpenAI resource endpoint, API key, and deployed chat model name. Keep `.env` private; never commit credentials. Then start the app:

```bash
uvicorn app:app --reload
```

Open <http://127.0.0.1:8000>. The dashboard can be viewed without credentials; chat responds once Azure is configured. `GET /api/health` reports whether the required server-side settings are present.

## Configuration

- `AZURE_OPENAI_ENDPOINT`: Azure OpenAI resource endpoint, e.g. `https://your-resource.openai.azure.com`
- `AZURE_OPENAI_API_KEY`: secret stored only on the server
- `AZURE_OPENAI_DEPLOYMENT`: the deployment name from your Azure AI Foundry/Azure OpenAI resource
- `AZURE_OPENAI_API_VERSION`: API version supported by your Azure resource; defaults to `2024-10-21`

## Phone integration status

This version does **not** make or receive real telephone calls. To build that safely, first select a telephony provider (such as Twilio or Vonage), a deployment region, and provision/verify a phone number. The provider's webhook/signature validation, consent/recording disclosures, and emergency-call behavior must then be implemented and tested for that provider and region.

## Current limitations

- Chat requests are stateless and chat history is not persisted by the server.
- There is no user authentication or production rate limiting; do not expose this starter publicly as-is.
- Configure HTTPS, authentication, rate limiting, secret management, logging redaction, and monitoring before production deployment.
- Azure OpenAI must be provisioned separately. No API credentials are included in this repository.
