# S3 Document Pipeline

Automatically process documents uploaded to an S3 bucket. The pipeline extracts content, identifies entities, classifies the document type, and routes it to the right team.

```bash
pip install connic-composer-sdk
connic init my-project --templates=s3-document-pipeline   # new project
connic init . --templates=s3-document-pipeline            # existing project
```

[connic CLI docs](https://connic.co/docs/v1/reference/cli)

## How It Works

1. A file lands in your S3 bucket.
2. The **S3 inbound connector** triggers `document-pipeline`.
3. **document-intake** (LLM) extracts text, metadata, entities, and a summary. Middleware rejects unsupported file types with `StopProcessing` before the LLM runs.
4. **document-classifier** (LLM) classifies the document and decides where it should be routed.

## connic Features Used

| Feature | Where |
|---------|-------|
| **S3 inbound connector** | Triggers pipeline on file upload |
| Workflow agent | `document-pipeline.yaml` |
| `StopProcessing` middleware | `middleware/document-intake.py` rejects unsupported file types |
| Output schemas | `schemas/intake-result.json`, `schemas/classification-result.json` |
| `retry_options` | Each intake model request gets up to 3 attempts on transient failures |
| Multimodal input | Check [file support](https://connic.co/docs/v1/build/connic-models#file-input) for the model in `document-intake.yaml` |

## Testing

Run `connic test` from the project root. The suite (`tests/`) covers `document-intake` and the full `document-pipeline` end-to-end. Both agents are tool-less, so no mocks are needed; payloads mimic the S3 inbound connector shape with the document text supplied inline.

## Connector Setup

Add an **S3 inbound** connector from the agent detail page in the [connic dashboard](https://connic.co):

| Setting | Value |
|---------|-------|
| Bucket name | `your-documents-bucket` |
| Region | `eu-central-1` |
| AWS Access Key ID | Your IAM access key with S3 permissions |
| AWS Secret Access Key | Your IAM secret key |
| Key prefix (optional) | `inbox/` (only trigger for files in this prefix) |
| Key suffix (optional) | `.pdf` (only trigger for PDFs) |
| Event types | `created` |
| Include file content | `true` (downloads and sends file content to the agent) |
| Max file size (MB) | `50` |
| Linked agent | `document-pipeline` |

After creating the connector, open its detail page to copy the auto-generated **Webhook URL**. Configure [S3 Event Notifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/NotificationHowTo.html) on your bucket to send events to that URL.

If your S3 bucket is in a private network, enable **Connect via bridge** and run the [connic bridge](https://connic.co/docs/v1/platform/bridge) in your VPC.

Optionally add an **HTTP Webhook (outbound)** connector to forward classification results to your document management system.

## Structure

```
s3-document-pipeline/
  agents/
    document-intake.yaml       # Extracts content and entities from uploaded files
    document-classifier.yaml   # Classifies and routes documents
    document-pipeline.yaml     # Workflow for intake and classification
  middleware/
    document-intake.py         # File type validation with StopProcessing
  schemas/
    intake-result.json         # Extraction output schema
    classification-result.json # Classification output schema
  requirements.txt
```
