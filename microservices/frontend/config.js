// Microservices configuration
// Uses relative URLs that nginx will proxy to the correct backend services
// Falls back to localhost for local development
const CONFIG = {
  SEARCH_SERVICE_URL: window.location.hostname === 'localhost' && window.location.port === '8000'
    ? 'http://localhost:5001'  // Local development with Python http.server
    : '/api/search',            // Container/Kubernetes with nginx proxy
  CART_SERVICE_URL: window.location.hostname === 'localhost' && window.location.port === '8000'
    ? 'http://localhost:5002'  // Local development with Python http.server
    : '/api/cart',              // Container/Kubernetes with nginx proxy
};
