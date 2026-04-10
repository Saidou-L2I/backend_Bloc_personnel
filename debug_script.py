from app import app, db
from models import User, Article, FriendRequest, friendships
from datetime import datetime

with app.app_context():
    # cleanup
    db.session.execute(friendships.delete())
    FriendRequest.query.delete()
    Article.query.delete()
    User.query.delete()
    db.session.commit()
    
    alice = User(username='alice', full_name='Alice')
    alice.set_password('password')
    bob = User(username='bob', full_name='Bob')
    bob.set_password('password')
    db.session.add_all([alice, bob])
    db.session.commit()

    # send request
    fr = FriendRequest(sender_id=alice.id, receiver_id=bob.id, status='pending')
    db.session.add(fr)
    db.session.commit()
    print('fr created', fr.id, fr.status)

    # accept
    fr.status = 'accepted'
    db.session.execute(
        friendships.insert().values(
            user_id=alice.id,
            friend_id=bob.id,
            status='accepted',
            created_at=datetime.utcnow()
        )
    )
    db.session.commit()
    
    print('alice friends count', alice.get_friends_count())
    print('bob friends count', bob.get_friends_count())
    print('alice is friend with bob', alice.is_friend_with(bob.id))
    print('bob is friend with alice', bob.is_friend_with(alice.id))

    # article creation
    art = Article(title='Test', content='Body', author_id=alice.id)
    db.session.add(art)
    db.session.commit()
    print('article created', art.id)
