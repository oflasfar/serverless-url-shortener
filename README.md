# Serverless URL shortener

[![CI](https://github.com/oflasfar/serverless-url-shortener/actions/workflows/ci.yml/badge.svg)](https://github.com/oflasfar/serverless-url-shortener/actions/workflows/ci.yml)

I designed and built this URL shortener on AWS serverless services: paste a long link, get a short one, and see how many times it was opened.

I wanted a complete project, from the Terraform code to the CI/CD pipeline, without paying for an AWS account. I run it on [LocalStack](https://www.localstack.cloud/), on my machine and in GitHub Actions, and I share it here for anyone who finds it useful.

- **API**: API Gateway and Python Lambda functions
- **Data**: DynamoDB
- **Click counting**: asynchronous, with SQS and a worker Lambda
- **Website**: static page on S3
- **Infrastructure**: Terraform modules, one IAM role per function

## How I designed it

```mermaid
flowchart LR
    user([Browser])
    site[S3 website]
    api[API Gateway]
    create[Lambda<br/>create-link]
    redirect[Lambda<br/>redirect]
    stats[Lambda<br/>get-stats]
    worker[Lambda<br/>process-clicks]
    queue[[SQS clicks]]
    dlq[[SQS dead-letter queue]]
    links[(DynamoDB<br/>links)]
    events[(DynamoDB<br/>click-events)]

    user -->|loads the page| site
    user -->|calls| api
    api -->|POST /links| create
    api -->|"GET /{code}"| redirect
    api -->|"GET /stats/{code}"| stats
    create -->|save| links
    redirect -->|read URL| links
    stats -->|read counter| links
    redirect -->|click event| queue
    queue --> worker
    queue -->|after 3 failures| dlq
    worker -->|increment counter| links
    worker -->|remember message ID| events
```

| Route | What it does | Responses |
| --- | --- | --- |
| `POST /links` | Creates a short link from `{"url": "https://..."}` | `201`, `400` |
| `GET /{code}` | Redirects to the original URL and queues a click event | `302`, `404` |
| `GET /stats/{code}` | Returns the URL, the number of clicks and the dates | `200`, `404` |

## Repository layout

```
.
├── .github/workflows/ci.yml   # pipeline
├── docker-compose.yml         # LocalStack
├── docs/decisions.md          # why I chose each service
├── src/                       # Lambda functions
├── terraform/
│   ├── environments/          # one variable file per target
│   ├── modules/               # api, dynamodb, iam, lambdas, queue, s3_site
│   └── *.tf                   # providers and module wiring
├── tests/
│   ├── unit/                  # pytest and moto, no Docker needed
│   └── integration/           # calls the deployed API
└── web/                       # static page
```

## How I run it

This is my local workflow, and it works the same way for anyone who wants to try the project. It needs Docker, Make, Python 3.12 or later with `venv`, [Terraform 1.17](https://developer.hashicorp.com/terraform/install) and a free [LocalStack account](https://app.localstack.cloud/) (Hobby plan, non-commercial use).

### 1. Configure the token

```bash
cp .env.example .env
```

The token comes from the [Auth Tokens page](https://app.localstack.cloud/workspace/auth-tokens) and goes in `.env`. This file is ignored by Git, so everyone keeps their own token on their machine.

### 2. Deploy

```bash
make up      # start LocalStack
make plan    # see what will be created
make apply   # deploy, takes a few minutes
```

Terraform prints `api_url` and `site_url` at the end. Open `site_url` in a browser, or use the API directly:

```bash
API=$(terraform -chdir=terraform output -raw api_url)

curl -X POST "$API/links" -H 'Content-Type: application/json' -d '{"url": "https://example.com"}'
curl -i "$API/<code>"
curl "$API/stats/<code>"
```

The counter is updated by the worker, so a click can take a few seconds to appear.

### 3. Test and clean up

```bash
make test               # unit tests
make test-integration   # tests against the deployed API
make destroy            # delete the resources
make down               # stop LocalStack and delete its data
```

`make lint` runs the same static checks as the pipeline. It also needs [TFLint](https://github.com/terraform-linters/tflint) and [Checkov](https://www.checkov.io/).

### Look inside LocalStack

Any AWS client works with the LocalStack endpoint and fake credentials:

```bash
export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_DEFAULT_REGION=eu-west-3

aws --endpoint-url http://localhost:4566 dynamodb scan --table-name url-shortener-local-links
aws --endpoint-url http://localhost:4566 sqs list-queues
aws --endpoint-url http://localhost:4566 lambda list-functions --query 'Functions[].FunctionName'
aws --endpoint-url http://localhost:4566 logs tail /aws/lambda/url-shortener-local-redirect
```

### If something goes wrong

- **LocalStack stops with "License activation failed"**: the token in `.env` is missing or wrong.
- **`site_url` does not resolve**: some routers block public names that point to `127.0.0.1`. Add the hostname of `site_url` to `/etc/hosts`, or use another DNS server.

## My pipeline

I wrote [`ci.yml`](.github/workflows/ci.yml) to run on every pull request and on every push to `main`.

1. **Terraform checks**: `terraform fmt`, `terraform validate`, TFLint and a Checkov security scan.
2. **Unit tests**: Ruff, then pytest.
3. **Deploy to LocalStack and test**, only if the first two jobs pass and a LocalStack token is configured. LocalStack starts as a service container, then the job runs `terraform plan`, `terraform apply`, the integration tests and `terraform destroy`. The plan is shown in the job summary.

The Checkov rules I chose not to follow are listed in [`.checkov.yaml`](.checkov.yaml), each with its reason.

I do not put any token or personal credential in this repository: everyone uses their own. To enable the third job in a fork, add a repository secret named `LOCALSTACK_AUTH_TOKEN` in **Settings > Secrets and variables > Actions**. Without it, the job is skipped with a warning and the other checks still run. GitHub does not share secrets with pull requests from forks or Dependabot, so the job is skipped for them too.

## Deploy to a real AWS account

I have only deployed this project to LocalStack so far. The Terraform code does not depend on it: when `localstack_endpoint` is not set, the provider and the URLs switch to AWS.

1. Configure AWS credentials, for example with `aws sso login`.
2. Add an S3 backend in `terraform/versions.tf`, so the state is not stored on one machine:

   ```hcl
   terraform {
     backend "s3" {
       bucket       = "my-terraform-state"
       key          = "url-shortener/dev.tfstate"
       region       = "eu-west-3"
       use_lockfile = true
     }
   }
   ```

3. Start from an empty state, **not** the LocalStack one, and deploy:

   ```bash
   terraform -chdir=terraform init -reconfigure
   terraform -chdir=terraform apply -var-file=environments/aws.tfvars
   ```

Before opening it to the public, I would add:

- CloudFront in front of the bucket, for HTTPS and a private bucket
- a custom domain, because API Gateway URLs are not short
- authentication or a WAF on `POST /links`, to limit abuse
- an alarm on the dead-letter queue

## My technical choices

- **One role per function.** For example, `redirect` can read a link and send a message, but cannot change the table. The LocalStack Hobby plan does not enforce IAM policies, so the tests do not prove that these permissions are sufficient. That has to be checked on AWS.
- **Each click is counted once.** SQS can deliver a message twice. The worker saves the message ID and updates the counter in the same DynamoDB transaction, so a duplicate has no effect.
- **The redirect comes first.** If SQS is unavailable, the visitor is still redirected and the error is logged. I prefer to lose a click than to break a link.
- **302 and `no-store`.** Browsers cache a 301, and the next clicks would not be counted.
- **Exact versions.** Terraform providers, Python packages and LocalStack are pinned. The AWS provider stays on 6.57 because, from 6.58, it waits for an API Gateway status that the LocalStack version I tested (4.14) does not return.

The choice of each service is explained in [docs/decisions.md](docs/decisions.md).

## License

I share this project under the [MIT License](LICENSE): anyone can use, change and redistribute it, as long as my copyright notice stays in the copies.
