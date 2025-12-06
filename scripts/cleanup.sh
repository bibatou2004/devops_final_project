#!/bin/bash

echo "=========================================="
echo "NETTOYAGE - DEVOPS PROJECT"
echo "=========================================="
echo ""

echo "Suppression des resources Kubernetes..."
kubectl delete -f kubernetes/frontend/ || true
kubectl delete -f kubernetes/backend/ || true
kubectl delete -f kubernetes/postgres/ || true
echo "OK - Resources supprimees"
echo ""

echo "Arret de Minikube..."
minikube stop || true
echo "OK - Minikube arrete"
echo ""

echo "=========================================="
echo "NETTOYAGE TERMINE!"
echo "=========================================="

