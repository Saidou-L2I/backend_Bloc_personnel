from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from models import db, User, ChatMessage, ChatGroup, group_members
from utils.helpers import get_current_user_id

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/api/chat/direct/<int:friend_id>/messages', methods=['GET'])
@jwt_required()
def get_direct_messages(friend_id):
    """Récupérer l'historique de discussion en direct avec un ami"""
    current_user_id = get_current_user_id()
    # ne permettre que si amis
    if not User.query.get(current_user_id).is_friend_with(friend_id):
        return jsonify({'error': 'Vous devez être ami pour discuter'}), 403

    messages = ChatMessage.query.filter(
        ((ChatMessage.sender_id == current_user_id) & (ChatMessage.receiver_id == friend_id)) |
        ((ChatMessage.sender_id == friend_id) & (ChatMessage.receiver_id == current_user_id))
    ).order_by(ChatMessage.created_at.asc()).all()

    return jsonify({'messages': [m.to_dict() for m in messages]}), 200


@chat_bp.route('/api/chat/direct/<int:friend_id>/messages', methods=['POST'])
@jwt_required()
def send_direct_message(friend_id):
    """Envoyer un message direct à un ami

    Le bloc principal est encapsulé dans un try/except afin de capturer
    toute exception inattendue et d'écrire une trace dans les journaux.
    Cela permet d'éviter que des erreurs comme un `None` inattendu
    dans le jeton JWT se traduisent par un 500 silencieux côté client.
    """
    try:
        current_user_id = get_current_user_id()
        data = request.get_json() or {}
        content = data.get('content', '').strip()

        if not content:
            return jsonify({'error': 'Message vide'}), 400

        # s'assurer que les deux utilisateurs existent
        sender = User.query.get(current_user_id)
        receiver = User.query.get(friend_id)
        if not sender or not receiver:
            # si l'un des utilisateurs est introuvable, renvoyer 404 car la
            # route est appelée avec un id invalide
            return jsonify({'error': 'Utilisateur introuvable'}), 404

        # vérifier que c'est un ami
        if not sender.is_friend_with(friend_id):
            return jsonify({'error': 'Vous devez être ami pour discuter'}), 403

        msg = ChatMessage(sender_id=current_user_id, receiver_id=friend_id, content=content)
        db.session.add(msg)
        db.session.commit()

        return jsonify({'message': msg.to_dict()}), 201
    except Exception as e:
        # journaliser l'exception complète pour faciliter le diagnostic
        import logging
        logging.exception('Erreur dans send_direct_message')
        return jsonify({'error': 'Erreur interne lors de l\'envoi du message'}), 500


@chat_bp.route('/api/chat/groups', methods=['POST'])
@jwt_required()
def create_group():
    """Créer un nouveau groupe de chat"""
    current_user_id = get_current_user_id()
    data = request.get_json() or {}
    name = data.get('name')
    member_ids = data.get('members', [])

    if not name:
        return jsonify({'error': 'Nom du groupe requis'}), 400

    # tous les membres doivent exister et être amis du créateur
    for uid in member_ids:
        if uid == current_user_id:
            continue
        user = User.query.get(uid)
        if not user:
            return jsonify({'error': f'Utilisateur {uid} non trouvé'}), 404
        if not User.query.get(current_user_id).is_friend_with(uid):
            return jsonify({'error': f'Vous devez être ami avec {uid}'}), 400

    group = ChatGroup(name=name, created_by=current_user_id)
    db.session.add(group)
    db.session.commit()  # to get group.id

    # ajouter les membres (y compris le créateur)
    member_ids.append(current_user_id)
    for uid in set(member_ids):
        db.session.execute(
            group_members.insert().values(
                group_id=group.id, user_id=uid
            )
        )
    db.session.commit()

    return jsonify({'group': group.to_dict(include_members=True)}), 201


@chat_bp.route('/api/chat/groups', methods=['GET'])
@jwt_required()
def list_groups():
    """Lister les groupes auxquels l'utilisateur appartient"""
    current_user_id = get_current_user_id()
    groups = db.session.query(ChatGroup).join(group_members).filter(group_members.c.user_id == current_user_id).all()
    return jsonify({'groups': [g.to_dict(include_members=True) for g in groups]}), 200


@chat_bp.route('/api/chat/groups/<int:group_id>/messages', methods=['GET'])
@jwt_required()
def get_group_messages(group_id):
    """Historique des messages dans un groupe"""
    current_user_id = get_current_user_id()

    # vérifier que l'utilisateur est membre du groupe
    membership = db.session.execute(
        group_members.select().where(
            (group_members.c.group_id == group_id) &
            (group_members.c.user_id == current_user_id)
        )
    ).first()
    if not membership:
        return jsonify({'error': 'Non autorisé'}), 403

    messages = ChatMessage.query.filter_by(group_id=group_id).order_by(ChatMessage.created_at.asc()).all()
    return jsonify({'messages': [m.to_dict() for m in messages]}), 200


@chat_bp.route('/api/chat/groups/<int:group_id>/messages', methods=['POST'])
@jwt_required()
def send_group_message(group_id):
    """Envoyer un message dans un groupe"""
    try:
        current_user_id = get_current_user_id()
        data = request.get_json() or {}
        content = data.get('content', '').strip()

        if not content:
            return jsonify({'error': 'Message vide'}), 400

        # vérifier que l'utilisateur est membre du groupe
        membership = db.session.execute(
            group_members.select().where(
                (group_members.c.group_id == group_id) &
                (group_members.c.user_id == current_user_id)
            )
        ).first()
        if not membership:
            return jsonify({'error': 'Non autorisé'}), 403

        msg = ChatMessage(sender_id=current_user_id, group_id=group_id, content=content)
        db.session.add(msg)
        db.session.commit()

        return jsonify({'message': msg.to_dict()}), 201
    except Exception:
        import logging
        logging.exception('Erreur dans send_group_message')
        return jsonify({'error': 'Erreur interne lors de l\'envoi du message'}), 500