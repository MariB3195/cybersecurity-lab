import socket

if __name__ == "__main__":

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    client.connect(("127.0.0.1", 5678))

    message = "ciao"

    client.send(message.encode("utf-8"))

    print("Messaggio inviato!")

    client.close()

