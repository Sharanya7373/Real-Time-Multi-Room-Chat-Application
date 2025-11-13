from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit, join_room, leave_room

app = Flask(__name__)
app.config['SECRET_KEY'] = 'my_secret_key'
socketio = SocketIO(app)

users = {}  # sid -> {username, room}

@app.route('/')
def index():
    return render_template('index.html')

def update_user_list(room):
    room_users = [info['username'] for info in users.values() if info['room'] == room]
    emit('user_list', {'users': room_users}, room=room)

@socketio.on('connect')
def handle_connect():
    print(f"Client {request.sid} connected.")

@socketio.on('join')
def handle_join(data):
    username = data.get('username')
    room = data.get('room', 'general')
    if not username:
        return
    users[request.sid] = {'username': username, 'room': room}
    join_room(room)
    print(f"{username} joined room '{room}'")
    emit('status', {'msg': f'{username} has joined the room.'}, room=room)
    update_user_list(room)

@socketio.on('message')
def handle_message(data):
    user_info = users.get(request.sid)
    if not user_info:
        return
    username = user_info['username']
    room = user_info['room']
    message = data.get('msg')
    print(f"[{room}] {username}: {message}")
    emit('message', {'username': username, 'msg': message}, room=room)

@socketio.on('typing')
def handle_typing(data):
    username = data.get('username')
    room = data.get('room')
    if username and room:
        emit('typing', {'username': username}, room=room, include_self=False)

@socketio.on('stop_typing')
def handle_stop_typing(data):
    room = data.get('room')
    if room:
        emit('stop_typing', {}, room=room, include_self=False)

@socketio.on('disconnect')
def handle_disconnect():
    user_info = users.get(request.sid)
    if not user_info:
        return
    username = user_info['username']
    room = user_info['room']
    print(f"Client {request.sid} ({username}) disconnected from room '{room}'")
    leave_room(room)
    emit('status', {'msg': f'{username} has left the room.'}, room=room)
    del users[request.sid]
    update_user_list(room)

if __name__ == '__main__':
    socketio.run(app, host="0.0.0.0", port=5001, debug=True, allow_unsafe_werkzeug=True)





