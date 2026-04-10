# 📝 Résumé du Projet Blog Personnel

## 🎯 Objectif
Application web de blog personnel avec React et Flask permettant aux utilisateurs de partager des articles avec leurs amis.

## 🛠️ Technologies Utilisées

### Backend
- **Flask 3.0** - Framework web Python
- **SQLAlchemy** - ORM pour la base de données
- **Flask-JWT-Extended** - Authentification JWT
- **Flask-CORS** - Gestion des requêtes cross-origin
- **SQLite** - Base de données (peut être changée pour PostgreSQL)

### Frontend
- **React 18** - Bibliothèque JavaScript pour l'interface
- **React Router v6** - Navigation entre les pages
- **Bootstrap 5** - Framework CSS
- **React Bootstrap** - Composants Bootstrap pour React
- **Axios** - Client HTTP pour les appels API

## 📁 Architecture

### Structure du Projet
```
blog-personnel/
├── backend/                 # API Flask
│   ├── app.py               # Point d'entrée
│   ├── models/              # Modèles de base de données
│   │   ├── user.py          # Utilisateur
│   │   ├── article.py       # Article
│   │   ├── comment.py       # Commentaire
│   │   ├── reaction.py      # Réaction
│   │   ├── friend_request.py # Demande d'ami
│   │   ├── chat_group.py    # Groupe de chat
│   │   └── chat_message.py  # Message de chat
│   ├── routes/              # Routes API
│   │   ├── auth.py          # Authentification
│   │   ├── users.py         # Utilisateurs
│   │   ├── friends.py       # Amis
│   │   ├── articles.py      # Articles
│   │   └── chat.py          # Chat
│   ├── sockets/             # WebSockets
│   │   └── handlers.py      # Gestion Socket.IO
│   ├── services/            # Services métier
│   ├── utils/               # Utilitaires
│   └── config.py            # Configuration
└── frontend/                # Application React
    ├── src/
    │   ├── components/      # Composants UI
    │   ├── pages/           # Pages
    │   ├── services/        # API client
    │   └── contexts/        # State management
    └── package.json
```

### Modèle MVC
- **Modèle** : `backend/models/` (classes SQLAlchemy)
- **Vue** : `frontend/src/` (composants React)
- **Contrôleur** : `backend/routes/` (endpoints API)

### Base de données
- `User` : Utilisateurs avec authentification
- `Article` : Publications avec visibilité (public/privé) et options commentaires
- `Comment` : Commentaires sur les articles
- `Reaction` : Réactions (likes/dislikes) sur les articles
- `FriendRequest` : Demandes d'amitié
- `ChatGroup` : Groupes de discussion
- `ChatMessage` : Messages de chat
- `friendships` : Table d'association pour les relations d'amitié

## ✨ Fonctionnalités Principales

### Authentification
- Inscription avec nom complet, username, password (hashé avec Werkzeug)
- Connexion avec génération de JWT
- Protection des routes avec JWT
- Déconnexion avec suppression du token

### Gestion des Amis
- Recherche d'utilisateurs par nom ou username
- Envoi de demandes d'amitié
- Acceptation/Refus des demandes
- Liste des amis
- Suppression d'amis
- Blocage/Déblocage (fonctionnalité bonus)

### Gestion des Articles
- Création d'articles (titre + contenu)
- Visibilité : Public ou Privé
- Option : Autoriser les commentaires ou non
- Modification des articles
- Suppression des articles
- Fil d'actualité avec articles des amis

### Commentaires et Réactions
- Ajout de commentaires sur les articles
- Système de réactions (likes/dislikes) sur les articles
- Affichage des commentaires et réactions

### Chat en Temps Réel
- Messages privés entre amis
- Création de groupes de discussion
- Communication en temps réel via Socket.IO

### Interface Utilisateur
- Design moderne et responsive
- Animations CSS
- Navigation intuitive
- Feedback en temps réel
- Gestion des erreurs claire

## 🔐 Sécurité

- Mots de passe hashés (SHA-256 via Werkzeug)
- Authentification par JWT
- Protection CSRF
- Validation des entrées côté serveur
- Vérification des permissions (un utilisateur ne peut modifier que ses articles)

## 📊 API Endpoints

### Auth
- POST `/api/auth/register` - Inscription
- POST `/api/auth/login` - Connexion
- GET `/api/auth/me` - Utilisateur actuel

### Users
- GET `/api/users/search?q=query` - Recherche
- GET `/api/users/:id` - Profil

### Friends
- GET `/api/friends` - Liste amis
- GET `/api/friends/requests/pending` - Demandes en attente
- POST `/api/friends/request` - Envoyer demande
- PUT `/api/friends/request/:id/accept` - Accepter
- PUT `/api/friends/request/:id/reject` - Refuser
- DELETE `/api/friends/:id` - Supprimer
- PUT `/api/friends/:id/block` - Bloquer
- PUT `/api/friends/:id/unblock` - Débloquer

### Chat en temps réel
- GET `/api/chat/direct/:id/messages` - obtenir l'historique privé
- GET `/api/chat/groups` - lister les groupes
- POST `/api/chat/groups` - créer un groupe (body `name`, `members`)
- GET `/api/chat/groups/:id/messages` - messages d'un groupe

Le serveur utilise Socket.IO pour l'envoi/recevoir des messages en
temps réel. Le front-end React comprend désormais une page `/chat`.
### Articles
- GET `/api/articles` - Feed
- GET `/api/articles/my` - Mes articles
- GET `/api/articles/:id` - Détails
- POST `/api/articles` - Créer
- PUT `/api/articles/:id` - Modifier
- DELETE `/api/articles/:id` - Supprimer

### Commentaires
- GET `/api/articles/:id/comments` - Liste des commentaires
- POST `/api/articles/:id/comments` - Ajouter un commentaire
- PUT `/api/comments/:id` - Modifier un commentaire
- DELETE `/api/comments/:id` - Supprimer un commentaire

### Réactions
- GET `/api/articles/:id/reactions` - Liste des réactions
- POST `/api/articles/:id/reactions` - Ajouter une réaction
- DELETE `/api/reactions/:id` - Supprimer une réaction

## 📦 Dépendances

### Backend (Python)
```
Flask==3.0.0
Flask-CORS==4.0.0
Flask-JWT-Extended==4.6.0
Flask-SQLAlchemy==3.1.1
python-dotenv==1.0.0
werkzeug==3.0.1
```

### Frontend (Node.js)
```
react: ^18.2.0
react-router-dom: ^6.20.0
axios: ^1.6.2
bootstrap: ^5.3.2
react-bootstrap: ^2.9.1
```

## 🚀 Performance

- Pagination (configurable dans config.py)
- Indexation de la base de données (username, created_at)
- Chargement lazy des articles
- Cache des requêtes côté client

## 🧪 Tests Suggérés

1. Créer 3 comptes utilisateurs
2. Envoyer des demandes d'amitié croisées
3. Créer des articles publics et privés
4. Vérifier la visibilité des articles
5. Tester le blocage d'amis
6. Modifier et supprimer des articles

## 📈 Améliorations Possibles

- [ ] Partage d'articles
- [ ] Upload d'images dans les articles
- [ ] Notifications en temps réel (push)
- [ ] Recherche avancée d'articles
- [ ] Tags sur les articles
- [ ] Statistiques du profil
- [ ] Export des données
- [ ] Mode sombre
- [ ] Pagination avancée
- [ ] Cache côté serveur

## 📜 Licence
Ce projet est un projet académique pour DSIA/ISI.

## 👨‍💻 Auteur
Projet réalisé dans le cadre du cours de développement web DSIA/ISI 2024.
