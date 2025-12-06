from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager
import os

# ✅ IMPORTS CORRECTS
from .database import get_db, create_tables
from .models import Task
from .schemas import TaskCreate, TaskUpdate, TaskResponse

# Événement de démarrage
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 Démarrage de l'application...")
    create_tables()
    print("✅ Tables créées/vérifiées")
    yield
    # Shutdown
    print("🛑 Arrêt de l'application...")

# Créer l'app FastAPI
app = FastAPI(
    title="DevOps Task Manager API",
    description="API pour gérer les tâches",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# ROUTES
# ============================================================

@app.get("/health", tags=["Health"])
def health_check():
    """Vérifier que l'API est en ligne"""
    return {
        "status": "healthy",
        "service": "backend",
        "environment": os.getenv("ENVIRONMENT", "development")
    }

@app.get("/ready", tags=["Health"])
def readiness_check(db: Session = Depends(get_db)):
    """Vérifier que l'API est prête (DB connectée)"""
    try:
        db.execute("SELECT 1")
        return {"status": "ready", "database": "connected"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database not ready: {str(e)}"
        )

# ============================================================
# TÂCHES - CRUD
# ============================================================

@app.get("/tasks", response_model=list[TaskResponse], tags=["Tasks"])
def list_tasks(
    skip: int = 0,
    limit: int = 100,
    completed: bool = None,
    db: Session = Depends(get_db)
):
    """Lister toutes les tâches"""
    query = db.query(Task)
    
    if completed is not None:
        query = query.filter(Task.completed == completed)
    
    return query.offset(skip).limit(limit).all()

@app.get("/tasks/{task_id}", response_model=TaskResponse, tags=["Tasks"])
def get_task(task_id: int, db: Session = Depends(get_db)):
    """Obtenir une tâche par ID"""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tâche non trouvée"
        )
    return task

@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED, tags=["Tasks"])
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    """Créer une nouvelle tâche"""
    db_task = Task(**task.dict())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@app.put("/tasks/{task_id}", response_model=TaskResponse, tags=["Tasks"])
def update_task(task_id: int, task: TaskUpdate, db: Session = Depends(get_db)):
    """Mettre à jour une tâche"""
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tâche non trouvée"
        )
    
    update_data = task.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_task, key, value)
    
    db.commit()
    db.refresh(db_task)
    return db_task

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Tasks"])
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Supprimer une tâche"""
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tâche non trouvée"
        )
    db.delete(db_task)
    db.commit()
    return None

# ============================================================
# STATISTIQUES
# ============================================================

@app.get("/stats", tags=["Statistics"])
def get_stats(db: Session = Depends(get_db)):
    """Obtenir les statistiques des tâches"""
    total_tasks = db.query(Task).count()
    completed_tasks = db.query(Task).filter(Task.completed == True).count()
    pending_tasks = total_tasks - completed_tasks
    
    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
    
    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "completion_rate": completion_rate
    }

# ============================================================
# ROOT
# ============================================================

@app.get("/", tags=["Root"])
def root():
    """Page d'accueil de l'API"""
    return {
        "message": "Bienvenue sur DevOps Task Manager API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }
