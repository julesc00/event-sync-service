# AI Collaboration Record

## Purpose

The take-home assessment encourages AI assistance and asks for transparent
documentation of AI-collaborated brainstorming, planning, and implementation.
This document records the major prompts, decisions, and verification performed
with AI assistance. It is a concise development record rather than a verbatim
transcript.

All generated changes were reviewed in the repository and validated where local
tooling allowed. The developer remains responsible for the architecture,
credentials, AWS account configuration, deployment approvals, and final code.

## Initial application

### Project prompt

Build a full-stack Event Sync Service with:

- A FastAPI backend that ingests CRM and Calendar JSON records.
- Reconciliation of records without a shared identifier.
- Conflict and source-provenance reporting.
- A paginated REST API.
- A Next.js frontend that displays the unified meeting list.
- Tests and clear local setup documentation.

### Resulting implementation

- Async FastAPI and SQLAlchemy backend.
- SQLite persistence for the demo application.
- Time-window and title-similarity reconciliation.
- Cursor-based pagination and in-memory response caching.
- Next.js/TypeScript frontend with conflict and source displays.
- Backend ingestion, reconciliation, and pagination tests.

The detailed functional and architectural decisions are documented in
`README.md` and `IMPLEMENTATION_SUMMARY.md`.

## Containerization prompt

Containerize the backend and frontend while preserving the existing local,
non-Docker startup commands.

### Decisions

- Keep `init-and-run.sh`, `run.sh`, and manual development commands intact.
- Add independent backend and frontend Dockerfiles.
- Use non-root runtime users and container health checks.
- Build the Next.js frontend using standalone output.
- Add service-specific `.dockerignore` files and a repository-level
  `.dockerignore`.
- Add Docker Compose as an optional local runtime.
- Persist the Docker Compose SQLite database in a named volume.
- Use same-origin API requests outside localhost so the frontend and backend can
  share one ALB hostname.

## AWS infrastructure prompt

Provision dev, QA, and production environments in AWS using Terraform, ECS
Fargate, an Application Load Balancer, and ECR.

### Decisions

- Use a reusable `service-stack` Terraform module with separate environment
  roots and remote-state keys.
- Provision an isolated VPC, public ALB subnets, private Fargate subnets, NAT
  gateways, security groups, ECR repositories, ECS services, CloudWatch logs,
  and encrypted EFS storage.
- Route `/api/*` and `/health` to FastAPI; route all other paths to Next.js.
- Store container images in separate backend and frontend ECR repositories.
- Tag images with immutable Git commit SHAs.
- Tag AWS resources with `Service = "event-sync-service"` where supported.
- Keep dev at the Fargate minimum of 0.25 vCPU and 512 MiB per service.
- Retain a NAT gateway for dev tasks in private subnets.
- Disable ECS Container Insights in dev to reduce demo costs.
- Use one NAT gateway in dev/QA and one per availability zone in production.
- Run two frontend tasks in production.

### SQLite constraint

The backend remains at one task in every environment. SQLite is persisted on
EFS for task replacement, but multiple backend writers are intentionally
blocked. Scaling the backend requires migration to a managed database such as
RDS PostgreSQL and an application migration strategy.

## IAM and GitHub OIDC prompt

Configure application roles and authenticate GitHub Actions to AWS without
long-lived access keys.

### Decisions

- Create a distinct ECS execution role for ECR image pulls and CloudWatch logs.
- Create a least-privilege ECS task role with no AWS API permissions until the
  application needs them.
- Authenticate the deployment workflow through a GitHub OIDC deployment role.
- Store the deployment role ARN as `AWS_ROLE_ARN` in each GitHub Environment.
- Restrict the role trust policy to this repository and the `dev`, `qa`, and
  `prod` Environment subjects.
- Keep application runtime roles separate from the GitHub deployment role.

The GitHub deployment role must already exist before the workflow can assume it.
Its trust relationship and permissions policy are separate IAM documents:
`Principal` belongs in the role trust policy, not its permissions policy.

## Deployment workflow prompt

Provide a manually triggered GitHub Actions deployment for dev, QA, production,
and feature branches.

### Decisions

- Use GitHub Environments named `dev`, `qa`, and `prod`.
- Read `AWS_ROLE_ARN`, `AWS_REGION`, and `TF_STATE_BUCKET` from the selected
  Environment.
- Provide `plan` and `apply` manual operations, defaulting to `plan`.
- Keep plan runs read-only with respect to managed infrastructure and container
  images, and upload a human-readable plan artifact.
- On apply, bootstrap ECR when needed, build and push both images, create an
  exact Terraform plan, and apply that saved plan.
- Serialize operations targeting the same environment.
- Use GitHub's native **Use workflow from** ref as the deployed source.
- Do not accept a second checkout-ref input because GitHub Environment branch
  rules evaluate the workflow's `GITHUB_REF`; deploying a different ref would
  undermine that protection.
- Let GitHub Environment reviewers and deployment branch/tag rules form the
  approval boundary.

## Follow-up debugging

AI-assisted troubleshooting also addressed:

- Explicit setuptools package discovery so `backend/data` is not interpreted as
  a second top-level Python package in GitHub Actions.
- Correct backend test fixture paths for the versioned JSON data.
- Alignment of CI with the backend's Python 3.12 requirement.
- Terraform formatting and provider validation.
- GitHub Environment branch-rule behavior for manually dispatched deployments.
- The distinction between an IAM trust policy and a role permissions policy.

## Verification performed

- All 16 backend tests passed.
- Backend editable-build requirement discovery succeeded after package discovery
  was made explicit.
- Frontend TypeScript checking and the optimized standalone build passed.
- Terraform bootstrap, dev, QA, and production configurations initialized and
  validated with Terraform 1.10.5.
- Terraform formatting checks passed.
- GitHub workflow and Docker Compose YAML parsed successfully.

Docker image execution was not validated locally because Docker was unavailable
in the development environment. GitHub Actions performs the actual image builds.

## Human review checklist

Before a real deployment, a developer or cloud administrator must review:

- GitHub OIDC trust subjects, including immutable GitHub owner/repository IDs
  when applicable.
- Deployment-role permissions and least-privilege scope.
- GitHub Environment reviewers and permitted branches/tags.
- AWS region, remote-state bucket, account, certificates, quotas, and expected
  NAT gateway, ALB, EFS, and Fargate costs.
- The SQLite/EFS limitation before treating the service as a scalable production
  workload.
