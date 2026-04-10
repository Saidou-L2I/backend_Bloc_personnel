from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from models import db, User, FriendRequest, friendships
from utils.helpers import get_current_user_id
from datetime import datetime, timezone

friends_bp = Blueprint('friends', __name__)

@friends_bp.route('/api/friends/request', methods=['POST'])
@jwt_required()
def send_friend_request():
    """Envoyer une demande d'amitié"""
    current_user_id = get_current_user_id()
    data = request.get_json()
    receiver_id = data.get('receiver_id')

    if not receiver_id:
        return jsonify({'error': 'ID du destinataire requis'}), 400

    if current_user_id == receiver_id:
        return jsonify({'error': 'Vous ne pouvez pas vous envoyer une demande'}), 400

    # Vérifier si l'utilisateur existe
    receiver = User.query.get(receiver_id)
    if not receiver:
        return jsonify({'error': 'Utilisateur non trouvé'}), 404

    # Ne pas permettre l'envoi si un blocage existe (dans un sens ou l'autre)
    blocked_pair = db.session.execute(
        friendships.select().where(
            ((friendships.c.user_id == current_user_id) & (friendships.c.friend_id == receiver_id)) |
            ((friendships.c.user_id == receiver_id) & (friendships.c.friend_id == current_user_id))
        )
    ).first()
    if blocked_pair and blocked_pair.status == 'blocked':
        return jsonify({'error': 'Impossible d\'envoyer une demande à un utilisateur bloqué'}), 400

    # Vérifier si la relation existe déjà (amitié acceptée)
    existing_friendship = db.session.execute(
        friendships.select().where(
            ((friendships.c.user_id == current_user_id) & (friendships.c.friend_id == receiver_id)) |
            ((friendships.c.user_id == receiver_id) & (friendships.c.friend_id == current_user_id))
        )
    ).first()
    if existing_friendship and existing_friendship.status == 'accepted':
        return jsonify({'error': 'Vous êtes déjà amis'}), 400

    # Vérifier si une demande existe déjà
    existing_request = FriendRequest.query.filter(
        ((FriendRequest.sender_id == current_user_id) & (FriendRequest.receiver_id == receiver_id)) |
        ((FriendRequest.sender_id == receiver_id) & (FriendRequest.receiver_id == current_user_id))
    ).first()

    if existing_request:
        return jsonify({'error': 'Une demande existe déjà'}), 400

    # Créer la demande
    friend_request = FriendRequest(
        sender_id=current_user_id,
        receiver_id=receiver_id,
        status='pending'
    )

    db.session.add(friend_request)
    db.session.commit()

    return jsonify({
        'message': 'Demande envoyée',
        'request': friend_request.to_dict()
    }), 201


@friends_bp.route('/api/friends/requests/pending', methods=['GET'])
@jwt_required()
def get_pending_requests():
    """Obtenir les demandes d'amitié en attente"""
    current_user_id = get_current_user_id()

    # Demandes reçues
    received_requests = FriendRequest.query.filter_by(
        receiver_id=current_user_id,
        status='pending'
    ).all()

    # Demandes envoyées
    sent_requests = FriendRequest.query.filter_by(
        sender_id=current_user_id,
        status='pending'
    ).all()

    return jsonify({
        'received': [req.to_dict() for req in received_requests],
        'sent': [req.to_dict() for req in sent_requests]
    }), 200


@friends_bp.route('/api/friends/request/<int:request_id>/accept', methods=['PUT'])
@jwt_required()
def accept_friend_request(request_id):
    """Accepter une demande d'amitié"""
    current_user_id = get_current_user_id()

    friend_request = FriendRequest.query.get(request_id)

    if not friend_request:
        return jsonify({'error': 'Demande non trouvée'}), 404

    if friend_request.receiver_id != current_user_id:
        return jsonify({'error': 'Non autorisé'}), 403

    if friend_request.status != 'pending':
        return jsonify({'error': 'Cette demande a déjà été traitée'}), 400

    # Accepter la demande
    friend_request.status = 'accepted'

    # Ajouter à la table friendships
    db.session.execute(
        friendships.insert().values(
            user_id=friend_request.sender_id,
            friend_id=friend_request.receiver_id,
            status='accepted',
            created_at=datetime.now(timezone.utc)
        )
    )

    db.session.commit()

    return jsonify({'message': 'Demande acceptée'}), 200


@friends_bp.route('/api/friends/request/<int:request_id>/reject', methods=['PUT'])
@jwt_required()
def reject_friend_request(request_id):
    """Refuser une demande d'amitié"""
    current_user_id = get_current_user_id()

    friend_request = FriendRequest.query.get(request_id)

    if not friend_request:
        return jsonify({'error': 'Demande non trouvée'}), 404

    if friend_request.receiver_id != current_user_id:
        return jsonify({'error': 'Non autorisé'}), 403

    if friend_request.status != 'pending':
        return jsonify({'error': 'Cette demande a déjà été traitée'}), 400

    friend_request.status = 'rejected'
    db.session.commit()

    return jsonify({'message': 'Demande refusée'}), 200


@friends_bp.route('/api/friends', methods=['GET'])
@jwt_required()
def get_friends():
    """Obtenir la liste des amis"""
    current_user_id = get_current_user_id()

    # Récupérer les amitiés acceptées
    friends_data = db.session.query(User, friendships.c.status).join(
        friendships,
        ((friendships.c.user_id == current_user_id) & (friendships.c.friend_id == User.id)) |
        ((friendships.c.friend_id == current_user_id) & (friendships.c.user_id == User.id))
    ).filter(friendships.c.status == 'accepted').all()

    friends = []
    for user, status in friends_data:
        friend_dict = user.to_dict()
        friend_dict['friendship_status'] = status
        friends.append(friend_dict)

    return jsonify({'friends': friends}), 200


@friends_bp.route('/api/friends/<int:friend_id>', methods=['DELETE'])
@jwt_required()
def remove_friend(friend_id):
    """Supprimer un ami"""
    current_user_id = get_current_user_id()

    # Supprimer l'amitié
    result = db.session.execute(
        friendships.delete().where(
            ((friendships.c.user_id == current_user_id) & (friendships.c.friend_id == friend_id)) |
            ((friendships.c.user_id == friend_id) & (friendships.c.friend_id == current_user_id))
        )
    )

    # Supprimer la demande d'amitié
    FriendRequest.query.filter(
        ((FriendRequest.sender_id == current_user_id) & (FriendRequest.receiver_id == friend_id)) |
        ((FriendRequest.sender_id == friend_id) & (FriendRequest.receiver_id == current_user_id))
    ).delete()

    db.session.commit()

    return jsonify({'message': 'Ami supprimé'}), 200


@friends_bp.route('/api/friends/<int:friend_id>/block', methods=['PUT'])
@jwt_required()
def block_friend(friend_id):
    """Bloquer un ami"""
    current_user_id = get_current_user_id()

    # Supprimer TOUTES les relations amicales existantes
    db.session.execute(
        friendships.delete().where(
            ((friendships.c.user_id == current_user_id) & (friendships.c.friend_id == friend_id)) |
            ((friendships.c.user_id == friend_id) & (friendships.c.friend_id == current_user_id))
        )
    )

    # Supprimer aussi les demandes d'amitié pendantes (des deux côtés)
    db.session.query(FriendRequest).filter(
        ((FriendRequest.sender_id == current_user_id) & (FriendRequest.receiver_id == friend_id)) |
        ((FriendRequest.sender_id == friend_id) & (FriendRequest.receiver_id == current_user_id))
    ).delete()

    # Insérer un nouveau record de blocage avec current_user_id comme initiateur
    db.session.execute(
        friendships.insert().values(
            user_id=current_user_id,
            friend_id=friend_id,
            status='blocked',
            created_at=datetime.now(timezone.utc)
        )
    )

    db.session.commit()

    return jsonify({'message': 'Utilisateur bloqué'}), 200


@friends_bp.route('/api/friends/<int:friend_id>/unblock', methods=['PUT'])
@jwt_required()
def unblock_friend(friend_id):
    """Débloquer un ami.

    Après un blocage on supprime l'enregistrement "blocked" de la table
    `friendships`. Au lieu de demander à l'utilisateur de renvoyer une
    invitation, on restaure immédiatement la relation d'amitié : on ajoute
    un enregistrement avec le statut « accepted ». De plus, on efface toute
    ancienne demande (pendante ou acceptée) pour que la vérification dans
    `send_friend_request` ne renvoie plus d'erreur « Une demande existe déjà ».
    """
    current_user_id = get_current_user_id()

    # Supprimer uniquement le blocage existant
    db.session.execute(
        friendships.delete().where(
            (friendships.c.user_id == current_user_id) &
            (friendships.c.friend_id == friend_id) &
            (friendships.c.status == 'blocked')
        )
    )

    # Supprimer aussi les anciennes demandes d'amitié pour éviter l'erreur
    # "Une demande existe déjà" lorsque l'on rouvre la relation.
    FriendRequest.query.filter(
        ((FriendRequest.sender_id == current_user_id) & (FriendRequest.receiver_id == friend_id)) |
        ((FriendRequest.sender_id == friend_id) & (FriendRequest.receiver_id == current_user_id))
    ).delete()

    # Rétablir immédiatement la relation d'amitié acceptée
    db.session.execute(
        friendships.insert().values(
            user_id=current_user_id,
            friend_id=friend_id,
            status='accepted',
            created_at=datetime.now(timezone.utc)
        )
    )

    db.session.commit()

    return jsonify({'message': 'Utilisateur débloqué et amitié rétablie'}), 200


@friends_bp.route('/api/friends/blocked', methods=['GET'])
@jwt_required()
def get_blocked_users():
    """Obtenir la liste des utilisateurs bloqués par l'utilisateur actuel"""
    current_user_id = get_current_user_id()

    # Récupérer les utilisateurs bloqués
    blocked_friendships = db.session.execute(
        friendships.select().where(
            (friendships.c.user_id == current_user_id) &
            (friendships.c.status == 'blocked')
        )
    ).fetchall()

    blocked_user_ids = [user_id for _, user_id, _, _ in blocked_friendships]

    blocked_users = User.query.filter(User.id.in_(blocked_user_ids)).all()

    return jsonify({
        'blocked': [user.to_dict() for user in blocked_users]
    }), 200