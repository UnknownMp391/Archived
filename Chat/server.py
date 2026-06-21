import socket
import threading
import selectors
import struct
import queue
import asyncio

# -------------------- 全局变量和数据结构 --------------------
conn_lock = threading.Lock()          # 连接列表的锁
connections = []                     # 所有连接的列表
recv_queue = queue.Queue()           # 全局接收队列（存放待处理的数据包）
send_queue = queue.Queue()           # 全局发送队列（存放待发送的数据包）
selector = selectors.DefaultSelector()

class Connection:
    def __init__(self, sock, addr):
        self.sock = sock             # Socket 对象
        self.addr = addr             # 客户端地址
        self.buffer = b""            # 接收数据的缓冲区

# -------------------- 主线程：接受连接 --------------------
def accept_connections(server_sock):
    while True:
        try:
            # 设置超时时间，防止永久阻塞
            server_sock.settimeout(1)
            conn, addr = server_sock.accept()
            print(f"Accepted connection from {addr}")
            with conn_lock:
                # 创建 Connection 对象并注册到 selector
                connection = Connection(conn, addr)
                connections.append(connection)
                selector.register(conn, selectors.EVENT_READ, data=connection)
        except socket.timeout:
            continue
        except Exception as e:
            print(f"Error accepting connection: {e}")
            break

# -------------------- 接受线程：使用 selector 读取数据 --------------------
def recv_thread():
    while True:
        events = selector.select(timeout=1)
        for key, mask in events:
            conn = key.fileobj
            data = key.data
            try:
                # 读取数据
                chunk = conn.recv(4096)
                if not chunk:
                    close_connection(data)
                    continue
                data.buffer += chunk
                while True:
                    if len(data.buffer) < 2:
                        break
                    # 解析数据包长度
                    length = struct.unpack("!H", data.buffer[:2])[0]
                    if len(data.buffer) < 2 + length:
                        break
                    # 提取完整数据包
                    packet = data.buffer[2 : 2 + length]
                    data.buffer = data.buffer[2 + length :]
                    if length == 65535:
                        # 继续读取后续数据（分片）
                        continue
                    else:
                        # 将数据包放入全局接收队列
                        recv_queue.put((data, packet))
            except (ConnectionResetError, BrokenPipeError):
                close_connection(data)

# -------------------- 发送线程：处理分包并发送数据 --------------------
def send_thread():
    while True:
        # 从全局发送队列获取数据
        conn, packet = send_queue.get()
        try:
            # 处理长度大于 65535 的分包
            max_length = 65535
            for i in range(0, len(packet), max_length):
                chunk = packet[i : i + max_length]
                header = struct.pack("!H", len(chunk))
                conn.sock.send(header + chunk)
        except (ConnectionResetError, BrokenPipeError):
            close_connection(conn)

# -------------------- 处理线程：协程广播数据 --------------------
async def process_packets():
    while True:
        # 从全局接收队列获取数据包
        sender, packet = recv_queue.get()
        # 广播给其他连接
        with conn_lock:
            for conn in connections:
                send_queue.put((conn, packet))

# -------------------- 关闭连接 --------------------
def close_connection(conn):
    with conn_lock:
        if conn in connections:
            connections.remove(conn)
    selector.unregister(conn.sock)
    conn.sock.close()
    print(f"Connection {conn.addr} closed")

# -------------------- 启动服务器 --------------------
if __name__ == "__main__":
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.bind(("localhost", 12345))
    server_sock.listen(5)

    # 启动主线程（接受连接）
    accept_thread = threading.Thread(target=accept_connections, args=(server_sock,), daemon=True)
    #accept_thread.start()

    # 启动接受线程（读取数据）
    recv_thread = threading.Thread(target=recv_thread, daemon=True)
    recv_thread.start()

    # 启动发送线程（发送数据）
    send_thread = threading.Thread(target=send_thread, daemon=True)
    send_thread.start()

    # 启动处理线程（协程广播）
    async def run_process():
        await process_packets()
    process_loop = asyncio.new_event_loop()
    process_thread = threading.Thread(target=process_loop.run_forever, daemon=True)
    process_thread.start()
    asyncio.run_coroutine_threadsafe(run_process(), process_loop)

    # 主线程保持运行
    try:
        accept_connections(server_sock)
    except KeyboardInterrupt:
        print("Server shutdown")
