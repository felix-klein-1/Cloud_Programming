# Automatische Bildverarbeitung in der Cloud (AWS, Terraform)

Umsetzung zum Portfolio Cloud Programming (DLBSEPCP01_D), Aufgabe 2.
Angemeldete Nutzer laden JPEG/PNG hoch, eine Lambda-Funktion erzeugt eine Vorschau (320 px) und eine Webversion (1.600 px).

## Aufbau

| Ordner | Inhalt |
|---|---|
| `infra/bootstrap` | S3-Bucket für den Terraform-Zustand |
| `infra/app` | Gesamte Anwendung: S3, SQS, DynamoDB, Cognito, API Gateway, Lambda, CloudFront, CloudWatch, Budget |
| `src/api` | Auftrags-API (Python) |
| `src/worker` | Bildverarbeitung (Python, Pillow) |
| `web` | Weboberfläche (HTML, JavaScript) |
| `build.sh` | Baut das Worker-Paket mit Pillow |

## Bereitstellung

```bash
cd infra/bootstrap
terraform init
terraform apply -var="state_bucket_name=<eindeutiger-name>"

cd ../..
./build.sh

cd infra/app
cp terraform.tfvars.example terraform.tfvars
terraform init -backend-config="bucket=<eindeutiger-name>"
terraform plan -out=app.tfplan
terraform apply app.tfplan
```

Testnutzer anlegen (nur als Admin im eigenen AWS-Konto möglich):

```bash
aws cognito-idp admin-create-user --user-pool-id <user_pool_id> --username test --message-action SUPPRESS
aws cognito-idp admin-set-user-password --user-pool-id <user_pool_id> --username test --password '<Passwort>' --permanent
```

Danach `web_url` aus den Terraform-Outputs im Browser öffnen.

## Rückbau

```bash
cd infra/app && terraform destroy
```
