# Chat Page Builder

A chat app where the agent builds pages next to the conversation: dashboards, charts, reports, calculators and trackers. Ask for something to look at, and a page opens in a panel beside the chat. Ask for a change, and the same page updates in place. Pages keep working after the chat ends, read live data under access rules, and can save what visitors enter.

Two agents share the work. **chat-assistant** handles the conversation and the visitor's data. **page-designer** builds the page, checks a private preview and fixes the draft before publishing. The visitor can ask for more changes or restore an earlier version, even in a new chat.

```bash
pip install connic-composer-sdk
connic init my-project --templates=chat-page-builder   # new project
connic init . --templates=chat-page-builder            # existing project
```

[connic CLI docs](https://connic.co/docs/v1/reference/cli)

## How It Works

1. The visitor signs in to the **chat app** (`apps/chat/`) and writes a message. It goes over the `assistant-chat` WebSocket connector, which only that app can open.
2. The `chat-assistant` middleware uses the visitor ID and chat ID as the session key. It tells the assistant which page the visitor has open.
3. **chat-assistant** answers plain questions itself. For a page, it gathers the data (from the conversation, from `db_find`, or sample data it labels as such), stores data that should stay live in the `page_data` collection, and calls `trigger_agent("page-designer", ...)` with a brief and the data or a reference to it.
4. For a new page, **page-designer** reads an example from Files if one is available and writes the source under `pages/`. For a change, it calls `app_open` with the selected instance ID to copy the live source into a fresh folder. It finds and patches the relevant lines.
5. The designer passes the folder to `app_preview` and checks the screenshot, console messages and script errors. It can fix the draft and preview it again up to twice. The live page stays as it was throughout these checks.
6. The designer calls `app_publish` once. For an edit, it supplies the version it opened. If someone else has published since then, the designer reopens the latest version and reapplies the change.
7. **chat-assistant** uses the designer's result (`schemas/page-result.json`) to reply with a short summary and a Markdown link. The chat turns the link into a card showing the published version and opens the page in its panel.

To edit a page from another chat, ask for it by title. The assistant searches the visitor's pages with `app_list_instances`. Ask to restore a version and the designer uses `app_restore` to publish that revision at the same address. Restoring a page changes its source files. Live data and saved check-ins keep their current values.

Every page loads the same base from the **pages app** (`apps/pages/`): Tailwind CSS, Chart.js, Lucide icons, the Inter font and a theme, all served from the app's own host. Models write these libraries well, the default content security policy allows them, and a change to the theme restyles every published page on the next deploy.

## connic Features Used

| Feature | Where |
|---------|-------|
| Apps | `apps/chat.yaml` (the chat) and `apps/pages.yaml` (the page base), built on every deploy |
| App instances (`instances_only`) | The pages app serves only what agents publish, under `/i/<instance id>/` |
| Draft previews and embed links | `user: context.end_user` in `page-designer.yaml` lets `app_preview` read data as the visitor. `app_publish` and `app_restore` return an embed link for that visitor. |
| Embedding (`embed.origins`) | The chat app shows pages in an iframe |
| `content_security_policy` | The chat app allows frames from the pages app's host |
| WebSocket connector (`apps_only`, progress events) | `connectors/assistant-chat.yaml`; the chat shows each step while the designer works |
| `trigger_agent` (agent-to-agent) | chat-assistant hands the brief and data to page-designer |
| Access rules (agents and apps) | `access.apps.pages` limits the agents to instances owned by the visitor. Files and database rules protect drafts, `page_data` and `page_state` separately. |
| `db_find` / `db_insert` / `db_update` / `db_delete` | chat-assistant keeps live datasets in `page_data` |
| Files | `file_list` finds examples. `file_write` adds files. `file_search`, `file_read_text` and `file_patch` let the designer change part of a file. |
| Output schema | `schemas/page-result.json` |
| `reasoning_effort` | `high` for page-designer, `low` for chat-assistant |
| Persistent sessions | `session.key: context.conversation_key` (visitor plus chat), 30-day TTL |
| Concurrency control | One run at a time per chat (`concurrency.key: conversation_id`) |
| `context_compression` | Long chats that build many pages |
| `StopProcessing` middleware | Both agents stop runs that don't come from a signed-in chat visitor |

## Setup

1. **Install the apps' dependencies.** connic installs them on every deploy; `connic dev` builds locally and needs them installed:

   ```bash
   cd apps/chat && npm install && cd ../pages && npm install && cd ../..
   ```

2. **Run or deploy.** `connic dev` for an environment with hot reload, or `connic deploy`. Apps need the developer plan or higher; this template uses two apps per environment.

3. **Upload an example dashboard (optional).** `connic init` skips the examples. Download [index.html](https://github.com/connic-org/connic-awesome-agents/blob/main/chat-page-builder/page-examples/dashboard/index.html), [app.js](https://github.com/connic-org/connic-awesome-agents/blob/main/chat-page-builder/page-examples/dashboard/app.js) and [data.json](https://github.com/connic-org/connic-awesome-agents/blob/main/chat-page-builder/page-examples/dashboard/data.json) from this repository. Open **Files** in your environment and upload all three to `page-examples/dashboard/`. You can also use connic MCP's `write_file`. Add your own examples under `page-examples/<name>/` and the designer picks the one closest to each request without another deployment.

4. **Pin the embed origin.** After the first deployment, open **Apps** and copy the chat app's address (for example `https://chat-1a2b3c4d.connic.app`). In `apps/pages.yaml`, replace `https://*.connic.app` under `embed.origins` with that address or your custom domain. Run `connic deploy` again to apply the change.

5. **Open the chat app** from the Apps page and sign in. Both apps use connic accounts, so project members can try it right away. For customers or employees without a connic account, switch `auth` in `apps/chat.yaml` to `oidc` or `public` (see the [apps docs](https://connic.co/docs/v1/apps)). Pages open through embed links, which sign the panel in as the chat visitor in every mode.

`app_preview` runs in an isolated cloud browser and counts as browser usage. A draft can read the visitor's data under the pages app's access rules. The preview blocks writes, transfers and connector calls. It creates no revision. After a restore, the designer checks the published URL directly and skips this check for `.localhost` addresses.

In public mode the visitor ID belongs to a browser cookie. Clearing that cookie or switching browsers loses access to earlier pages in chat. Choose an account-based sign-in if visitors need to edit pages across devices.

## Data

| Where | What | Who sees it |
|-------|------|-------------|
| `page_data` collection | Datasets chat-assistant stores for live pages, one document per row with a `dataset` field | The visitor it was stored for (`owner`) |
| `page_state` collection | What visitors save on a page (check-ins, notes, settings), with a `kind` field | The visitor who saved it |
| Files `pages/<slug>/` | A working folder for each new page or edit | page-designer, for the same visitor |
| Files `apps/pages/<instance id>/` | Read-only copy of the live source | Agents need both Files and instance read access |

Published versions count toward Files storage until you delete the instance or it expires. To expire instances, add `max_age_days` to the `apps:` entry in `page-designer.yaml`. Working folders are separate and remain in Files.

The agents can only find and edit pages with a matching owner. This excludes older instances that have no owner. The pages app's own sign-in settings still control who can open a published link.

## Customizing

- **Look:** colors, font and chart defaults live in `apps/pages/src/lib/page.js`; the chat app uses the same tokens in `apps/chat/src/styles.css`. Keep one accent color.
- **Design rules:** the "Design" section of `page-designer.yaml`. Rules there plus a good example page do more than a longer prompt.
- **Data sources:** give chat-assistant the tools that reach your data (Python tools, MCP servers, Retrieval) and it passes the results on as `data` or stores them in `page_data`.
- **Models:** Favor speed for chat-assistant. For page-designer, choose a model that can write front-end code and [read screenshots](https://connic.co/docs/v1/build/connic-models#available-models).

## Testing

To check the workflow after `connic dev` or a deploy, use the example conversation below. The first page should open at version 1. After the edit, check that the address stays the same and the card shows version 2. In a new chat, ask to restore version 1 of “Coffee shop sales”. The original table should return as version 3 at the same address.

## Structure

```
chat-page-builder/
  agents/
    chat-assistant.yaml       # Fast chat agent: conversation, data, calls page-designer
    page-designer.yaml        # Builds the draft, checks it with app_preview, then publishes
  apps/
    chat.yaml                 # Chat app: sign-in, connector, CSP for the page frame
    chat/                     # Chat UI (no framework): messages, page cards, page panel
    pages.yaml                # instances_only base: embed origins, data access rules
    pages/                    # Libraries and theme every page loads from /lib/
  connectors/
    assistant-chat.yaml       # apps_only WebSocket with streaming and progress events
  middleware/
    chat-assistant.py         # Session key per visitor and chat, date note, StopProcessing
    page-designer.py          # StopProcessing for runs without a chat visitor
  page-examples/
    dashboard/                # Example page to upload to Files
  schemas/
    page-result.json          # What page-designer returns
  requirements.txt
```

## Example Conversation

```
User: A sales dashboard for our six coffee shops: revenue by month, best products
      and a store ranking. Use sample data.

Bot:  Here's a sales dashboard with sample data: twelve months of revenue against
      last year, revenue by product and all six stores ranked by revenue. Want a
      filter by city next?
      [Coffee shop sales]  (opens in the panel)

User: Make the store table sortable and show the change against last year.

Bot:  Done: the table sorts by any column and shows each store's change against
      last year in green or red.
      [Coffee shop sales]  (new version, same address)
```
