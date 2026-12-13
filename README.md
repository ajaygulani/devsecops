# ShopMono → ShopMicro: Monolith to Microservices Demo

A complete demonstration of monolithic vs microservices architecture for DevSecOps training.

## 📁 Project Structure

```
.
├── README.md                    # This file
├── QUICKSTART.md               # Quick start guide for both versions
├── ARCHITECTURE.md             # Detailed architecture comparison
├── TEACHING_NOTES.md           # Instructor guide with lesson plan
│
├── monolith/                   # Monolithic version
│   ├── app.py                  # Single Flask application (everything in one file)
│   ├── requirements.txt
│   ├── data/products.json
│   ├── static/style.css
│   └── templates/              # Jinja2 templates
│       ├── base.html
│       ├── index.html
│       ├── cart.html
│       └── 404.html
│
└── microservices/              # Microservices version
    ├── README.md               # Microservices overview
    ├── start-all.sh            # Start all services
    ├── stop-all.sh             # Stop all services
    │
    ├── frontend/               # Static web frontend
    │   ├── README.md
    │   ├── index.html
    │   ├── cart.html
    │   ├── style.css
    │   ├── config.js           # Service URLs
    │   ├── api.js              # API client
    │   ├── app.js              # Product listing logic
    │   └── cart.js             # Cart page logic
    │
    ├── search-service/         # Product search microservice
    │   ├── README.md
    │   ├── app.py              # Flask API
    │   ├── requirements.txt
    │   └── data/products.json
    │
    └── cart-service/           # Shopping cart microservice
        ├── README.md
        ├── app.py              # Flask API
        └── requirements.txt
```

## 🚀 Quick Start

### Run the Monolith
```bash
cd monolith
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
# Open http://localhost:5000
```

### Run the Microservices
```bash
cd microservices
./start-all.sh
# Open http://localhost:8000
```

See [QUICKSTART.md](QUICKSTART.md) for detailed instructions.

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [QUICKSTART.md](QUICKSTART.md) | How to run both versions, troubleshooting |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Detailed architecture comparison, patterns, trade-offs |
| [TEACHING_NOTES.md](TEACHING_NOTES.md) | 90-minute lesson plan for instructors |
| [microservices/README.md](microservices/README.md) | Microservices architecture overview |
| [frontend/README.md](microservices/frontend/README.md) | Frontend documentation |
| [search-service/README.md](microservices/search-service/README.md) | Search service API docs |
| [cart-service/README.md](microservices/cart-service/README.md) | Cart service API docs |

## 🎯 Learning Objectives

This demo teaches:

1. ✅ **Architecture Patterns**
   - Monolithic architecture
   - Microservices architecture
   - Service boundaries

2. ✅ **Communication**
   - Direct function calls vs HTTP/REST
   - Service-to-service communication
   - API design

3. ✅ **Deployment**
   - Single deployment unit
   - Independent service deployment
   - Deployment strategies

4. ✅ **Scaling**
   - Vertical vs horizontal scaling
   - Independent service scaling
   - Resource optimization

5. ✅ **Resilience**
   - Single point of failure
   - Fault isolation
   - Circuit breakers

6. ✅ **Trade-offs**
   - Simplicity vs flexibility
   - Performance vs scalability
   - When to use each

## 🏗️ Architecture Comparison

### Monolith
```
One Process, One Deployment
┌──────────────────────────────┐
│      Flask Application       │
│  ┌────────┐  ┌────────────┐ │
│  │Catalog │  │  Search    │ │
│  └───┬────┘  └────────────┘ │
│      │                       │
│  ┌───▼────┐  ┌────────────┐ │
│  │ Cart   │  │  Templates │ │
│  └────────┘  └────────────┘ │
└──────────────────────────────┘
      Function Calls
```

### Microservices
```
Multiple Processes, Independent Deployment
┌──────────────┐
│   Frontend   │ (HTML/JS/CSS)
│  Port: 8000  │
└──────┬───────┘
       │ HTTP/REST
   ┌───┴────┬──────────────┐
   │        │              │
┌──▼────┐ ┌─▼──────────┐  │
│Search │ │   Cart     │  │
│Service│ │  Service   │◄─┘
│:5001  │ │   :5002    │ HTTP
└───────┘ └────────────┘
```

## 🔑 Key Differences

| Aspect | Monolith | Microservices |
|--------|----------|---------------|
| **Communication** | Function calls | HTTP/REST APIs |
| **Deployment** | Single unit | Independent services |
| **Scaling** | Scale entire app | Scale services individually |
| **Language** | Must be same | Can differ per service |
| **Failure** | One failure affects all | Failures isolated |
| **Complexity** | Lower | Higher |
| **Latency** | Microseconds | Milliseconds |

## 🎓 Teaching Use Cases

### Workshop (2-3 hours)
1. Run monolith (15 min)
2. Explain architecture (20 min)
3. Run microservices (20 min)
4. Compare code side-by-side (30 min)
5. Hands-on exercises (60 min)
6. Discussion and Q&A (30 min)

### University Course Module
- Week 1: Monolithic architecture
- Week 2: Microservices concepts
- Week 3: Service communication
- Week 4: Deployment and scaling
- Week 5: Student project

### Corporate Training
- Day 1: Architecture overview
- Day 2: Hands-on with both versions
- Day 3: Production considerations
- Day 4: AWS deployment
- Day 5: Team project

## 🧪 Hands-On Exercises

### Exercise 1: Add a Product
Modify both versions to add a new product. Notice deployment differences.

### Exercise 2: Simulate Failure
Stop services and observe failure isolation in microservices vs monolith.

### Exercise 3: Trace a Request
Follow a request from browser through all services using logs and browser DevTools.

### Exercise 4: Load Testing
Compare performance characteristics under load.

### Exercise 5: Deploy to AWS
Deploy both versions to AWS and compare infrastructure.

## 🔧 Technical Details

### Monolith Stack
- Python 3.8+
- Flask 3.1.3
- Jinja2 templates
- In-memory session storage

### Microservices Stack
- **Frontend**: Pure HTML/CSS/JavaScript
- **Backend**: Python 3.8+ Flask APIs
- **Communication**: REST/JSON over HTTP
- **CORS**: Enabled for cross-origin requests

### Ports
- Monolith: `5000`
- Search Service: `5001`
- Cart Service: `5002`
- Frontend: `8000`

## 🎯 Real-World Mapping

### This Demo → AWS
- **Monolith** → Elastic Beanstalk / EC2 / ECS
- **Search Service** → Lambda + API Gateway + DynamoDB
- **Cart Service** → Lambda + API Gateway + ElastiCache
- **Frontend** → S3 + CloudFront

### This Demo → Kubernetes
- **Monolith** → Single Deployment + Service
- **Search Service** → Deployment + Service + HPA
- **Cart Service** → Deployment + Service + HPA
- **Frontend** → Ingress + ConfigMap

## 📊 When to Use Each

### Use Monolith ✅
- Small team (< 10 devs)
- MVP or early stage
- Simple domain
- Limited DevOps resources
- Fast iteration needed

### Use Microservices ✅
- Large team (> 10 devs)
- Clear service boundaries
- Different scaling needs
- Mature DevOps practices
- Independent team ownership

## 🚧 Production Enhancements

This demo intentionally omits production concerns for clarity. For production, add:

1. **Security**
   - API authentication (JWT)
   - HTTPS/TLS
   - Secrets management
   - Input validation

2. **Observability**
   - Distributed tracing (Jaeger)
   - Centralized logging (ELK)
   - Metrics (Prometheus)
   - Dashboards (Grafana)

3. **Resilience**
   - Circuit breakers
   - Retry logic with backoff
   - Timeouts
   - Health checks

4. **Data**
   - Real databases (PostgreSQL, DynamoDB)
   - Database per service
   - Cache layer (Redis)
   - Data consistency patterns

5. **Infrastructure**
   - Container orchestration (Kubernetes)
   - Service discovery (Consul)
   - Load balancing
   - Auto-scaling

6. **CI/CD**
   - Automated testing
   - Per-service pipelines
   - Canary deployments
   - Rollback strategies

## 💡 Common Questions

**Q: Should we always use microservices?**
A: No! Start with a monolith. Move to microservices only when you have clear reasons (team size, scaling needs, organizational structure).

**Q: How do we split a monolith?**
A: Identify bounded contexts, extract one service at a time (Strangler Fig pattern), keep both running during transition.

**Q: What about databases?**
A: Each microservice should own its data. Use events for cross-service data needs. Accept eventual consistency.

**Q: How many microservices should we have?**
A: As few as possible. Optimize for team autonomy and independent deployment, not for maximum service count.

## 📖 Further Reading

- **Books**
  - Building Microservices (Sam Newman)
  - Monolith to Microservices (Sam Newman)
  - Domain-Driven Design (Eric Evans)

- **Online**
  - [Martin Fowler's Microservices Guide](https://martinfowler.com/microservices/)
  - [AWS Microservices](https://aws.amazon.com/microservices/)
  - [Kubernetes Documentation](https://kubernetes.io/docs/)

- **Courses**
  - AWS Certified Solutions Architect
  - Kubernetes Fundamentals
  - DevOps Engineering

## 🤝 Contributing

This is a teaching demo. Suggestions for improvements:
- Additional exercises
- Cloud deployment examples
- Security enhancements
- Testing examples

## 📄 License

This is an educational demo for training purposes.

## 👨‍🏫 For Instructors

See [TEACHING_NOTES.md](TEACHING_NOTES.md) for:
- Complete 90-minute lesson plan
- Key talking points
- Common student questions
- Hands-on exercises with solutions
- Extension topics for advanced students

## 🎬 Getting Started

1. **Read** [QUICKSTART.md](QUICKSTART.md) to run both versions
2. **Study** [ARCHITECTURE.md](ARCHITECTURE.md) to understand differences
3. **Review** [TEACHING_NOTES.md](TEACHING_NOTES.md) for lesson delivery
4. **Explore** the code in both `monolith/` and `microservices/`
5. **Experiment** with modifications and failures

Happy teaching! 🚀
