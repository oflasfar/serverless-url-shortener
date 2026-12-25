# Decisions

## Why serverless

A URL shortener gets short and irregular traffic, and each request does very little work. With Lambda and API Gateway I do not manage servers, and nothing runs when nobody uses the service.

**Trade-offs**: the first request after a quiet period is slower (cold start). With constant, heavy traffic, containers would probably be cheaper.

**Alternative**: a container on ECS Fargate. It would need a load balancer and at least one running task, so there is a fixed cost even without visitors.

## Why DynamoDB

The application always reads a link by its code. There are no joins and no searches, so a key-value table is enough. DynamoDB also gives me:

- conditional writes, so a new link can never overwrite an existing one
- atomic counters, so two simultaneous clicks are both counted
- on-demand billing, which matches the serverless model
- access through IAM, without a VPC, a password or a connection pool

**Trade-offs**: questions such as "which links were the most clicked this week?" would need an index or another data store. A single very popular link would also be limited by the write rate of one item, about 1,000 per second, and half of that with transactions.

**Alternative**: PostgreSQL on RDS. It is better for reports, but it has a fixed cost and handles many short Lambda connections less easily.

## Why SQS

The visitor only needs the redirect. Counting the click can wait, so the `redirect` function sends a message and answers immediately.

- A slow or failing counter update does not affect visitors.
- Messages wait in the queue during a traffic peak, and the worker reads them in batches.
- A message that fails three times goes to a dead-letter queue, where I can inspect it.

**Trade-offs**: statistics are a few seconds late. SQS can also deliver a message twice, so the worker has to recognise duplicates. This is the reason for the `click-events` table.

**Alternative**: updating the counter directly in `redirect`. It is simpler and fine for low traffic, but each visitor would wait for the write.

## Why LocalStack

I wanted to run `terraform apply` for real, as often as needed and in every pull request, without a cloud bill or AWS credentials in CI. LocalStack exposes the AWS APIs locally, so the same Terraform code and the same `boto3` code can be used.

**Trade-offs**: it is an emulator. The Hobby plan does not enforce IAM policies, and performance and limits differ from AWS. A successful run on LocalStack is a strong check, but it does not replace a test on a real account.

**Alternatives**: moto, which I use for unit tests, but which does not run the deployed stack. A real AWS account is the most faithful option, but it needs credentials in CI and careful cleanup.
