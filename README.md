# BFE-Chatbot-Joule-Verne

> 📖 **Before contributing**, read the [Repository Governance Guide](https://github.com/SFOE/bfe-dm-000-documentation/blob/main/en/annexes/DI.04.A2-DM-GIT_repo_governance.md)

![Repo Owner](https://img.shields.io/badge/Repo_Owner-Sektion%20DI-blue)
![Repo Custodian](https://img.shields.io/badge/Repo_Custodian-Sektion%20DI-blue)
![Section](https://img.shields.io/badge/Section-DI-lightgrey)
![Status](https://img.shields.io/badge/Status-in--development-yellow)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Description / Purpose

Joule Verne :zap: is a RAG chatbot that helps the Swiss Federal Office of Energy (SFOE) answer requests from the general public and parliamentarians. It is built on public SFOE data and runs on Amazon Bedrock AgentCore.

## License & Privacy

This repository is under the [MIT License](./LICENSE) in alignment with Swiss federal open source policy ([Art. 9 LMET](https://www.fedlex.admin.ch/eli/cc/2023/682/fr#art_9), [Em002 series](https://www.bk.admin.ch/bk/fr/home/digitale-transformation-ikt-lenkung/bundesarchitektur/open_source_software/hilfsmittel_oss.html)).

## SFOE-Data Management References

- [SFOE-DM: Digital governance directives](https://intranet.collab.admin.ch/uvek/bfe/de-ch/Organisation/Datenmanagement/Richtlinien-Datenmanagement/Seiten/default.aspx)

## Installation & Setup, Usage and Folder Structure

See [How to Install & Run Project](#how-to-install--run-project) (environment, local run, folder structure) and [Usage](#usage) below.

<details>
<summary>Table of Contents</summary>
   
1. [Joule Verne Overview](#joule-verne-overview)
   - [Presentation](#presentation)
   - [Features](#features)
   - [Usage](#usage)
2. [Agentic AI](#agentic-ai)
   - [Retrieval-Augmented Generation](#retrieval-augmented-generation)
   - [AgentCore Implementation](#agentcore-implementation)
3. [Cloud Architecture](#cloud-architecture)
   - [AWS Infrastructure](#aws-infrastructure)  
   - [Components](#components-overview)
   - [Request Flow](#request-flow)
   - [Security Groups](#security-groups)
   - [CI/CD Pipeline](#cicd-pipeline)
   - [Release Protocol (Blocked Pipeline)](#release-protocol-if-merge-main--production-is-blocked)
4. [How to Install & Run Project](#how-to-install--run-project)
   - [Folder Structure](#folder-structure)
   - [Environment & Local Run](#environment--local-run)
   - [Environment Variables](#environment-variables)    
5. [References](#references)
    
</details>

## Joule Verne Overview
### Presentation
![Watch the demo](docs/bfe-chatbot-demo-ezgif.com-speed.gif)
Joule Verne is a chatbot that was designed with the aim of answering requests received by the Swiss Federal Office of Energy (SFOE), ranging from the general public to parliamentarians. It was built solely using public data, that can be found on the [Publication database](https://www.bfe.admin.ch/bfe/en/home/news-und-medien/publikationen.exturl.html/aHR0cHM6Ly9wdWJkYi5iZmUuYWRtaW4uY2gvZW4vc3VjaGU=.html?keywords=&q=&from=20.10.2025&to=24.10.2025&nr=), the official [website](https://www.bfe.admin.ch/bfe/en/home.html) of the SFOE, [EnergieSchweiz](https://www.energieschweiz.ch/), [Aramis](https://www.aramis.admin.ch/) research project publications, and [Fedlex](https://www.fedlex.admin.ch/) legal texts. The main purpose of this agent is to support the Bundes-und Parlamentsgeschaefte Section to answer all letters addressed to the SFOE. Sources are shown with each answer and can be downloaded for consultation.

### Features

- **Document upload** — Upload up to 5 documents (PDF, TXT, DOCX, XLSX, CSV, max 10 MB each) to ask questions about them during the session. Uploaded documents are indexed into a lightweight per-session RAG index for retrieval. Large text documents are automatically summarized; large tabular files (XLSX, CSV) are routed to Code Interpreter for analysis.
- **Web search mode** — Switch between the internal BFE knowledge base and an external web search agent. The mode is locked once a conversation starts.
- **Conversation history** — Chats can be saved per user (opt-in) and resumed later. The conversation index is stored in DynamoDB and full transcripts in S3. When persistence is disabled, chats remain ephemeral.
- **Personal/group knowledge bases** — Additional knowledge bases can be exposed as selectable chat modes, with per-KB upload/delete allowlists by email.
- **Source display** — The sidebar shows all cited sources: PDF downloads, website links, and Fedlex law references.
- **Feedback system** — Rate answers with thumbs up/down and leave optional text comments. Feedback is stored in S3 for evaluation.
- **Reasoning trace** — Expand the "Denkprozess" section to see the agent's reasoning steps, knowledge base lookups, and tool calls.
- **Interrupted query recovery** — If processing is interrupted (e.g., by a page interaction), the app detects it and offers a retry button.
- **Release notes** — Available via the sidebar footer link, automatically fetched from GitHub releases at build time.
- **Group-based authorization** — Access is restricted via Cognito groups (`ALLOWED_COGNITO_GROUPS`).
- **Multilingual UI** — The frontend supports German, French, Italian, and English.

### Usage

If you have an account, you can check the chatbot at https://www.joule-verne.ch.
More information on how to use the agent and the data it relies on can be found [here](docs/chatbot-instructions.docx).

> [!CAUTION]
> When using the app, the user should always be very careful not to prompt any private data, and check the sources when unsure.


## Agentic AI
### Retrieval-Augmented Generation (RAG)
The technique used to design the agent is called Retrieval-Augmented Generation. The idea is to upload the data we want our agent to know into a vector database. For this, they will be chunked and vectorized, that is, embedded in a mathematical form. When a user makes a query to the chatbot, the query will be compared to the vector database and a semantic search will be performed, retrieving the most similar documents from the database. These documents are then added to the user's question in the prompt and the LLM will reply according to this combined prompt and context. For more details please consult the [References](#references) section.


### AgentCore Implementation
The agent is deployed on **Amazon Bedrock AgentCore Runtime** and uses **Claude Sonnet 4.6** as LLM (configured in the infrastructure repo). A single AgentCore runtime endpoint handles both knowledge base retrieval and web search capabilities, controlled via the `enable_web_search` flag per request.

Four knowledge base buckets are used:
| Bucket env var | Content |
|---|---|
| `PDF_BUCKET` | Public PDF documents from the Publications Database and Aramis research projects |
| `EXTRACTED_BUCKET` | Extracted text versions of PDFs (chunked with `_partN.txt` naming) |
| `WEBSITE_BUCKET` | Scraped content from the official BFE website and EnergieSchweiz |
| `FEDLEX_BUCKET` | Swiss federal law texts from Fedlex |

Three knowledge bases are configured: two use semantic chunking (documents and website) and one uses hierarchical chunking (Fedlex). Data sources are automatically synced via scheduled pipelines (see infrastructure repo for details).

The agent has access to the following tools:
- **Filtered KB Search** — retrieves documents from specific knowledge bases with metadata filters
- **Web Search** — queries the web via Tavily
- **ARAMIS Search** — queries the ARAMIS research project API
- **ARAMIS Project Details** — fetches detailed information about a specific ARAMIS project
- **Code Interpreter** — executes Python code for data analysis (e.g., uploaded spreadsheets)

## Cloud Architecture
### AWS Infrastructure
<img width="1600" height="900" alt="image" src="https://github.com/user-attachments/assets/e58f5881-1750-4406-9015-31d50055ad4c" />


### Components Overview

- **CloudFront + WAF**
  CloudFront acts as a CDN for caching and low latency and WAF protects against common web attacks

- **Virtual Private Cloud (VPC)**
  Provides network isolation with private and public subnets across two Availability Zones (AZs)
> [!NOTE]
> Deployment spans two AZs for ensuring high availability.

- **Load Balancer (ALB)**  
  - Located in public subnets, distributes incoming traffic to ECS tasks
  - Present in both AZs for high availability
  - Associated Security Group: allows inbound traffic on port 443 from CloudFront
    
> [!TIP]
> Another option for the ALB would be to put it in a private subnet for enhanced security. If doing this, a NAT Gateway should also be added so that it can communicate through a secure internet connexion the tokens to Cognito. It was decided to opt for this public option as it is still safe and including a NAT Gateway is more expensive.

- **Elastic Container Service (ECS) using Fargate**
  - Runs Docker containers inside private subnets for security
  - Containers listen on port **8000** (FastAPI/Uvicorn)
  - ECS Service is deployed across both AZs for fault tolerance
  - Associated Security Group: allows inbound traffic on port 8000 from the Load Balancer Security Group
    
> [!NOTE]
> ECS uses **Fargate**, so no management of underlying instances is required as it is serverless.


- **VPC Endpoints**  
  - Enable private, secure access to AWS services without internet traffic (also less expensive than using a NAT Gateway), including:  
    - S3 for retrieving the files stored in S3
    - Bedrock AgentCore for agent runtime invocations
    - ECR for calling the Docker image 
    - CloudWatch for logging and monitoring
      
> [!NOTE]
> The Endpoint type of S3 is Gateway, so instead of being only attached to the corresponding subnets and security groups, the routing table of the private subnets must be modified to include the endpoint.

- **AWS Cognito**  
  Handles user authentication and authorization through a User Pool. Access is restricted to specific Cognito groups defined in the `ALLOWED_COGNITO_GROUPS` environment variable.

- **CloudWatch**
  Aggregates logs and metrics from ECS for observability


### Request Flow

1. User request hits **CloudFront + WAF** for caching and security.
2. Request forwarded to the **Application Load Balancer** (ALB) in the public subnet.
3. If the ALB recognizes the JWT tokens, it goes to step 5 directly.
4. The ALB redirects the user to **Cognito** frontpage, where the user must authenticate.
5. The ALB routes traffic to ECS tasks running in private subnets through a target group.
6. ECS containers listen on port **8000** and process the request.
7. Containers interact with **S3**, **Bedrock AgentCore**, and other AWS services via **VPC endpoints**.
8. Logs and metrics are sent to **CloudWatch**.

### Security Groups

| Load Balancer SG           | Port range/protocol                                     |        Source/Destination                       |
|-------------------------|----------------------------------------------|----------------------------------------------|
| Inbound        | HTTPS 443             | CloudFront IP range (list defined by AWS)|
| Outbound           |    HTTPS 443   | Default route 0.0.0.0/0 |
| Outbound       |   All TCP 	0 - 65535 |   ECS SG |

| Elastic Container Service SG           | Port range/protocol                                     |        Source/Destination                       |
|-------------------------|----------------------------------------------|----------------------------------------------|
| Inbound        | HTTPS 443             | ECS SG|
| Inbound       |  HTTP 8000  |  Load Balancer SG   |
| Outbound           |    All TCP   | Default route 0.0.0.0/0 |

> [!IMPORTANT]
> To allow a route 443 all the way through (in and out) is primordial to allow the JWT exchange between the ALB and Cognito.
> The VPC endpoints are contained in the ECS Security group, so opening an https inside of the ECS SG is necessary to allow traffic with the S3 Gateway Endpoint.


### CI/CD Pipeline

The repository uses GitHub Actions (`.github/workflows/upload-to-ecr.yml`) with reusable workflows from `SFOE-prometheon/github-terraform-workflows`:

| Trigger | Image tag | Target |
|---------|-----------|--------|
| Pull Request (opened/sync/reopen) | `pr-<number>` | Dev ECR |
| Push to `main` | `latest` | Dev ECR |
| GitHub Release created | `<tag_name>` | Dev + Prod ECR |

The Docker build uses a multi-stage Dockerfile:
1. **Frontend build** — Node 22 Alpine builds the Vue app with Vite
2. **Backend + runtime** — Python 3.14 Alpine (via `uv`) installs dependencies, copies backend source, frontend static files, and fetches release notes at build time

### Release Protocol if merge main → production is blocked

#### Cherry-Picking from main

Use this strategy when the feature branch was already created from `main` and needs to reach `production` before the blocked pipeline is unblocked.

Instead of merging the whole branch into `production` — which would pull in unrelated `main` commits — only the commits that belong to the feature are cherry-picked onto `production`.

**Step 1 — Identify the merge commit on `main`**

After the feature is merged into `main`, find the merge commit hash.

```bash
git log --oneline --graph --decorate -30
```

Example output:

```
*   a1b2c3d (HEAD -> main) Merge feature/PROJ-123-payment into main
|\
| * 9f8e7d6 feat(PROJ-123): validate card expiry
| * 3c4d5e6 feat(PROJ-123): implement new payment flow
|/
* 0a1b2c3 Previous commit on main
```

**Step 2 — List the commits belonging to the merge**

Once you have the merge commit hash (e.g. `a1b2c3d`):

```bash
# List commits introduced by the merge (second-parent range)
git log <MERGE_COMMIT>^..<MERGE_COMMIT>^2 --oneline

# Concrete example
git log --oneline a1b2c3d^..a1b2c3d^2

# Output:
#   9f8e7d6 feat(PROJ-123): validate card expiry
#   3c4d5e6 feat(PROJ-123): implement new payment flow
```

> [!NOTE]
> This second-parent trick only works when the feature was merged with a real **merge commit** (two parents). If `main` uses **squash merge** or **fast-forward/rebase**, there is no second parent and `^2` will fail — in that case cherry-pick the single resulting commit instead.

**Step 3 — Cherry-pick the commits onto a `release/cherry-pick` branch**

Cherry-pick in **chronological order** (oldest commit first):

```bash
git checkout production
git pull origin production
git checkout -b release/cherry-pick-branch

# Cherry-pick each commit individually (oldest first)
git cherry-pick 3c4d5e6
git cherry-pick 9f8e7d6

# — OR — cherry-pick the whole range in one command.
# Note the trailing ^ on the first hash: it includes 3c4d5e6 itself,
# since the range A..B excludes A.
git cherry-pick 3c4d5e6^..9f8e7d6

git push origin release/cherry-pick-branch
```

## How to Install & Run Project
### Folder structure
```
.
└── BFE-Chatbot-Joule-Verne/
    ├── .github/
    │   └── workflows/
    │       └── upload-to-ecr.yml       # CI/CD: build, scan, push Docker image to ECR
    ├── backend/
    │   ├── src/
    │   │   └── jouleverne/
    │   │       ├── __init__.py
    │   │       ├── __main__.py         # Uvicorn entrypoint
    │   │       ├── app.py              # FastAPI app: middleware, routers, static files
    │   │       ├── config.py           # Pydantic Settings (env vars)
    │   │       ├── models/             # Pydantic request/response models
    │   │       ├── routes/             # API route handlers (chat, documents, feedback, sources, releases, links, kbs, kb_upload, conversations)
    │   │       └── services/           # Business logic (agent, clients, conversations, doc_index, documents, error_handler, feedback, security, session_files, usage)
    │   ├── tests/                      # pytest test suite
    │   ├── pyproject.toml              # Python project config (dependencies via uv)
    │   ├── uv.lock                     # Locked dependencies
    │   ├── env.example                 # Example .env file
    │   └── docker-compose.yml          # Local Docker dev setup
    ├── frontend/
    │   ├── src/
    │   │   ├── components/             # Vue components
    │   │   ├── composables/            # Vue composables (useChat, useDocuments)
    │   │   ├── locales/                # i18n translation files
    │   │   ├── router/                 # Vue Router configuration
    │   │   ├── services/               # HTTP client (axios)
    │   │   ├── stores/                 # Pinia stores (chat, language)
    │   │   ├── types/                  # TypeScript type definitions
    │   │   └── views/                  # Page-level Vue components
    │   ├── package.json                # Node dependencies
    │   └── vite.config.ts              # Vite build config with API proxy
    ├── scripts/
    │   ├── fetch_releases.py           # Fetches GitHub releases → release_notes.json
    │   └── cloudfront_waf_config.md    # CloudFront/WAF setup notes
    ├── docs/
    │   ├── bfe-chatbot-demo-ezgif.com-speed.gif
    │   └── chatbot-instructions.docx
    ├── .dockerignore
    ├── .gitignore
    ├── Dockerfile                      # Multi-stage build (frontend + backend)
    └── README.md
```

### Environment & Local Run

**Backend:**

```bash
cd backend
uv sync                          # Install Python dependencies
cp env.example .env              # Configure environment variables
uv run jouleverne                # Runs FastAPI on http://localhost:8000
```

**Frontend (development with hot-reload):**

```bash
cd frontend
npm install
npm run dev                      # Runs Vite dev server on http://localhost:5173
                                 # API requests are proxied to localhost:8000
```

**Full stack via Docker:**

```bash
docker build -t jouleverne .
docker run -p 8000:8000 --env-file backend/.env jouleverne
```

### Environment Variables

The following environment variables are required (set in `.env` locally, or in the ECS task definition for deployment):

**App**

| Variable | Description |
|----------|-------------|
| `ENVIRONMENT` | Deployment environment (`DEV` enables debug logging; default `production`) |
| `RATE_LIMIT` | Request rate limit (default `100/minute`) |
| `ALLOWED_ORIGINS` | JSON list of allowed CORS origins (default `["http://localhost:5173"]`) |
| `AWS_REGION` | AWS region (e.g. `eu-central-1`) |

**AgentCore**

| Variable | Description |
|----------|-------------|
| `AGENTCORE_RUNTIME_ARN` | ARN of the Bedrock AgentCore runtime (required) |
| `AGENTCORE_ENDPOINT_ARN` | ARN of the AgentCore endpoint (optional) |

**S3 buckets (knowledge bases + feedback)**

| Variable | Description |
|----------|-------------|
| `PDF_BUCKET` | S3 bucket containing the PDF documents |
| `EXTRACTED_BUCKET` | S3 bucket with extracted text files |
| `WEBSITE_BUCKET` | S3 bucket with scraped BFE website content |
| `FEDLEX_BUCKET` | S3 bucket with Fedlex law texts |
| `FEEDBACK_BUCKET` | S3 bucket for storing user feedback |

**Auth & knowledge base display**

| Variable | Description |
|----------|-------------|
| `ALLOWED_COGNITO_GROUPS` | Comma-separated Cognito group names allowed to access the app (empty = open) |
| `KB_DISPLAY_NAMES` | Knowledge base display names for the UI (format: `id:DE\|FR\|IT\|EN`, or `id:Name` for all locales) |
| `PROMPT_ADMIN_EMAILS` | E-mails (`\|`-separated) allowed to open the footer page "Agent prompts" and edit/version the agent's system prompts (empty = nobody) |
| `SUPERSET_ALLOWED_EMAILS` | E-mails (`\|`-separated) allowed to use the exclusive "Superset agent" chat mode (its tools can modify Superset; empty = nobody) |
| `UPLOAD_ALLOWED_EMAILS_BY_KB` | Per-KB upload/delete allowlist by email (format: `kb_id:email1\|email2, kb_id2:email3`; empty = open) |

**Personal/group knowledge bases**

| Variable | Description |
|----------|-------------|
| `SPECIFIC_KB_DISPLAY_NAMES` | Specific KBs selectable as a chat mode (format: `id:prefix:DE\|FR\|IT\|EN` or `id:prefix:Name`) |
| `SPECIFIC_KBS_BUCKET` | S3 bucket holding the original uploaded documents for specific KBs |
| `SPECIFIC_KBS_EXTRACTED_BUCKET` | S3 bucket holding the processed/extracted content the specific KBs sync from |
| `UPLOAD_URL_EXPIRATION` | Presigned upload URL expiration in seconds (default `900`) |

**Conversation history (persistent per-user chats)**

| Variable | Description |
|----------|-------------|
| `CONVERSATIONS_TABLE` | DynamoDB table for the conversation index + user preferences (empty = persistence disabled) |
| `CONVERSATIONS_BUCKET` | S3 bucket holding full chat transcript JSON (empty = persistence disabled) |
| `CONVERSATIONS_PREFIX` | S3 prefix for saved conversation transcripts (default `sessions/`) |
| `EPHEMERAL_PREFIX` | S3 prefix for opt-out short-lived transcripts (default `ephemeral/`; must match the agent) |

**Uploaded-document RAG (per-session index)**

| Variable | Description |
|----------|-------------|
| `EMBEDDING_MODEL_ID` | Bedrock embedding model for indexing uploaded docs (default `amazon.titan-embed-text-v2:0`) |
| `EMBEDDING_DIMENSIONS` | Embedding vector dimensions (default `1024`) |
| `DOC_CHUNK_TOKENS` | Approx. chunk size in tokens (default `512`) |
| `DOC_CHUNK_OVERLAP_TOKENS` | Chunk overlap in tokens (default `60`) |
| `DOC_SEARCH_TOP_N` | Number of chunks returned per document search (default `5`) |

## References
- Gao, Yunfan, et al. "Retrieval-augmented generation for large language models: A survey." arXiv preprint arXiv:2312.10997 2.1 (2023).
- [AWS Bedrock AgentCore documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/agentcore.html)
- [AWS Python SDK documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)

## Contact

- **Contact:** [digitalisierung@bfe.admin.ch](mailto:digitalisierung@bfe.admin.ch)
