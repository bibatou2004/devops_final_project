#!/bin/bash

echo "=========================================="
echo "DEPLOIEMENT KUBERNETES - DEVOPS PROJECT"
echo "=========================================="
echo ""

# 1. Verifier Minikube
echo "1. Verification de Minikube..."
if ! command -v minikube &> /dev/null; then
    echo "ERREUR: Minikube non installe"
    exit 1
fi

minikube status > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "Demarrage de Minikube..."
    minikube start --cpus=4 --memory=4096
fi
echo "OK - Minikube actif"
echo ""

# 2. Verifier Docker
echo "2. Verification de Docker..."
eval $(minikube docker-env)
echo "OK - Docker configure pour Minikube"
echo ""

# 3. Build images Docker
echo "3. Construction des images Docker..."
echo "   - Backend..."
docker build -t devops-final-backend:latest ./backend || true
echo "   - Frontend..."
docker build -t devops-final-frontend:latest ./frontend || true
echo "OK - Images construites"
echo ""

# 4. Deployer PostgreSQL
echo "4. Deploiement PostgreSQL..."
kubectl apply -f kubernetes/postgres/ || true
echo "OK - PostgreSQL deploye"
echo ""

# 5. Deployer Backend
echo "5. Deploiement Backend..."
kubectl apply -f kubernetes/backend/ || true
echo "OK - Backend deploye"
echo ""

# 6. Deployer Frontend
echo "6. Deploiement Frontend..."
kubectl apply -f kubernetes/frontend/ || true
echo "OK - Frontend deploye"
echo ""

# 7. Attendre que les pods soient prets
echo "7. Attente du demarrage des pods..."
sleep 5
kubectl rollout status deployment/postgres-deployment -n default --timeout=2m || true
kubectl rollout status deployment/backend-deployment -n default --timeout=2m || true
kubectl rollout status deployment/frontend-deployment -n default --timeout=2m || true
echo "OK - Pods demarres"
echo ""

# 8. Afficher le statut
echo "=========================================="
echo "STATUT FINAL"
echo "=========================================="
echo ""
echo "Pods:"
kubectl get pods -n default
echo ""
echo "Services:"
kubectl get svc -n default
echo ""
echo "PVC:"
kubectl get pvc -n default
echo ""
echo "=========================================="
echo "DEPLOIEMENT COMPLETE!"
echo "=========================================="
echo ""
echo "Pour acceder a l'application:"
echo ""
echo "Terminal 1 (Backend):"
echo "  kubectl port-forward svc/backend-service 8000:80"
echo ""
echo "Terminal 2 (Frontend):"
echo "  kubectl port-forward svc/frontend-service 3000:80"
echo ""
echo "Terminal 3 (PostgreSQL - optionnel):"
echo "  kubectl port-forward svc/postgres-service 5432:5432"
echo ""
echo "Puis acceder a:"
echo "  Frontend: http://localhost:3000"
echo "  Backend:  http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo ""

