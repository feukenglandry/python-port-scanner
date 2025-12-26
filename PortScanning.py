import argparse
import socket
from colorama import init, Fore
from threading import Thread, Lock
from queue import Queue

init(autoreset=True)

GREEN = Fore.GREEN
GRAY = Fore.LIGHTBLACK_EX

N_THREADS = 200

q = Queue()
print_lock = Lock()


def port_scan(host, port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1)
        s.connect((host, port))
    except socket.error:
        with print_lock:
            print(f"{GRAY}{host:15}:{port:5} closed", end="\r")
    else:
        with print_lock:
            print(f"{GREEN}{host:15}:{port:5} open")
    finally:
        s.close()


def scan_thread(host):
    while True:
        port = q.get()
        port_scan(host, port)
        q.task_done()


def main(host, ports):
    for _ in range(N_THREADS):
        t = Thread(target=scan_thread, args=(host,), daemon=True)
        t.start()

    for port in ports:
        q.put(port)

    q.join()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Multithreaded TCP Port Scanner")
    parser.add_argument("host", help="Target host")
    parser.add_argument("-p", "--ports", default="1-65535")

    args = parser.parse_args()
    start_port, end_port = map(int, args.ports.split("-"))
    ports = range(start_port, end_port + 1)

    print(f"\nScanning {args.host} from {start_port} to {end_port}\n")
    main(args.host, ports)
