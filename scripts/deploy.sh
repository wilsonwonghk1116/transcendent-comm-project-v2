#!/bin/bash

# Transcendent Communication System Deployment Script
# This script deploys the system using Docker Compose or Kubernetes

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="transcendent-comm"
DOCKER_IMAGE="transcendent-comm:latest"
NAMESPACE="transcendent-comm"

# Functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    # Check if Docker is installed
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Check if Docker Compose is installed
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # Check if kubectl is installed (for Kubernetes deployment)
    if ! command -v kubectl &> /dev/null; then
        log_warning "kubectl is not installed. Kubernetes deployment will be skipped."
    fi
    
    # Check if NVIDIA Docker runtime is available
    if docker info | grep -q nvidia; then
        log_success "NVIDIA Docker runtime is available"
    else
        log_warning "NVIDIA Docker runtime is not available. GPU acceleration may not work."
    fi
    
    log_success "Prerequisites check completed"
}

# Build Docker image
build_image() {
    log_info "Building Docker image..."
    
    docker build -f docker/Dockerfile.production -t $DOCKER_IMAGE .
    
    if [ $? -eq 0 ]; then
        log_success "Docker image built successfully"
    else
        log_error "Failed to build Docker image"
        exit 1
    fi
}

# Deploy with Docker Compose
deploy_docker_compose() {
    log_info "Deploying with Docker Compose..."
    
    # Create necessary directories
    mkdir -p logs checkpoints models data
    
    # Start services
    docker-compose -f docker/docker-compose.production.yml up -d
    
    if [ $? -eq 0 ]; then
        log_success "Docker Compose deployment completed"
        log_info "Services are starting up. Check status with: docker-compose -f docker/docker-compose.production.yml ps"
    else
        log_error "Docker Compose deployment failed"
        exit 1
    fi
}

# Deploy with Kubernetes
deploy_kubernetes() {
    log_info "Deploying with Kubernetes..."
    
    # Check if kubectl is available
    if ! command -v kubectl &> /dev/null; then
        log_error "kubectl is not available. Cannot deploy to Kubernetes."
        exit 1
    fi
    
    # Create namespace
    kubectl create namespace $NAMESPACE --dry-run=client -o yaml | kubectl apply -f -
    
    # Apply storage
    kubectl apply -f k8s/storage.yaml
    
    # Apply Ray cluster
    kubectl apply -f k8s/ray-cluster.yaml
    
    # Apply training deployment
    kubectl apply -f k8s/training-deployment.yaml
    
    # Wait for deployments
    kubectl wait --for=condition=available --timeout=300s deployment/transcendent-training -n $NAMESPACE
    
    log_success "Kubernetes deployment completed"
}

# Monitor deployment
monitor_deployment() {
    log_info "Monitoring deployment..."
    
    echo "=== Service Status ==="
    docker-compose -f docker/docker-compose.production.yml ps
    
    echo ""
    echo "=== GPU Status ==="
    nvidia-smi
    
    echo ""
    echo "=== Resource Usage ==="
    docker stats --no-stream
    
    echo ""
    echo "=== Access URLs ==="
    echo "API Gateway: http://localhost:8080"
    echo "Ray Dashboard: http://localhost:8265"
    echo "TensorBoard: http://localhost:6006"
    echo "Grafana: http://localhost:3000 (admin/admin)"
    echo "MLflow: http://localhost:5000"
    echo "Jupyter: http://localhost:8888 (token: transcendent123)"
}

# Cleanup
cleanup() {
    log_info "Cleaning up..."
    
    # Stop Docker Compose services
    docker-compose -f docker/docker-compose.production.yml down
    
    # Remove Docker images
    docker rmi $DOCKER_IMAGE 2>/dev/null || true
    
    log_success "Cleanup completed"
}

# Show logs
show_logs() {
    log_info "Showing logs..."
    
    docker-compose -f docker/docker-compose.production.yml logs -f
}

# Main function
main() {
    case "${1:-docker}" in
        "docker")
            check_prerequisites
            build_image
            deploy_docker_compose
            monitor_deployment
            ;;
        "kubernetes"|"k8s")
            check_prerequisites
            build_image
            deploy_kubernetes
            ;;
        "cleanup")
            cleanup
            ;;
        "logs")
            show_logs
            ;;
        "monitor")
            monitor_deployment
            ;;
        "help"|"-h"|"--help")
            echo "Usage: $0 [docker|kubernetes|cleanup|logs|monitor|help]"
            echo ""
            echo "Commands:"
            echo "  docker      Deploy using Docker Compose (default)"
            echo "  kubernetes  Deploy using Kubernetes"
            echo "  cleanup     Clean up all resources"
            echo "  logs        Show logs from all services"
            echo "  monitor     Monitor deployment status"
            echo "  help        Show this help message"
            ;;
        *)
            log_error "Unknown command: $1"
            echo "Use '$0 help' for usage information"
            exit 1
            ;;
    esac
}

# Run main function
main "$@"
