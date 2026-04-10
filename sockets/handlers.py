from flask import request
from flask_socketio import join_room, leave_room, emit
from flask_jwt_extended import decode_token
from models import db, User, ChatMessage, group_members

# in-memory map user_id -> sid for debugging/direct emits
user_sid_map = {}

def init_socket_handlers(socketio):
    """Initialize all socket.io event handlers"""

    @socketio.on('connect')
    def handle_connect(auth):
        # vérifier le token passé via handshake auth
        token = None
        if auth:
            token = auth.get('token')
        elif request.args.get('token'):
            token = request.args.get('token')

        print(f"[socket] connect attempt: auth={auth}, token={'present' if token else 'missing'}")

        if not token:
            print("[socket] connect: token missing -> refusing connection")
            return False  # refuse la connexion
        try:
            identity = decode_token(token)['sub']
            user_id = int(identity)
            print(f"[socket] connect: decoded token, user_id={user_id}")
        except Exception as e:
            print(f"[socket] connect: token decode failed: {type(e).__name__}: {e}")
            return False
        room = f'user_{user_id}'
        sid = request.sid
        user_sid_map[user_id] = sid
        print(f"[socket] connect: user_id={user_id}, sid={sid}, joining room={room}")
        join_room(room)
        emit('connected', {'message': 'Connexion établie', 'user_id': user_id, 'sid': sid})

    @socketio.on('disconnect')
    def handle_disconnect():
        sid = request.sid
        # remove entry from user_sid_map
        to_remove = [uid for uid, s in user_sid_map.items() if s == sid]
        for uid in to_remove:
            user_sid_map.pop(uid, None)
            print(f"[socket] disconnect: removed mapping user_id={uid} sid={sid}")
        print(f"[socket] disconnect: sid={sid}")

    @socketio.on('join_direct')
    def handle_join_direct(data):
        user_id = data.get('user_id')
        # salle personnelle
        room = f'user_{user_id}'
        print(f"[socket] join_direct: user_id={user_id} -> room={room}")
        join_room(room)

    @socketio.on('join_group')
    def handle_join_group(data):
        group_id = data.get('group_id')
        room = f'group_{group_id}'
        print(f"[socket] join_group: group_id={group_id} -> room={room}")
        join_room(room)

    @socketio.on('send_direct_message')
    def handle_send_direct(data):
        sender = data.get('sender_id')
        receiver = data.get('receiver_id')
        content = data.get('content')
        if not sender or not receiver or not content:
            return
        # vérifier qu'ils sont amis
        if not User.query.get(sender).is_friend_with(receiver):
            print(f"[socket] send_direct_message: users {sender} and {receiver} are not friends -> ignored")
            return

        print(f"[socket] send_direct_message: from={sender} to={receiver} content='{content}'")
        msg = ChatMessage(sender_id=sender, receiver_id=receiver, content=content)
        db.session.add(msg)
        db.session.commit()

        payload = msg.to_dict()
        print(f"[socket] emitting new_direct_message to user_{receiver} and user_{sender}")
        # émettre via sid if known (more reliable), et garder room fallback
        receiver_sid = user_sid_map.get(receiver)
        sender_sid = user_sid_map.get(sender)
        if receiver_sid:
            emit('new_direct_message', payload, room=receiver_sid)
            print(f"[socket] emitted to receiver sid {receiver_sid}")
        else:
            emit('new_direct_message', payload, room=f'user_{receiver}')
            print(f"[socket] emitted to room user_{receiver} (fallback)")

        if sender_sid:
            emit('new_direct_message', payload, room=sender_sid)
            print(f"[socket] emitted to sender sid {sender_sid}")
        else:
            emit('new_direct_message', payload, room=f'user_{sender}')
            print(f"[socket] emitted to room user_{sender} (fallback)")

    @socketio.on('send_group_message')
    def handle_send_group(data):
        sender = data.get('sender_id')
        group_id = data.get('group_id')
        content = data.get('content')
        if not sender or not group_id or not content:
            return
        # vérifier que l'expéditeur est membre du groupe
        membership = db.session.execute(
            group_members.select().where(
                (group_members.c.group_id == group_id) &
                (group_members.c.user_id == sender)
            )
        ).first()
        if not membership:
            print(f"[socket] send_group_message: user {sender} not member of group {group_id} -> ignored")
            return

        print(f"[socket] send_group_message: from={sender} group={group_id} content='{content}'")
        msg = ChatMessage(sender_id=sender, group_id=group_id, content=content)
        db.session.add(msg)
        db.session.commit()

        payload = msg.to_dict()
        print(f"[socket] emitting new_group_message to group_{group_id}")
        emit('new_group_message', payload, room=f'group_{group_id}')

def get_user_sid_map():
    """Get the current user_sid_map for debugging"""
    return user_sid_map