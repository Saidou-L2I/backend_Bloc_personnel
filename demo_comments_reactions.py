#!/usr/bin/env python3
"""
Script de démonstration des nouvelles fonctionnalités :
- Commentaires sur les articles
- Réactions (likes/émojis) sur les articles

Ce script montre comment utiliser les nouveaux modèles et routes.
"""

from app import app
from models import db, User, Article, Comment, Reaction
from datetime import datetime, timezone

def demo_comments_and_reactions():
    """Démontre l'utilisation des commentaires et réactions"""

    with app.app_context():
        # Créer les tables
        db.create_all()
        print("✅ Base de données initialisée")

        # Créer des utilisateurs de test (vérifier s'ils existent déjà)
        user1 = User.query.filter_by(username="alice").first()
        if not user1:
            user1 = User(username="alice", full_name="Alice Dupont")
            user1.set_password("password123")
            db.session.add(user1)

        user2 = User.query.filter_by(username="bob").first()
        if not user2:
            user2 = User(username="bob", full_name="Bob Martin")
            user2.set_password("password123")
            db.session.add(user2)

        db.session.commit()
        print("✅ Utilisateurs vérifiés/créés")

        # Créer un article
        article = Article(
            title="Mon premier article",
            content="Ceci est le contenu de mon article de test.",
            author_id=user1.id,
            is_public=True,
            allow_comments=True
        )
        db.session.add(article)
        db.session.commit()
        print(f"✅ Article créé: {article.title}")

        # Ajouter des commentaires
        comment1 = Comment(
            content="Super article !",
            author_id=user2.id,
            article_id=article.id
        )

        comment2 = Comment(
            content="Merci pour le partage !",
            author_id=user1.id,
            article_id=article.id
        )

        db.session.add_all([comment1, comment2])
        db.session.commit()
        print("✅ Commentaires ajoutés")

        # Ajouter des réactions
        reaction1 = Reaction(
            type="like",
            author_id=user2.id,
            article_id=article.id
        )

        reaction2 = Reaction(
            type="love",
            author_id=user1.id,
            article_id=article.id
        )

        db.session.add_all([reaction1, reaction2])
        db.session.commit()
        print("✅ Réactions ajoutées")

        # Afficher les statistiques
        article_with_stats = Article.query.get(article.id)
        print(f"\n📊 Statistiques de l'article '{article.title}':")
        print(f"   - Commentaires: {len(article_with_stats.comments)}")
        print(f"   - Réactions: {len(article_with_stats.reactions)}")

        reactions_summary = article_with_stats.get_reactions_summary()
        print("   - Détail des réactions:")
        for reaction_type, data in reactions_summary.items():
            print(f"     {data['emoji']} {reaction_type}: {data['count']}")

        # Afficher les commentaires
        print("\n💬 Commentaires:")
        for comment in article_with_stats.comments:
            print(f"   - {comment.author.full_name}: {comment.content}")

        print("\n🎉 Démonstration terminée avec succès !")

if __name__ == "__main__":
    demo_comments_and_reactions()