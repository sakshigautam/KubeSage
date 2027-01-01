# KubeSage

KubeSage is a FastAPI-based Kubernetes troubleshooting assistant. It collects cluster
evidence and asks an OpenAI model to produce an evidence-based diagnosis.

## Features

- Lists pods and container states
- Reads pod events and recent logs
- Reads pod metrics from the Kubernetes Metrics API
- Matches cluster evidence to local Markdown runbooks
- Exposes interactive API documentation at `/docs`

## Setup

1. Install dependencies:

   ```powershell
   cd kubesage
   python -m pip install -r requirements.txt
   ```

2. Configure an environment variable:

   ```powershell
   Copy-Item ..\.env.example .env
   $env:OPENAI_API_KEY = "your-key"
   ```

3. Make sure `kubectl` is configured for a cluster you can access.

4. Start the API:

   ```powershell
   uvicorn app.main:app --reload
   ```

## Example requests

List pods:

```powershell
Invoke-RestMethod "http://localhost:8000/pods?namespace=default"
```

Diagnose a namespace and optional pod:

```powershell
$body = @{
  namespace = "default"
  pod_name = "my-pod"
  tail_lines = 100
} | ConvertTo-Json

Invoke-RestMethod `
  -Method Post `
  -Uri "http://localhost:8000/diagnose" `
  -ContentType "application/json" `
  -Body $body
```

The Metrics API is optional. `/diagnose` continues if metrics are unavailable and
records the metrics error in the response.
