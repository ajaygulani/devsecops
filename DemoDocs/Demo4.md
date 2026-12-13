# Demo 4: Kubernetes Deployment with Minikube

This demo walks through deploying our microservices to Kubernetes using Minikube, with 2 replicas of each service.

## Prerequisites

- Docker Desktop installed and running
- Minikube installed (`brew install minikube` on macOS)
- kubectl installed (`brew install kubectl` on macOS)
- Completed Demo 3 (images pushed to Docker Hub)
- Terminal/Command line access

## Overview

We'll deploy three microservices to Kubernetes:
1. **Search Service** - 2 replicas (ajaygulani/search-service:v1.0)
2. **Cart Service** - 2 replicas (ajaygulani/cart-service:v1.0)
3. **Frontend** - 2 replicas (ajaygulani/frontend:v1.0)

Each service will have:
- Deployment with 2 replicas
- Service for load balancing
- Health checks (liveness and readiness probes)

---

## Step 1: Start Minikube Cluster

### Start Minikube

```bash
minikube start --driver=docker --cpus=4 --memory=4096
```

**Expected Output:**
```
😄  minikube v1.32.0 on Darwin 14.0
✨  Using the docker driver based on user configuration
👍  Starting control plane node minikube in cluster minikube
🚜  Pulling base image ...
🔥  Creating docker container (CPUs=4, Memory=4096MB) ...
🐳  Preparing Kubernetes v1.28.3 on Docker 24.0.7 ...
🔗  Configuring bridge CNI (Container Networking Interface) ...
🔎  Verifying Kubernetes components...
🌟  Enabled addons: storage-provisioner, default-storageclass
🏄  Done! kubectl is now configured to use "minikube" cluster
```

### Verify Cluster is Running

```bash
kubectl cluster-info
```

**Expected Output:**
```
Kubernetes control plane is running at https://127.0.0.1:52000
CoreDNS is running at https://127.0.0.1:52000/api/v1/namespaces/kube-system/services/kube-dns:dns/proxy
```

### Check Nodes

```bash
kubectl get nodes
```

**Expected Output:**
```
NAME       STATUS   ROLES           AGE   VERSION
minikube   Ready    control-plane   1m    v1.28.3
```

---

## Step 2: Create Kubernetes Deployment Files

### Create search-service-deployment.yaml

```bash
apiVersion: apps/v1
kind: Deployment
metadata:
  name: search-service
  labels:
    app: search-service
spec:
  replicas: 2
  selector:
    matchLabels:
      app: search-service
  template:
    metadata:
      labels:
        app: search-service
    spec:
      containers:
      - name: search-service
        image: ajaygulani/search-service:v1.0
        ports:
        - containerPort: 5001
          name: http
        env:
        - name: PORT
          value: "5001"
        - name: FLASK_DEBUG
          value: "0"
        resources:
          requests:
            memory: "128Mi"
            cpu: "100m"
          limits:
            memory: "256Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 5001
          initialDelaySeconds: 10
          periodSeconds: 10
          timeoutSeconds: 3
          failureThreshold: 3
        readinessProbe:
          httpGet:
            path: /health
            port: 5001
          initialDelaySeconds: 5
          periodSeconds: 5
          timeoutSeconds: 3
          failureThreshold: 3
---
apiVersion: v1
kind: Service
metadata:
  name: search-service
  labels:
    app: search-service
spec:
  type: ClusterIP
  selector:
    app: search-service
  ports:
  - protocol: TCP
    port: 5001
    targetPort: 5001
    name: http
```

### Create cart-service-deployment.yaml

```bash
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cart-service
  labels:
    app: cart-service
spec:
  replicas: 2
  selector:
    matchLabels:
      app: cart-service
  template:
    metadata:
      labels:
        app: cart-service
    spec:
      containers:
      - name: cart-service
        image: ajaygulani/cart-service:v1.0
        ports:
        - containerPort: 5002
          name: http
        env:
        - name: PORT
          value: "5002"
        - name: FLASK_DEBUG
          value: "0"
        - name: SEARCH_SERVICE_URL
          value: "http://search-service:5001"
        resources:
          requests:
            memory: "128Mi"
            cpu: "100m"
          limits:
            memory: "256Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 5002
          initialDelaySeconds: 10
          periodSeconds: 10
          timeoutSeconds: 3
          failureThreshold: 3
        readinessProbe:
          httpGet:
            path: /health
            port: 5002
          initialDelaySeconds: 5
          periodSeconds: 5
          timeoutSeconds: 3
          failureThreshold: 3
---
apiVersion: v1
kind: Service
metadata:
  name: cart-service
  labels:
    app: cart-service
spec:
  type: ClusterIP
  selector:
    app: cart-service
  ports:
  - protocol: TCP
    port: 5002
    targetPort: 5002
    name: http
```

### Create frontend-deployment.yaml

```bash
apiVersion: apps/v1
kind: Deployment
metadata:
  name: frontend
  labels:
    app: frontend
spec:
  replicas: 2
  selector:
    matchLabels:
      app: frontend
  template:
    metadata:
      labels:
        app: frontend
    spec:
      containers:
      - name: frontend
        image: ajaygulani/frontend:v1.0
        ports:
        - containerPort: 80
          name: http
        resources:
          requests:
            memory: "64Mi"
            cpu: "50m"
          limits:
            memory: "128Mi"
            cpu: "200m"
        livenessProbe:
          httpGet:
            path: /
            port: 80
          initialDelaySeconds: 10
          periodSeconds: 10
          timeoutSeconds: 3
          failureThreshold: 3
        readinessProbe:
          httpGet:
            path: /
            port: 80
          initialDelaySeconds: 5
          periodSeconds: 5
          timeoutSeconds: 3
          failureThreshold: 3
---
apiVersion: v1
kind: Service
metadata:
  name: frontend
  labels:
    app: frontend
spec:
  type: LoadBalancer
  selector:
    app: frontend
  ports:
  - protocol: TCP
    port: 80
    targetPort: 80
    name: http
```

### Verify Files Were Created

```bash
ls -la *.yaml
```

**Expected Output:**
```
-rw-r--r--  1 user  staff  1234 Dec 13 14:00 cart-service-deployment.yaml
-rw-r--r--  1 user  staff  1123 Dec 13 14:00 frontend-deployment.yaml
-rw-r--r--  1 user  staff  1198 Dec 13 14:00 search-service-deployment.yaml
```

---

## Step 3: Deploy Services to Kubernetes

### Deploy Search Service

```bash
kubectl apply -f search-service-deployment.yaml
```

**Expected Output:**
```
deployment.apps/search-service created
service/search-service created
```

### Deploy Cart Service

```bash
kubectl apply -f cart-service-deployment.yaml
```

**Expected Output:**
```
deployment.apps/cart-service created
service/cart-service created
```

### Deploy Frontend

```bash
kubectl apply -f frontend-deployment.yaml
```

**Expected Output:**
```
deployment.apps/frontend created
service/frontend created
```

---

## Step 4: Verify Deployments

### Check All Resources

```bash
kubectl get all
```

**Expected Output:**
```
NAME                                  READY   STATUS    RESTARTS   AGE
pod/cart-service-7d8f9b5c6d-abc12     1/1     Running   0          30s
pod/cart-service-7d8f9b5c6d-def34     1/1     Running   0          30s
pod/frontend-6b8d9c7f5e-ghi56         1/1     Running   0          25s
pod/frontend-6b8d9c7f5e-jkl78         1/1     Running   0          25s
pod/search-service-5c7d8e9f6a-mno90   1/1     Running   0          35s
pod/search-service-5c7d8e9f6a-pqr12   1/1     Running   0          35s

NAME                     TYPE           CLUSTER-IP       EXTERNAL-IP   PORT(S)        AGE
service/cart-service     ClusterIP      10.96.123.45     <none>        5002/TCP       30s
service/frontend         LoadBalancer   10.96.234.56     <pending>     80:30080/TCP   25s
service/kubernetes       ClusterIP      10.96.0.1        <none>        443/TCP        5m
service/search-service   ClusterIP      10.96.345.67     <none>        5001/TCP       35s

NAME                             READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/cart-service     2/2     2            2           30s
deployment.apps/frontend         2/2     2            2           25s
deployment.apps/search-service   2/2     2            2           35s

NAME                                        DESIRED   CURRENT   READY   AGE
replicaset.apps/cart-service-7d8f9b5c6d     2         2         2       30s
replicaset.apps/frontend-6b8d9c7f5e         2         2         2       25s
replicaset.apps/search-service-5c7d8e9f6a   2         2         2       35s
```

### Check Deployments

```bash
kubectl get deployments
```

**Expected Output:**
```
NAME             READY   UP-TO-DATE   AVAILABLE   AGE
cart-service     2/2     2            2           1m
frontend         2/2     2            2           1m
search-service   2/2     2            2           1m
```

### Check Pods

```bash
kubectl get pods
```

**Expected Output:**
```
NAME                              READY   STATUS    RESTARTS   AGE
cart-service-7d8f9b5c6d-abc12     1/1     Running   0          1m
cart-service-7d8f9b5c6d-def34     1/1     Running   0          1m
frontend-6b8d9c7f5e-ghi56         1/1     Running   0          1m
frontend-6b8d9c7f5e-jkl78         1/1     Running   0          1m
search-service-5c7d8e9f6a-mno90   1/1     Running   0          1m
search-service-5c7d8e9f6a-pqr12   1/1     Running   0          1m
```

### Check Services

```bash
kubectl get services
```

**Expected Output:**
```
NAME             TYPE           CLUSTER-IP     EXTERNAL-IP   PORT(S)        AGE
cart-service     ClusterIP      10.96.123.45   <none>        5002/TCP       1m
frontend         LoadBalancer   10.96.234.56   <pending>     80:30080/TCP   1m
kubernetes       ClusterIP      10.96.0.1      <none>        443/TCP        5m
search-service   ClusterIP      10.96.345.67   <none>        5001/TCP       1m
```

---

## Step 5: Create Health Check Monitoring

### Create healthcheck-pod.yaml

This pod will continuously check the health of all services:

```bash
apiVersion: v1
kind: Pod
metadata:
  name: healthcheck
  labels:
    app: healthcheck
spec:
  containers:
  - name: healthcheck
    image: curlimages/curl:latest
    command:
    - /bin/sh
    - -c
    - |
      while true; do
        echo "============================================"
        echo "Health Check - $(date)"
        echo "============================================"
        
        echo "\n[Search Service Health]"
        curl -s http://search-service:5001/health || echo "FAILED"
        
        echo "\n\n[Cart Service Health]"
        curl -s http://cart-service:5002/health || echo "FAILED"
        
        echo "\n\n[Frontend Health]"
        curl -s -o /dev/null -w "HTTP Status: %{http_code}\n" http://frontend:80 || echo "FAILED"
        
        echo "\n============================================\n"
        sleep 30
      done
    resources:
      requests:
        memory: "32Mi"
        cpu: "50m"
      limits:
        memory: "64Mi"
        cpu: "100m"
  restartPolicy: Always
```

### Deploy Health Check Pod

```bash
kubectl apply -f healthcheck-pod.yaml
```

**Expected Output:**
```
pod/healthcheck created
```

### View Health Check Logs

```bash
kubectl logs -f healthcheck
```

**Expected Output:**
```
============================================
Health Check - Fri Dec 13 14:00:00 UTC 2024
============================================

[Search Service Health]
{"service":"search-service","status":"ok"}

[Cart Service Health]
{"service":"cart-service","status":"ok"}

[Frontend Health]
HTTP Status: 200

============================================
```

**Press Ctrl+C to exit the logs**

---

## Step 6: Expose Frontend and Test Application

With the updated frontend using nginx proxy, you only need to expose the frontend - it will handle proxying requests to the backend services internally.

### Port Forward Frontend

```bash
kubectl port-forward service/frontend 8080:80
```

Keep this terminal open during testing.

### Access the Frontend

Open your browser and navigate to:
```
http://localhost:8080
```

The frontend will now communicate with backend services through nginx proxy:
- Browser requests `/api/search/products` 
- Nginx forwards to `http://search-service:5001/api/products`
- Kubernetes DNS resolves `search-service` to the backend pods
- Response flows back through nginx to the browser

### Test the Application in Browser

1. Navigate to http://localhost:8080
2. You should see the product listing page
3. Try searching for products (e.g., "laptop")
4. Filter by category
5. Add items to your cart
6. Click the cart icon to view your cart
7. Update quantities or remove items

**Note:** With the nginx proxy configuration, you no longer need to port-forward the backend services separately. The frontend container handles all backend communication internally within the Kubernetes cluster.

### Test Backend Services from Command Line

```bash
# Test from inside the cluster using a temporary pod
kubectl run curl-test --image=curlimages/curl:latest --rm -it --restart=Never -- \
  curl -s http://search-service:5001/api/products
```

**Expected Output:**
```
[{"id":1,"name":"Laptop","price":999.99,...}]
pod "curl-test" deleted
```

### Test Cart Service from Command Line

```bash
# Test from inside the cluster
kubectl run curl-test --image=curlimages/curl:latest --rm -it --restart=Never -- \
  curl -s http://cart-service:5002/health
```
kubectl run curl-test --image=curlimages/curl:latest --rm -it --restart=Never -- \
  curl -s http://cart-service:5002/health
```

**Expected Output:**
```
{"service":"cart-service","status":"ok"}
pod "curl-test" deleted
```

### Check Pod Logs

```bash
# Search service logs
kubectl logs -l app=search-service --tail=50

# Cart service logs
kubectl logs -l app=cart-service --tail=50

# Frontend logs
kubectl logs -l app=frontend --tail=50
```

### Follow Logs in Real-Time

```bash
# Follow search service logs
kubectl logs -l app=search-service -f

# Press Ctrl+C to exit
```

---

## Step 7: Monitor Health Checks

### Check Pod Health Status

```bash
kubectl get pods -o wide
```

### Describe a Pod to See Health Check Details

```bash
# Get a pod name
kubectl get pods -l app=search-service

# Describe it (replace with actual pod name)
kubectl describe pod search-service-5c7d8e9f6a-mno90
```

**Look for the Liveness and Readiness sections in the output:**
```
Liveness:   http-get http://:5001/health delay=10s timeout=3s period=10s #success=1 #failure=3
Readiness:  http-get http://:5001/health delay=5s timeout=3s period=5s #success=1 #failure=3
```

### View Events

```bash
kubectl get events --sort-by=.metadata.creationTimestamp
```

---

## Step 8: Scale Deployments (Optional)

### Scale Up

```bash
# Scale search service to 3 replicas
kubectl scale deployment search-service --replicas=3

# Scale cart service to 4 replicas
kubectl scale deployment cart-service --replicas=4

# Scale frontend to 3 replicas
kubectl scale deployment frontend --replicas=3
```

### Verify Scaling

```bash
kubectl get deployments
kubectl get pods
```

### Scale Back to 2

```bash
kubectl scale deployment search-service --replicas=2
kubectl scale deployment cart-service --replicas=2
kubectl scale deployment frontend --replicas=2
```

---

## Step 9: View Kubernetes Dashboard (Optional)

### Enable Dashboard

```bash
minikube dashboard
```

This will open the Kubernetes dashboard in your browser where you can:
- View all resources visually
- Monitor pod health and logs
- See resource usage
- Manage deployments

---

## Step 10: Clean Up Environment

### Stop Port Forwarding

If you have port-forwarding running, stop it by pressing **Ctrl+C** in the terminal window where `kubectl port-forward service/frontend` is running.

### Delete All Deployments and Services

```bash
kubectl delete -f search-service-deployment.yaml
kubectl delete -f cart-service-deployment.yaml
kubectl delete -f frontend-deployment.yaml
kubectl delete -f healthcheck-pod.yaml
```

**Expected Output:**
```
deployment.apps "search-service" deleted
service "search-service" deleted
deployment.apps "cart-service" deleted
service "cart-service" deleted
deployment.apps "frontend" deleted
service "frontend" deleted
pod "healthcheck" deleted
```

### Verify All Resources Are Deleted

```bash
kubectl get all
```

**Expected Output:**
```
NAME                 TYPE        CLUSTER-IP   EXTERNAL-IP   PORT(S)   AGE
service/kubernetes   ClusterIP   10.96.0.1    <none>        443/TCP   10m
```

### Stop Minikube Cluster

```bash
minikube stop
```

**Expected Output:**
```
✋  Stopping node "minikube"  ...
🛑  Powering off "minikube" via SSH ...
🛑  1 node stopped.
```

### Delete Minikube Cluster

```bash
minikube delete
```

**Expected Output:**
```
🔥  Deleting "minikube" in docker ...
🔥  Deleting container "minikube" ...
🔥  Removing /Users/username/.minikube/machines/minikube ...
💀  Removed all traces of the "minikube" cluster.
```

### Delete YAML Files

```bash
rm -f search-service-deployment.yaml
rm -f cart-service-deployment.yaml
rm -f frontend-deployment.yaml
rm -f healthcheck-pod.yaml
```

### Verify Cleanup

```bash
# Check minikube status
minikube status

# Check if YAML files are deleted
ls -la *.yaml
```

**Expected Output:**
```
minikube status:
❌  Profile "minikube" not found

ls: *.yaml: No such file or directory
```

---

## Troubleshooting

### Frontend Can't Load Products

**Symptom:** "Failed to load products. Please check that the search service is running."

**Solution 1: Verify nginx proxy configuration**
```bash
# Check nginx config in frontend pod
kubectl get pods -l app=frontend
kubectl exec -it <frontend-pod-name> -- cat /etc/nginx/conf.d/default.conf

# Should show proxy_pass directives for /api/search/ and /api/cart/
```

**Solution 2: Verify backend services are running**
```bash
kubectl get pods
kubectl get services

# All pods should show Running and 2/2 ready
```

**Solution 3: Check backend service health**
```bash
# Test from inside the cluster
kubectl run curl-test --image=curlimages/curl:latest --rm -it --restart=Never -- \
  curl -s http://search-service:5001/health

kubectl run curl-test --image=curlimages/curl:latest --rm -it --restart=Never -- \
  curl -s http://cart-service:5002/health
```

**Solution 4: Check frontend nginx logs**
```bash
kubectl logs -l app=frontend

# Look for proxy errors or connection refused messages
```

**Solution 5: Verify DNS resolution**
```bash
# Check if service names resolve inside the cluster
kubectl run dns-test --image=busybox:1.28 --rm -it --restart=Never -- nslookup search-service
kubectl run dns-test --image=busybox:1.28 --rm -it --restart=Never -- nslookup cart-service
```

### Browser Shows CORS Errors

**Cause:** The frontend is not using the nginx proxy correctly.

**Check browser console** (F12 → Console tab) for errors like:
```
Access to fetch at 'http://localhost:5001/api/products' from origin 'http://localhost:8080' has been blocked by CORS policy
```

This means config.js is still using direct localhost URLs instead of relative URLs.

**Solution:** Rebuild the frontend image with the updated config.js and nginx.conf files.

### Nginx 502 Bad Gateway

**Cause:** Nginx can't reach the backend services.

**Solution:**
```bash
# Verify service names and ports match nginx.conf
kubectl get services

# Check if backend pods are ready
kubectl get pods

# Check backend logs for errors
kubectl logs -l app=search-service
kubectl logs -l app=cart-service
```

### Pods Not Starting

```bash
# Check pod status
kubectl get pods

# Describe pod to see errors
kubectl describe pod <pod-name>

# Check pod logs
kubectl logs <pod-name>
```

### Image Pull Errors

```bash
# Check if images exist on Docker Hub
docker pull ajaygulani/search-service:v1.0
docker pull ajaygulani/cart-service:v1.0
docker pull ajaygulani/frontend:v1.0

# Update deployment with correct image name
kubectl set image deployment/search-service search-service=ajaygulani/search-service:v1.0
```

### Service Not Accessible

```bash
# Check service endpoints
kubectl get endpoints

# Port forward to test directly
kubectl port-forward service/search-service 5001:5001

# Then test: curl http://localhost:5001/health
```

### Health Checks Failing

```bash
# Check if the health endpoint works
kubectl exec -it <pod-name> -- wget -O- http://localhost:5001/health

# Adjust health check timing in deployment
# Increase initialDelaySeconds or timeoutSeconds
```

### Minikube Not Starting

```bash
# Delete and recreate
minikube delete
minikube start --driver=docker

# Check Docker is running
docker ps

# Check available resources
docker system df
```

---

## Quick Reference Commands

```bash
# Start Minikube
minikube start --driver=docker --cpus=4 --memory=4096

# Create YAML files (copy-paste from above)
cat > search-service-deployment.yaml << 'EOF' ... EOF
cat > cart-service-deployment.yaml << 'EOF' ... EOF
cat > frontend-deployment.yaml << 'EOF' ... EOF
cat > healthcheck-pod.yaml << 'EOF' ... EOF

# Deploy all services
kubectl apply -f search-service-deployment.yaml
kubectl apply -f cart-service-deployment.yaml
kubectl apply -f frontend-deployment.yaml
kubectl apply -f healthcheck-pod.yaml

# View all resources
kubectl get all

# Port forward frontend only (nginx handles backend proxying)
kubectl port-forward service/frontend 8080:80

# Access frontend in browser
# Open http://localhost:8080

# View health check logs
kubectl logs -f healthcheck

# Clean up
kubectl delete -f search-service-deployment.yaml
kubectl delete -f cart-service-deployment.yaml
kubectl delete -f frontend-deployment.yaml
kubectl delete -f healthcheck-pod.yaml

# Stop and delete Minikube
minikube stop
minikube delete

# Remove YAML files
rm -f *.yaml
```

---

## Key Takeaways

1. **Kubernetes Deployments** - Manage multiple replicas of containers
2. **Services** - Provide stable networking and load balancing
3. **Health Checks** - Liveness and readiness probes ensure reliability
4. **Minikube** - Local Kubernetes cluster for development and testing
5. **Declarative Configuration** - YAML files define desired state
6. **High Availability** - 2 replicas per service for redundancy
7. **Service Discovery** - Pods communicate via service names (DNS)
8. **Resource Management** - CPU and memory limits prevent resource exhaustion

---

## Next Steps

- **Demo 5:** Deploy to AWS EKS (Elastic Kubernetes Service)
- **Demo 6:** Add Horizontal Pod Autoscaling (HPA)
- **Demo 7:** Implement Ingress for external access
- **Demo 8:** Add persistent storage with PersistentVolumes
- **Demo 9:** Implement ConfigMaps and Secrets
- **Demo 10:** Set up monitoring with Prometheus and Grafana
