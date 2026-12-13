# Demo 3: Pushing Docker Images to Docker Hub

This demo walks through tagging Docker images, pushing them to Docker Hub, and cleaning up local copies.

## Prerequisites

- Docker Desktop installed and running
- Completed Demo 2 (Docker images built locally)
- Docker Hub account (username: `ajaygulani`)
- Terminal/Command line access

## Overview

We'll push three microservice images to Docker Hub:
1. **Search Service** - Product catalog and search
2. **Cart Service** - Shopping cart operations
3. **Frontend** - Static web application

---

## Step 1: Login to Docker Hub

### Login via Command Line

```bash
docker login
```

**Prompts:**
```
Username: ajaygulani
Password: [enter your password]
```

**Expected Output:**
```
Login Succeeded
```

### Verify Login

```bash
docker info | grep Username
```

**Expected Output:**
```
Username: ajaygulani
```

---

## Step 2: Tag Images for Docker Hub

Docker Hub requires images to be tagged with your username in the format: `username/image-name:tag`

### Tag Search Service Image

```bash
docker tag search-service:1.0 ajaygulani/search-service:v1.0
```

### Tag Cart Service Image

```bash
docker tag cart-service:1.0 ajaygulani/cart-service:v1.0
```

### Tag Frontend Image

```bash
docker tag frontend:1.0 ajaygulani/frontend:v1.0
```

### Verify Tagged Images

```bash
docker images | grep ajaygulani
```

**Expected Output:**
```

ajaygulani/frontend        v1.0      abc123def456   10 minutes ago   45MB
ajaygulani/cart-service    v1.0      def456ghi789   15 minutes ago   180MB
ajaygulani/search-service  v1.0      ghi789jkl012   20 minutes ago   175MB
```

**Note:** The same image ID appears multiple times because tags are just references to the same image.

---

## Step 3: Push Images to Docker Hub

### Push Search Service Image

```bash
docker push ajaygulani/search-service:v1.0
```

**Expected Output:**
```
The push refers to repository [docker.io/ajaygulani/search-service]
5f70bf18a086: Pushed
e2eb06d8af82: Pushed
...
latest: digest: sha256:abc123... size: 2211
```

### Push Cart Service Image

```bash
docker push ajaygulani/cart-service:v1.0
```

**Expected Output:**
```
The push refers to repository [docker.io/ajaygulani/cart-service]
8d3ac3489996: Pushed
e1c75a5e0bfa: Pushed
...
latest: digest: sha256:def456... size: 2198
```

### Push Frontend Image

```bash
docker push ajaygulani/frontend:v1.0
```

**Expected Output:**
```
The push refers to repository [docker.io/ajaygulani/frontend]
2edcec3590a4: Pushed
e379e8aedd4d: Pushed
...
latest: digest: sha256:ghi789... size: 1987
```

### Monitor Push Progress

If you want to see detailed progress:

```bash
docker push ajaygulani/search-service:latest --progress=plain
```

---

## Step 4: Verify Images on Docker Hub

### Via Web Browser

1. Open your browser and go to: **https://hub.docker.com**
2. Login with username: `ajaygulani`
3. Navigate to **Repositories**
4. You should see three repositories:
   - `ajaygulani/search-service`
   - `ajaygulani/cart-service`
   - `ajaygulani/frontend`

### Via Command Line (Optional)

You can use Docker Hub API to verify (requires authentication token):

```bash
curl -s https://hub.docker.com/v2/repositories/ajaygulani/ | grep -o '"name":"[^"]*"'
```

---

## Step 5: Delete Local Image Copies

Now that images are safely stored on Docker Hub, we can delete local copies to free up disk space.

### Check Current Disk Usage

```bash
docker system df
```

**Expected Output:**
```
TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
Images          9         0         1.2GB     1.2GB (100%)
Containers      0         0         0B        0B
Local Volumes   0         0         0B        0B
Build Cache     45        0         856MB     856MB
```

### Delete Tagged Images

First, remove the Docker Hub tagged images:

```bash
docker rmi ajaygulani/search-service:v1.0
docker rmi ajaygulani/cart-service:v1.0
docker rmi ajaygulani/frontend:v1.0
```

**Expected Output:**
```
Untagged: ajaygulani/search-service:latest
Untagged: ajaygulani/search-service@sha256:abc123...
```

### Delete Original Local Images

Now remove the original local images:

```bash
docker rmi search-service:1.0
docker rmi cart-service:1.0
docker rmi frontend:1.0
```

**Expected Output:**
```
Untagged: search-service:latest
Deleted: sha256:ghi789jkl012...
Deleted: sha256:...
```

### Verify Images Are Deleted

```bash
docker images | grep -E "search-service|cart-service|frontend"
```

**Expected Output:** (no output - all images are deleted)

### Alternative: Delete All Images at Once

If you want to delete all related images in one command:

```bash
docker rmi $(docker images | grep -E "search-service|cart-service|frontend" | awk '{print $3}')
```

Or force delete if containers are using them:

```bash
docker rmi -f $(docker images | grep -E "search-service|cart-service|frontend" | awk '{print $3}')
```

---

## Step 6: Pull and Run from Docker Hub

To verify everything works, pull and run the images from Docker Hub:

### Pull Images from Docker Hub

```bash
docker pull ajaygulani/search-service:1.0
docker pull ajaygulani/cart-service:1.0
docker pull ajaygulani/frontend:1.0
```

### Run Containers from Docker Hub Images

```bash
# Create network
docker network create microservices-network

# Run search service
docker run -d \
  --name search-service \
  --network microservices-network \
  -p 5001:5001 \
  ajaygulani/search-service:latest

# Run cart service
docker run -d \
  --name cart-service \
  --network microservices-network \
  -p 5002:5002 \
  -e SEARCH_SERVICE_URL=http://search-service:5001 \
  ajaygulani/cart-service:latest

# Run frontend
docker run -d \
  --name frontend \
  --network microservices-network \
  -p 8080:80 \
  ajaygulani/frontend:latest
```

### Test the Application

```bash
# Test search service
curl http://localhost:5001/health

# Test cart service
curl http://localhost:5002/health

# Open browser
open http://localhost:8080
```

### Clean Up Test Containers

```bash
docker stop search-service cart-service frontend
docker rm search-service cart-service frontend
docker network rm microservices-network
```

---

## Step 7: Clean Up Everything (Optional)

### Remove All Downloaded Images

```bash
docker rmi ajaygulani/search-service:1.0
docker rmi ajaygulani/cart-service:1.0
docker rmi ajaygulani/frontend:1.0
```

### Prune Unused Resources

```bash
# Remove all unused images
docker image prune -a

# Remove all unused containers, networks, and images
docker system prune -a

# Remove everything including volumes
docker system prune -a --volumes
```

### Check Disk Space Freed

```bash
docker system df
```

---

## Managing Image Versions

### Best Practices for Tagging

```bash
# Always use semantic versioning
docker tag search-service:latest ajaygulani/search-service:1.0.0
docker tag search-service:latest ajaygulani/search-service:1.0
docker tag search-service:latest ajaygulani/search-service:1
docker tag search-service:latest ajaygulani/search-service:latest

# Push all tags
docker push ajaygulani/search-service:1.0.0
docker push ajaygulani/search-service:1.0
docker push ajaygulani/search-service:1
docker push ajaygulani/search-service:latest
```

### Update an Existing Image

```bash
# Rebuild the image
docker build -t search-service:latest microservices/search-service

# Tag with new version
docker tag search-service:latest ajaygulani/search-service:v1.1
docker tag search-service:latest ajaygulani/search-service:latest

# Push updates
docker push ajaygulani/search-service:v1.1
docker push ajaygulani/search-service:latest
```

### Delete Image from Docker Hub

You cannot delete images via Docker CLI. You must:
1. Go to https://hub.docker.com
2. Login with username: `ajaygulani`
3. Navigate to the repository
4. Go to **Tags** tab
5. Select the tag and click **Delete**

---

## Troubleshooting

### Authentication Failed

```bash
# Logout and login again
docker logout
docker login
```

### Push Denied / Forbidden

Verify the repository name matches your username:
```bash
# Wrong (will fail)
docker push search-service:latest

# Correct
docker push ajaygulani/search-service:latest
```

### Image Size Too Large

Optimize your Dockerfile:
```bash
# Use multi-stage builds
# Use alpine base images
# Remove unnecessary files
# Combine RUN commands
```

### Slow Push Speed

```bash
# Check your internet connection
# Try pushing during off-peak hours
# Compress layers by squashing the image
docker build --squash -t search-service:latest .
```

### Unable to Delete Image (Image in Use)

```bash
# Check if any containers are using the image
docker ps -a --filter ancestor=search-service:latest

# Stop and remove containers first
docker stop $(docker ps -a -q --filter ancestor=search-service:latest)
docker rm $(docker ps -a -q --filter ancestor=search-service:latest)

# Then delete the image
docker rmi search-service:latest
```

---

## Quick Reference Commands

```bash
# Login to Docker Hub
docker login

# Tag images
docker tag search-service:latest ajaygulani/search-service:latest
docker tag cart-service:latest ajaygulani/cart-service:latest
docker tag frontend:latest ajaygulani/frontend:latest

# Push images
docker push ajaygulani/search-service:latest
docker push ajaygulani/cart-service:latest
docker push ajaygulani/frontend:latest

# Delete local images
docker rmi ajaygulani/search-service:latest
docker rmi ajaygulani/cart-service:latest
docker rmi ajaygulani/frontend:latest
docker rmi search-service:latest
docker rmi cart-service:latest
docker rmi frontend:latest

# Pull from Docker Hub
docker pull ajaygulani/search-service:latest
docker pull ajaygulani/cart-service:latest
docker pull ajaygulani/frontend:latest

# Logout from Docker Hub
docker logout
```

---

## Key Takeaways

1. **Docker Hub** - Public registry for storing and sharing Docker images
2. **Image Tagging** - Format: `username/repository:tag`
3. **Versioning** - Use semantic versioning for production images
4. **Storage** - Docker Hub provides unlimited public repositories
5. **Collaboration** - Share images with team members or the community
6. **CI/CD Integration** - Automate image builds and pushes in pipelines
7. **Image Management** - Keep local disk clean by removing unused images

---

## Next Steps

- **Demo 4:** Create a docker-compose.yml file for orchestration
- **Demo 5:** Deploy to AWS ECS using images from Docker Hub
- **Demo 6:** Set up automated builds with GitHub Actions
- **Demo 7:** Implement image scanning for security vulnerabilities
