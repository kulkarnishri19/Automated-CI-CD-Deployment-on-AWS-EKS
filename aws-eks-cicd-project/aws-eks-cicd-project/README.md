# Automated CI/CD Deployment on AWS EKS

A containerized Task Tracker web app deployed to Kubernetes on AWS, with infrastructure
created by Terraform and a GitHub Actions pipeline that tests, builds, and deploys on every push.

## Architecture

```
Developer -> GitHub -> GitHub Actions (test -> build -> push) -> Amazon ECR
                                                  |
                                                  v
                                   kubectl apply -> Amazon EKS (2 pods, HPA)
                                                  |
                                                  v
                                   AWS Load Balancer -> Users
```

## Tech stack

| Area | Tools |
|---|---|
| Cloud | AWS (VPC, EKS, ECR, IAM, ELB) |
| Infrastructure as Code | Terraform |
| Containers | Docker, Docker Compose |
| Orchestration | Kubernetes (Deployment, Service, HPA, probes, rolling updates) |
| CI/CD | GitHub Actions |
| App | Python, Flask, Gunicorn, Pytest |

## Project structure

```
app/                  Flask app, tests, Dockerfile
k8s/                  Kubernetes manifests
terraform/            VPC, EKS cluster, ECR repository
.github/workflows/    CI/CD pipeline
docker-compose.yml    Local run
```

## 1. Run locally

```bash
docker compose up --build
# open http://localhost:5000
cd app && pip install -r requirements.txt && pytest
```

## 2. Create AWS infrastructure

```bash
cd terraform
terraform init
terraform apply
terraform output
```

This takes about 15 minutes.

## 3. Configure the pipeline

In GitHub: Settings -> Secrets and variables -> Actions, add:

- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`

Use an IAM user with permission for ECR and EKS. If you changed the region or names in
Terraform, update the `env` block in `.github/workflows/ci-cd.yml`.

## 4. Deploy

Push to `main`. The pipeline will:

1. Run the tests.
2. Build the Docker image and push it to ECR, tagged with the commit SHA.
3. Update the Kubernetes deployment with the new image (rolling update, zero downtime).
4. Wait for the rollout to finish.

Get the app URL:

```bash
aws eks update-kubeconfig --region ap-south-1 --name task-tracker-eks
kubectl -n task-tracker get svc task-tracker
```

If the pipeline cannot reach the cluster, give the pipeline's IAM user access with an EKS
access entry (EKS console -> Access) or add it to the cluster's access entries in Terraform.

## 5. Clean up (important, to avoid charges)

```bash
kubectl delete -f k8s/
cd terraform && terraform destroy
```

Delete the Kubernetes Service first so the AWS load balancer is removed before the VPC.

## Cost note

EKS control plane (about $0.10/hour), worker nodes, and the NAT gateway are all billed.
Destroy the stack when you are not using it.

## What I learned

- Writing infrastructure as code with Terraform modules
- Containerizing an app and running it with probes, resource limits, and autoscaling
- Building a pipeline that automates test, build, and deploy
- Troubleshooting pods, services, and rollouts with `kubectl`

## Author

Shrinivas Kulkarni | linkedin.com/in/shrinivas-kulkarni-6a745020a
