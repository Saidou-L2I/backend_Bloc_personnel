from app import app, db
from models import User, FriendRequest, friendships
from datetime import datetime

with app.app_context():
    # reset
    db.session.execute(friendships.delete())
    FriendRequest.query.delete()
    User.query.delete()
    db.session.commit()

client = app.test_client()

# register two users
for u in [{'username':'alice','password':'password','full_name':'Alice'},
          {'username':'bob','password':'password','full_name':'Bob'}]:
    resp = client.post('/api/auth/register', json=u)
    print('register', u['username'], resp.status_code, resp.get_json())

# login as alice
resp = client.post('/api/auth/login', json={'username':'alice','password':'password'})
token_a = resp.get_json().get('access_token')
headers_a = {'Authorization': f'Bearer {token_a}'}

# login as bob
resp = client.post('/api/auth/login', json={'username':'bob','password':'password'})
token_b = resp.get_json().get('access_token')
headers_b = {'Authorization': f'Bearer {token_b}'}

# alice sends friend request to bob
resp = client.post('/api/friends/request', json={'receiver_id': 2}, headers=headers_a)
print('send request alice->bob', resp.status_code, resp.get_json())

# bob retrieves pending
resp = client.get('/api/friends/requests/pending', headers=headers_b)
print('bob pending', resp.status_code, resp.get_json())

# bob accepts first request
req_id = resp.get_json()['received'][0]['id']
resp = client.put(f'/api/friends/request/{req_id}/accept', headers=headers_b)
print('bob accept', resp.status_code, resp.get_json())

# alice list friends
resp = client.get('/api/friends', headers=headers_a)
print('alice friends list', resp.status_code, resp.get_json())

# create article with missing content
resp = client.post('/api/articles', json={'title':'','content':''}, headers=headers_a)
print('create empty article', resp.status_code, resp.get_json())

# create valid article
resp = client.post('/api/articles', json={'title':'Hello','content':'World'}, headers=headers_a)
print('create valid article', resp.status_code, resp.get_json())
