import socket
import threading
import struct

def receive_messages(sock):
    while True:
        try:
            # 读取包头（2字节长度）
            header = sock.recv(2)
            if not header:
                break
            length = struct.unpack("!H", header)[0]
            # 读取包体
            data = sock.recv(length)
            print(f"\nReceived: {data.decode('utf-8')}\n> ", end="")
        except (ConnectionResetError, BrokenPipeError):
            break
    print("Disconnected from server")

def send_messages(sock):
    while True:
        try:
            message = input("> ")
            if message.lower() == "exit":
                break
            # 编码并发送数据
            data = message.encode("utf-8")
            header = struct.pack("!H", len(data))
            sock.send(header + data)
        except (ConnectionResetError, BrokenPipeError):
            break
    sock.close()

if __name__ == "__main__":
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(("cn-hb-sy-3.lcf.im", 12460))
    print("Connected to server")

    # 启动接收线程
    recv_thread = threading.Thread(target=receive_messages, args=(sock,), daemon=True)
    recv_thread.start()

    # 发送消息
    send_messages(sock)
    print("Connection closed")
