<p align="center">
  <img src="./.github/readme-header.svg" alt="connic agent templates" width="385">
</p>

<p align="center">
  Explore agent projects you can adapt for connic.<br>
  Each template includes the source code and setup instructions.
</p>

<p align="center">
  <a href="https://connic.co/marketplace/agent-templates">Marketplace</a> ·
  <a href="https://github.com/connic-org/connic-skill">Agent setup</a> ·
  <a href="https://github.com/connic-org/connic-composer-sdk">composer SDK</a>
</p>

## Choose a project

Open a folder to see the code and setup instructions. If you’re new to connic, start with the invoice processor. You can check its configuration without a connic account.

<details open>
<summary><strong>Orders and payments</strong></summary>

- [Invoice processor](./invoice/) extracts amounts and checks the math in code.
- [Stripe payment recovery](./stripe-dunning/) drafts a reminder after a failed payment. Replace the payment link before sending.
- [SQS order processor](./sqs-order-processor/) verifies order totals and uses simulated stock levels.
- [Kafka fraud detector](./kafka-fraud-detector/) scores transactions and routes alerts. Your payment system handles any block.

</details>

<details>
<summary><strong>Customer support and messaging</strong></summary>

- [Ticket triage](./customer-support/) classifies requests and drafts answers from your knowledge base.
- [Email helpdesk](./email-helpdesk/) filters incoming mail and can send replies through a connected mailbox.
- [Voice support demo](./voice-customer-support/) answers callers and simulates ticket creation.
- [Telegram assistant](./telegram-personal-assistant/) remembers conversations and saves notes.

</details>

<details>
<summary><strong>Research and knowledge</strong></summary>

- [Lead enricher](./lead-enricher/) researches new signups and scores each company against your criteria.
- [Research assistant](./research-assistant/) combines web and internal research in one report.
- [Retrieval copilot](./retrieval-copilot/) answers questions from internal documents and flags gaps in the documentation.
- [Compliance auditor](./compliance-auditor/) checks for regulatory changes on a schedule and compares them with internal policies.

</details>

<details>
<summary><strong>Files, apps and automation</strong></summary>

- [S3 document processing](./s3-document-pipeline/) extracts and classifies new uploads.
- [PostgreSQL change notifier](./postgres-change-notifier/) prepares alerts for important database changes.
- [Chat page builder](./chat-page-builder/) builds and revises dashboards beside a conversation.
- [Browser automation demo](./browser-automation-demo/) signs in and creates a real connic project.

</details>

## Use a template

For a guided setup, open the [invoice listing](https://connic.co/marketplace/agent-templates/invoice) and copy its instructions into your [connected coding agent](https://github.com/connic-org/connic-skill).

To copy the code locally, use Python 3.11 or later. Replace `invoice` with the folder name of your chosen template.

```bash
pip install connic-composer-sdk
connic init my-agents --templates=invoice
cd my-agents
connic lint
```

Check the template’s model and connector requirements before you run it. Use a test account for any service the agent can write to. Tests and live runs can incur charges.

---

[Testing](https://connic.co/docs/v1/test) · [Deployment](https://connic.co/docs/v1/platform/deployment) · [Contribute a template](./CONTRIBUTING.md)
