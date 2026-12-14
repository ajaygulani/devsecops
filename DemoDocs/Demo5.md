# Demo 5: Deploying Kubernetes Resources on Minikube using Terraform

This guide walks you through deploying the microservices application to a local Minikube cluster using Terraform instead of kubectl with YAML files.

## Prerequisites

Before starting, ensure you have the following installed:
- Minikube
- Terraform (version 1.0 or higher)
- kubectl (for verification)
- Docker (for Minikube driver)

## Architecture Overview

The Terraform configuration will create:
- **Search Service**: 2 replicas, internal ClusterIP service on port 5001
- **Cart Service**: 2 replicas, internal ClusterIP service on port 5002
- **Frontend**: 2 replicas, LoadBalancer service on port 80
- **Health Check Pod**: Single pod for monitoring service health

## Step-by-Step Instructions

### Step 1: Start Minikube

```bash
minikube start --driver=docker --cpus=4 --memory=4096
```

Verify Minikube is running:
```bash
minikube status
```

### Step 2: Create Terraform Configuration Files

Create a new directory for your Terraform configuration:
```bash
mkdir terraform-k8s-deployment
cd terraform-k8s-deployment
```

---

### File 1: `providers.tf`

Create this file to configure the Kubernetes provider:

```hcl
terraform {
  required_version = ">= 1.0"
  
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.23"
    }
  }
}

provider "kubernetes" {
  config_path    = "~/.kube/config"
  config_context = "minikube"
}
```

---

### File 2: `search-service.tf`

Create this file for the Search Service deployment and service:

```hcl
# Search Service Deployment
resource "kubernetes_deployment" "search_service" {
  metadata {
    name = "search-service"
    labels = {
      app = "search-service"
    }
  }

  spec {
    replicas = 2

    selector {
      match_labels = {
        app = "search-service"
      }
    }

    template {
      metadata {
        labels = {
          app = "search-service"
        }
      }

      spec {
        container {
          name  = "search-service"
          image = "ajaygulani/search-service:v1.0"

          port {
            container_port = 5001
            name          = "http"
          }

          env {
            name  = "PORT"
            value = "5001"
          }

          env {
            name  = "FLASK_DEBUG"
            value = "0"
          }

          resources {
            requests = {
              memory = "128Mi"
              cpu    = "100m"
            }
            limits = {
              memory = "256Mi"
              cpu    = "500m"
            }
          }

          liveness_probe {
            http_get {
              path = "/health"
              port = 5001
            }
            initial_delay_seconds = 10
            period_seconds        = 10
            timeout_seconds       = 3
            failure_threshold     = 3
          }

          readiness_probe {
            http_get {
              path = "/health"
              port = 5001
            }
            initial_delay_seconds = 5
            period_seconds        = 5
            timeout_seconds       = 3
            failure_threshold     = 3
          }
        }
      }
    }
  }
}

# Search Service Service
resource "kubernetes_service" "search_service" {
  metadata {
    name = "search-service"
    labels = {
      app = "search-service"
    }
  }

  spec {
    type = "ClusterIP"

    selector = {
      app = "search-service"
    }

    port {
      protocol    = "TCP"
      port        = 5001
      target_port = 5001
      name        = "http"
    }
  }
}
```

---

### File 3: `cart-service.tf`

Create this file for the Cart Service deployment and service:

```hcl
# Cart Service Deployment
resource "kubernetes_deployment" "cart_service" {
  metadata {
    name = "cart-service"
    labels = {
      app = "cart-service"
    }
  }

  spec {
    replicas = 2

    selector {
      match_labels = {
        app = "cart-service"
      }
    }

    template {
      metadata {
        labels = {
          app = "cart-service"
        }
      }

      spec {
        container {
          name  = "cart-service"
          image = "ajaygulani/cart-service:v1.0"

          port {
            container_port = 5002
            name          = "http"
          }

          env {
            name  = "PORT"
            value = "5002"
          }

          env {
            name  = "FLASK_DEBUG"
            value = "0"
          }

          env {
            name  = "SEARCH_SERVICE_URL"
            value = "http://search-service:5001"
          }

          resources {
            requests = {
              memory = "128Mi"
              cpu    = "100m"
            }
            limits = {
              memory = "256Mi"
              cpu    = "500m"
            }
          }

          liveness_probe {
            http_get {
              path = "/health"
              port = 5002
            }
            initial_delay_seconds = 10
            period_seconds        = 10
            timeout_seconds       = 3
            failure_threshold     = 3
          }

          readiness_probe {
            http_get {
              path = "/health"
              port = 5002
            }
            initial_delay_seconds = 5
            period_seconds        = 5
            timeout_seconds       = 3
            failure_threshold     = 3
          }
        }
      }
    }
  }
}

# Cart Service Service
resource "kubernetes_service" "cart_service" {
  metadata {
    name = "cart-service"
    labels = {
      app = "cart-service"
    }
  }

  spec {
    type = "ClusterIP"

    selector = {
      app = "cart-service"
    }

    port {
      protocol    = "TCP"
      port        = 5002
      target_port = 5002
      name        = "http"
    }
  }
}
```

---

### File 4: `frontend.tf`

Create this file for the Frontend deployment and service:

```hcl
# Frontend Deployment
resource "kubernetes_deployment" "frontend" {
  metadata {
    name = "frontend"
    labels = {
      app = "frontend"
    }
  }

  spec {
    replicas = 2

    selector {
      match_labels = {
        app = "frontend"
      }
    }

    template {
      metadata {
        labels = {
          app = "frontend"
        }
      }

      spec {
        container {
          name  = "frontend"
          image = "ajaygulani/frontend:v1.0"

          port {
            container_port = 80
            name          = "http"
          }

          resources {
            requests = {
              memory = "64Mi"
              cpu    = "50m"
            }
            limits = {
              memory = "128Mi"
              cpu    = "200m"
            }
          }

          liveness_probe {
            http_get {
              path = "/"
              port = 80
            }
            initial_delay_seconds = 10
            period_seconds        = 10
            timeout_seconds       = 3
            failure_threshold     = 3
          }

          readiness_probe {
            http_get {
              path = "/"
              port = 80
            }
            initial_delay_seconds = 5
            period_seconds        = 5
            timeout_seconds       = 3
            failure_threshold     = 3
          }
        }
      }
    }
  }
}

# Frontend Service
resource "kubernetes_service" "frontend" {
  metadata {
    name = "frontend"
    labels = {
      app = "frontend"
    }
  }

  spec {
    type = "LoadBalancer"

    selector = {
      app = "frontend"
    }

    port {
      protocol    = "TCP"
      port        = 80
      target_port = 80
      name        = "http"
    }
  }
}
```

---

### File 5: `healthcheck.tf`

Create this file for the health check pod:

```hcl
# Health Check Pod
resource "kubernetes_pod" "healthcheck" {
  metadata {
    name = "healthcheck"
    labels = {
      app = "healthcheck"
    }
  }

  spec {
    container {
      name  = "healthcheck"
      image = "curlimages/curl:latest"

      command = ["/bin/sh", "-c"]
      args = [
        <<-EOT
        while true; do
          echo "============================================"
          echo "Health Check - $(date)"
          echo "============================================"
          
          echo "\n[Search Service Health]"
          curl -s http://search-service:5001/health || echo "FAILED"
          
          echo "\n\n[Cart Service Health]"
          curl -s http://cart-service:5002/health || echo "FAILED"
          
          echo "\n\n[Frontend Health]"
          curl -s -o /dev/null -w "HTTP Status: %%{http_code}\n" http://frontend:80 || echo "FAILED"
          
          echo "\n============================================\n"
          sleep 30
        done
        EOT
      ]

      resources {
        requests = {
          memory = "32Mi"
          cpu    = "50m"
        }
        limits = {
          memory = "64Mi"
          cpu    = "100m"
        }
      }
    }

    restart_policy = "Always"
  }
}
```

---

### File 6: `outputs.tf`

Create this file to output useful information after deployment:

```hcl
output "frontend_service_name" {
  description = "Name of the frontend service"
  value       = kubernetes_service.frontend.metadata[0].name
}

output "search_service_name" {
  description = "Name of the search service"
  value       = kubernetes_service.search_service.metadata[0].name
}

output "cart_service_name" {
  description = "Name of the cart service"
  value       = kubernetes_service.cart_service.metadata[0].name
}

output "minikube_service_command" {
  description = "Command to access the frontend service"
  value       = "minikube service frontend"
}
```

---

## Step 3: Initialize Terraform

Initialize Terraform to download the required providers:

```bash
terraform init
```

Expected output should include:
```
Initializing provider plugins...
- Finding hashicorp/kubernetes versions matching "~> 2.23"...
- Installing hashicorp/kubernetes...
```

---

## Step 4: Validate Configuration

Validate your Terraform configuration for syntax errors:

```bash
terraform validate
```

Expected output:
```
Success! The configuration is valid.
```

---

## Step 5: Plan the Deployment

Preview what Terraform will create:

```bash
terraform plan
```

Review the output to ensure it matches your expectations. You should see:
- 3 Deployments (search-service, cart-service, frontend)
- 3 Services (search-service, cart-service, frontend)
- 1 Pod (healthcheck)

---

## Step 6: Apply the Configuration

Deploy the resources to Minikube:

```bash
terraform apply
```

Type `yes` when prompted to confirm the deployment.

Expected output:
```
Apply complete! Resources: 7 added, 0 changed, 0 destroyed.
```

---

## Step 7: Verify the Deployment

### Check Terraform Outputs

```bash
terraform output
```

### Verify Resources with kubectl

Check all pods are running:
```bash
kubectl get pods
```

Expected output should show all pods with STATUS "Running":
```
NAME                              READY   STATUS    RESTARTS   AGE
cart-service-xxxxxxxxxx-xxxxx     1/1     Running   0          2m
cart-service-xxxxxxxxxx-xxxxx     1/1     Running   0          2m
frontend-xxxxxxxxxx-xxxxx         1/1     Running   0          2m
frontend-xxxxxxxxxx-xxxxx         1/1     Running   0          2m
healthcheck                        1/1     Running   0          2m
search-service-xxxxxxxxxx-xxxxx   1/1     Running   0          2m
search-service-xxxxxxxxxx-xxxxx   1/1     Running   0          2m
```

Check all services:
```bash
kubectl get services
```

Expected output:
```
NAME             TYPE           CLUSTER-IP       EXTERNAL-IP   PORT(S)        AGE
cart-service     ClusterIP      10.xxx.xxx.xxx   <none>        5002/TCP       2m
frontend         LoadBalancer   10.xxx.xxx.xxx   <pending>     80:xxxxx/TCP   2m
search-service   ClusterIP      10.xxx.xxx.xxx   <none>        5001/TCP       2m
```

Check deployments:
```bash
kubectl get deployments
```

---

## Step 8: Access the Frontend Application

Since you're running on Minikube, use the Minikube tunnel or service command:

### Option 1: Minikube Service (Recommended for testing)
```bash
minikube service frontend
```

This will automatically open your browser to the frontend service.

### Option 2: Minikube Tunnel (For LoadBalancer)
In a separate terminal, run:
```bash
minikube tunnel
```

Then get the external IP:
```bash
kubectl get service frontend
```

Access the application at `http://<EXTERNAL-IP>`

---

## Step 9: Monitor Health Checks

View the health check logs:
```bash
kubectl logs healthcheck -f
```

You should see periodic health checks every 30 seconds for all services.

---

## Step 10: Test the Application

### Test Search Service (via kubectl port-forward)
```bash
kubectl port-forward svc/search-service 5001:5001
```

In another terminal:
```bash
curl http://localhost:5001/health
```

### Test Cart Service
```bash
kubectl port-forward svc/cart-service 5002:5002
```

In another terminal:
```bash
curl http://localhost:5002/health
```

---

## Scaling the Deployment

To scale a deployment, modify the `replicas` value in the respective `.tf` file and reapply:

For example, to scale the frontend to 3 replicas, change in `frontend.tf`:
```hcl
spec {
  replicas = 3  # Changed from 2 to 3
```

Then apply:
```bash
terraform apply
```

---

## Clean Up

To destroy all resources when you're done:

```bash
terraform destroy
```

Type `yes` when prompted.

Verify all resources are removed:
```bash
kubectl get all
```

Stop Minikube:
```bash
minikube stop
```

Or delete the entire cluster:
```bash
minikube delete
```

---

## Troubleshooting

### Pods Not Starting

Check pod details:
```bash
kubectl describe pod <pod-name>
```

Check pod logs:
```bash
kubectl logs <pod-name>
```

### Image Pull Errors

If you see `ImagePullBackOff` errors, ensure the Docker images exist:
- `ajaygulani/search-service:v1.0`
- `ajaygulani/cart-service:v1.0`
- `ajaygulani/frontend:v1.0`

### Service Not Accessible

Check if Minikube tunnel is running (for LoadBalancer services):
```bash
minikube tunnel
```

### Terraform State Issues

If you need to reimport resources or reset state:
```bash
terraform state list
terraform state rm <resource>
```

---

## Comparison: Terraform vs YAML

### Advantages of Terraform:
1. **State Management**: Terraform tracks the state of your infrastructure
2. **Modularity**: Easy to reuse components across environments
3. **Dependencies**: Terraform automatically manages resource dependencies
4. **Variables**: Support for input variables and outputs
5. **Plan Before Apply**: Review changes before applying them
6. **Version Control**: Better suited for infrastructure as code practices

### Advantages of YAML:
1. **Simplicity**: More straightforward for simple deployments
2. **Native**: Kubernetes-native format
3. **Community**: More examples and community resources
4. **Declarative**: Clear representation of desired state

---

## Best Practices

1. **Version Control**: Always commit your Terraform files to Git
2. **Remote State**: For team environments, use remote state storage (S3, Terraform Cloud)
3. **Variables**: Use `variables.tf` for configurable values (image tags, replica counts)
4. **Modules**: For larger projects, organize resources into reusable modules
5. **Naming Conventions**: Use consistent naming across all resources
6. **Documentation**: Keep this README updated with any changes

---

## Next Steps

- Add Terraform variables for image tags and replica counts
- Create separate environments (dev, staging, prod)
- Implement ConfigMaps and Secrets management
- Add Ingress resources for better routing
- Integrate with CI/CD pipelines
- Implement Terraform workspaces for environment isolation

---

## References

- [Terraform Kubernetes Provider Documentation](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs)
- [Minikube Documentation](https://minikube.sigs.k8s.io/docs/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
