import socket
import json
import threading

HOST = "0.0.0.0"
PORT = 5555

rooms = {}  # room_code -> set of (username, socket)

def handle_client(client):
    username = None
    room = None
    try:
        while True:
            data = client.recv(4096)
            if not data:
                break
            msg = json.loads(data.decode())

            if msg.get("type") == "join":
                username = msg["username"]
                room = msg["room"]
                if room not in rooms:
                    rooms[room] = set()
                rooms[room].add((username, client))
                broadcast_user_list(room)

            elif msg.get("type") == "grid":
                # Forward to everyone in the room
                if room and room in rooms:
                    payload = json.dumps(msg).encode()
                    for _, sock in list(rooms[room]):
                        try:
                            sock.sendall(payload)
                        except:
                            pass
    except:
        pass
    finally:
        if room and username and room in rooms:
            rooms[room] = {(u, s) for u, s in rooms[room] if s != client}
            broadcast_user_list(room)
        client.close()

def broadcast_user_list(room):
    if room not in rooms:
        return
    users = [u for u, _ in rooms[room]]
    payload = json.dumps({"type": "user-list", "users": users}).encode()
    for _, sock in list(rooms[room]):
        try:
            sock.sendall(payload)
        except:
            pass

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(50)
    print(f"Vision Grid relay running on port {PORT}")
    while True:
        client, addr = server.accept()
        threading.Thread(target=handle_client, args=(client,), daemon=True).start()

if __name__ == "__main__":
    main()
