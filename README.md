# 📝 Blog Personnel - Projet React + Flask

Application de blog personnel avec système d'authentification, gestion d'amis et publication d'articles.

## 🚀 Technologies

### Frontend
- **React 18** - Interface utilisateur
- **Bootstrap 5** - Framework CSS
- **React Router** - Navigation
- **Axios** - Requêtes HTTP

### Backend
- **Flask** - API REST
- **Flask-CORS** - Gestion CORS
- **Flask-JWT-Extended** - Authentification JWT
- **SQLAlchemy** - ORM
- **SQLite** - Base de données

## 📁 Structure du projet

```
blog-personnel/
├── create_all_pages.py      # Script de création des pages
├── DEPLOYMENT.md            # Guide de déploiement
├── INSTALLATION.md          # Guide d'installation détaillé
├── PROJECT_SUMMARY.md       # Résumé du projet
├── QUICKSTART.md            # Démarrage rapide
├── README.md                # Ce fichier
├── render.yaml              # Configuration Render
├── start.sh                 # Script de démarrage global
├── backend/                 # API Flask
│   ├── app.py               # Point d'entrée de l'application
│   ├── build.sh             # Script de build
│   ├── config.py            # Configuration de l'application
│   ├── debug_api.py         # Script de debug API
│   ├── debug_script.py      # Script de debug
│   ├── demo_comments_reactions.py  # Démo commentaires et réactions
│   ├── requirements.txt     # Dépendances Python
│   ├── start.sh             # Script de démarrage backend
│   ├── instance/            # Données d'instance
│   ├── models/              # Modèles de base de données
│   │   ├── __init__.py
│   │   ├── article.py       # Modèle Article
│   │   ├── associations.py  # Associations entre modèles
│   │   ├── chat_group.py    # Modèle Groupe de chat
│   │   ├── chat_message.py  # Modèle Message de chat
│   │   ├── comment.py       # Modèle Commentaire
│   │   ├── friend_request.py # Modèle Demande d'ami
│   │   ├── reaction.py      # Modèle Réaction
│   │   └── user.py          # Modèle Utilisateur
│   ├── routes/              # Routes API
│   │   ├── __init__.py
│   │   ├── articles.py      # Routes articles
│   │   ├── auth.py          # Routes authentification
│   │   ├── chat.py          # Routes chat
│   │   ├── friends.py       # Routes amis
│   │   ├── main.py          # Routes principales
│   │   └── users.py         # Routes utilisateurs
│   ├── services/            # Services métier
│   │   └── __init__.py
│   ├── sockets/             # Gestion des WebSockets
│   │   ├── __init__.py
│   │   └── handlers.py      # Gestionnaires Socket.IO
│   └── utils/               # Utilitaires
│       ├── __init__.py
│       └── helpers.py       # Fonctions d'aide
└── frontend/                # Application React
    ├── package.json         # Dépendances Node.js
    ├── public/
    │   ├── index.html       # Template HTML
    │   └── manifest.json    # Manifest PWA
    └── src/
        ├── App.js           # Composant principal
        ├── index.css        # Styles globaux
        ├── index.js         # Point d'entrée React
        ├── components/      # Composants réutilisables
        │   ├── ArticleCard.js
        │   └── Navbar.js
        ├── contexts/        # Contexts React
        │   └── AuthContext.js
        ├── pages/           # Pages de l'application
        │   ├── Chat.js      # Page de chat
        │   ├── CreateArticle.js
        │   ├── Dashboard.js
        │   ├── Friends.js
        │   ├── Login.js
        │   ├── MyArticles.js
        │   └── Register.js
        └── services/        # Services API
            └── api.js
```

## 🛠️ Installation

### Backend (Flask)

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Le backend démarre sur `http://localhost:5000`

### Frontend (React)

```bash
cd frontend
npm install
npm start
```

Le frontend démarre sur `http://localhost:3000`

## ✨ Fonctionnalités

### 🔐 Authentification
- ✅ Inscription avec nom complet, username, password
- ✅ Connexion avec JWT
- ✅ Déconnexion

### 👥 Gestion des amis
- ✅ Rechercher des utilisateurs
- ✅ Envoyer des demandes d'amitié
- ✅ Accepter/Refuser les demandes
- ✅ Voir la liste d'amis
- ✅ Bloquer/Débloquer un ami
- ✅ Supprimer un ami

### 📰 Gestion des articles
- ✅ Créer un article (titre, contenu)
- ✅ Définir la visibilité (Public/Privé)
- ✅ Autoriser/Interdire les commentaires
- ✅ Modifier un article
- ✅ Supprimer un article
- ✅ Voir ses propres articles
- ✅ Voir les articles publics des amis

### 💬 Commentaires et réactions
- ✅ Ajouter des commentaires sur les articles
- ✅ Réagir aux articles (like, dislike, etc.)
- ✅ Voir les commentaires et réactions sur un article

### 💬 Chat en temps réel
- ✅ Messagerie privée entre amis
- ✅ Création de groupes de discussion
- ✅ Chat en temps réel via WebSockets

### 📊 Tableau de bord
- ✅ Fil d'actualité personnalisé
- ✅ Articles récents
- ✅ Statistiques personnelles

## 🔑 Variables d'environnement

### Backend (.env)
```
SECRET_KEY=votre_cle_secrete_tres_longue_et_aleatoire
JWT_SECRET_KEY=votre_cle_jwt_secrete
DATABASE_URL=sqlite:///blog.db
```

## 📝 API Endpoints

### Authentification
- `POST /api/auth/register` - Inscription
- `POST /api/auth/login` - Connexion
- `POST /api/auth/logout` - Déconnexion

### Utilisateurs
- `GET /api/users/search?q=username` - Rechercher des utilisateurs
- `GET /api/users/profile/:id` - Profil utilisateur

### Amis
- `GET /api/friends` - Liste des amis
- `POST /api/friends/request` - Envoyer une demande
- `PUT /api/friends/accept/:id` - Accepter une demande
- `PUT /api/friends/reject/:id` - Refuser une demande
- `DELETE /api/friends/:id` - Supprimer un ami
- `PUT /api/friends/block/:id` - Bloquer un ami
- `PUT /api/friends/unblock/:id` - Débloquer un ami (restaure l'amitié immédiatement après le déblocage)

> Le frontend utilise désormais `socket.io-client` pour se connecter au backend
> et proposer un chat en temps réel. Faites `npm install` dans le dossier `frontend`
> pour récupérer la dépendance.

# Chat en temps réel

Le backend expose désormais plusieurs routes pour la gestion du chat et utilise
Socket.IO pour la communication en direct.

- **Connexion Socket.IO** : le client doit se connecter&nbsp;:`io('http://...',{query:{token: <JWT>}})`
  *une URL de room personnelle `user_<id>` est automatiquement rejointe.*

- `GET /api/chat/direct/<id>/messages` – historique de discussion privée
- `GET /api/chat/groups` – liste des groupes de l'utilisateur
- `POST /api/chat/groups` – créer un groupe (body `{name,members}`)
- `GET /api/chat/groups/<id>/messages` – historique d'un groupe

Événements Socket.IO attendus :
- `join_direct` / `join_group` – adhésion à une room
- `send_direct_message` / `send_group_message` – envoi de texte
Les nouveaux messages sont diffusés via
`new_direct_message` ou `new_group_message`.

Le frontend React comporte maintenant une page **Chat** avec conversation
privées et groupes (création simple via modal).
### Articles
- `GET /api/articles` - Liste des articles (feed)
- `GET /api/articles/my` - Mes articles
- `POST /api/articles` - Créer un article
- `PUT /api/articles/:id` - Modifier un article
- `DELETE /api/articles/:id` - Supprimer un article
- `GET /api/articles/:id` - Détails d'un article

### Commentaires
- `GET /api/articles/:id/comments` - Liste des commentaires d'un article
- `POST /api/articles/:id/comments` - Ajouter un commentaire
- `PUT /api/comments/:id` - Modifier un commentaire
- `DELETE /api/comments/:id` - Supprimer un commentaire

### Réactions
- `GET /api/articles/:id/reactions` - Liste des réactions d'un article
- `POST /api/articles/:id/reactions` - Ajouter/réagir à un article
- `DELETE /api/reactions/:id` - Supprimer une réaction

## 🎨 Design

Le design utilise Bootstrap 5 avec un thème personnalisé moderne et responsive.

## 📦 Déploiement

### Backend (Heroku/Railway)
1. Créer un compte sur Heroku ou Railway
2. Connecter votre repo GitHub
3. Configurer les variables d'environnement
4. Déployer

### Frontend (Vercel/Netlify)
1. Créer un compte sur Vercel ou Netlify
2. Connecter votre repo GitHub
3. Configurer l'URL de l'API backend
4. Déployer

## 👨‍💻 Auteur

Projet réalisé dans le cadre du cours DSIA/ISI

## 📄 Licence

MIT
