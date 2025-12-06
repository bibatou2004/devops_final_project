import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [tasks, setTasks] = useState([]);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);

  // Récupérer les tâches
  const fetchTasks = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_URL}/tasks`);
      setTasks(response.data);
    } catch (error) {
      console.error('Erreur:', error);
    } finally {
      setLoading(false);
    }
  };

  // Récupérer les statistiques
  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API_URL}/stats`);
      setStats(response.data);
    } catch (error) {
      console.error('Erreur stats:', error);
    }
  };

  // Charger au démarrage
  useEffect(() => {
    fetchTasks();
    fetchStats();
  }, []);

  // Créer une tâche
  const createTask = async (e) => {
    e.preventDefault();
    if (!title.trim()) return;

    try {
      await axios.post(`${API_URL}/tasks`, {
        title,
        description
      });
      setTitle('');
      setDescription('');
      fetchTasks();
      fetchStats();
    } catch (error) {
      console.error('Erreur création:', error);
      alert('Erreur: ' + (error.response?.data?.detail || 'Erreur serveur'));
    }
  };

  // Mettre à jour une tâche
  const updateTask = async (id, completed) => {
    try {
      await axios.put(`${API_URL}/tasks/${id}`, {
        completed: !completed
      });
      fetchTasks();
      fetchStats();
    } catch (error) {
      console.error('Erreur mise à jour:', error);
    }
  };

  // Supprimer une tâche
  const deleteTask = async (id) => {
    try {
      await axios.delete(`${API_URL}/tasks/${id}`);
      fetchTasks();
      fetchStats();
    } catch (error) {
      console.error('Erreur suppression:', error);
    }
  };

  return (
    <div className="app">
      <header className="header">
        <h1>📋 Task Manager</h1>
        <p>DevOps Final Project</p>
      </header>

      {stats && (
        <div className="stats">
          <div className="stat-card">
            <span className="label">Total</span>
            <span className="value">{stats.total_tasks}</span>
          </div>
          <div className="stat-card">
            <span className="label">Complétées</span>
            <span className="value">{stats.completed_tasks}</span>
          </div>
          <div className="stat-card">
            <span className="label">En attente</span>
            <span className="value">{stats.pending_tasks}</span>
          </div>
          <div className="stat-card">
            <span className="label">Taux</span>
            <span className="value">{stats.completion_rate.toFixed(1)}%</span>
          </div>
        </div>
      )}

      <div className="container">
        <form onSubmit={createTask} className="form">
          <h2>Ajouter une Tâche</h2>
          <input
            type="text"
            placeholder="Titre..."
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
          />
          <textarea
            placeholder="Description..."
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows="3"
          />
          <button type="submit">➕ Ajouter</button>
        </form>

        <div className="tasks">
          <h2>Tâches ({tasks.length})</h2>
          {loading ? (
            <p>Chargement...</p>
          ) : tasks.length === 0 ? (
            <p>Aucune tâche</p>
          ) : (
            <ul>
              {tasks.map((task) => (
                <li key={task.id} className={task.completed ? 'completed' : ''}>
                  <input
                    type="checkbox"
                    checked={task.completed}
                    onChange={() => updateTask(task.id, task.completed)}
                  />
                  <div className="task-content">
                    <h3>{task.title}</h3>
                    {task.description && <p>{task.description}</p>}
                  </div>
                  <button 
                    className="delete-btn"
                    onClick={() => deleteTask(task.id)}
                  >
                    🗑️ Supprimer
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
