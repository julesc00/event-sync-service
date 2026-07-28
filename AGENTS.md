# Repository Agent Instructions

## Scope

These instructions apply to the entire repository. Use `README.md` for
user-facing setup and deployment instructions and
`docs/copilot-prompts.md` for the AI-collaboration record.

## Architecture invariants

- Preserve both local workflows: non-Docker development and Docker Compose.
- The backend is Python 3.12, FastAPI, SQLAlchemy, and SQLite.
- The frontend is Node.js 20, Next.js 14, React, and TypeScript.
- Outside localhost, frontend API calls use the current origin. The ALB routes
  `/api/*` and `/health` to FastAPI and other paths to Next.js.
- Backend seed JSON belongs in `backend/data` and must remain available to tests
  and container builds.
- SQLite is persisted on EFS in AWS. Keep the backend desired count at one until
  the application is migrated to a managed multi-writer database.

## Infrastructure invariants

- Use Terraform 1.10.5 or later and the existing environment roots under
  `infrastructure/environments`.
- Keep dev, QA, and production resources and state isolated.
- Preserve NAT gateways and private ECS task subnets. Dev and QA use one NAT
  gateway; production uses one per availability zone.
- Keep dev Fargate tasks at 0.25 vCPU and 512 MiB unless requirements change.
- Keep ECS Container Insights disabled in dev.
- Store backend and frontend images in their environment-specific ECR
  repositories and use immutable commit-SHA tags.
- Apply `Service = "event-sync-service"`, `Application`, `Environment`, and
  `ManagedBy` tags to supported AWS resources.
- Do not commit Terraform state, plan binaries, credentials, private keys, or
  real unreviewed variable files.

## IAM and security

- Keep the ECS execution role and application task role separate.
- Grant the task role no AWS API permissions unless application code requires
  them; add only narrowly scoped permissions.
- Use GitHub OIDC for deployment authentication. Do not add long-lived AWS
  access keys to the workflow.
- Treat the GitHub deployment role trust policy and permissions policy as
  separate documents.
- Preserve GitHub Environment approval and deployment branch/tag enforcement.

## Deployment workflow

- `plan` must not create managed infrastructure or push container images.
- `apply` may bootstrap ECR, push images, and apply the saved Terraform plan.
- The deployed code must be the workflow's native GitHub ref. Do not add a
  separate checkout-ref input that can differ from `GITHUB_REF`.
- Keep deployments to the same environment serialized.
- Feature branches deploy by selecting that branch in GitHub's
  **Use workflow from** control and must satisfy the target Environment rules.

## Validation

Run checks proportional to the changed area:

```bash
cd backend
python -m pytest tests -v --tb=short

cd frontend
npm run type-check
npm run build

terraform fmt -check -recursive infrastructure
terraform -chdir=infrastructure/environments/dev validate
terraform -chdir=infrastructure/environments/qa validate
terraform -chdir=infrastructure/environments/prod validate
```

When changing packaging, also verify editable build requirement discovery. When
changing workflows or Compose, parse or lint the YAML. If a required tool is
unavailable, report the unperformed check rather than claiming success.
