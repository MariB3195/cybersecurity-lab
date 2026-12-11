import socket

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("127.0.0.1", 5678))
server.listen(1)

print("Server in ascolto su localhost:5678...")

conn, addr = server.accept()

print("Connessione ricevuta da:", addr)

data = conn.recv(1024)
print("Messaggio ricevuto:", data.decode("utf-8"))

conn.close()
server.close()
