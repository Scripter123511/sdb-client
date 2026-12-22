import socket
import struct
import sys

PORT = 26101
MAX_DATA = 4096

CMD_CNXN = int.from_bytes(b"CNXN", "little")
CMD_OPEN = int.from_bytes(b"OPEN", "little")
CMD_OKAY = int.from_bytes(b"OKAY", "little")
CMD_WRTE = int.from_bytes(b"WRTE", "little")
CMD_CLSE = int.from_bytes(b"CLSE", "little")

__all__ = ["PORT", "MAX_DATA", "to_service", "run_command", "main"]


def send_packet(sock, cmd, arg0, arg1, data=b""):
    checksum = sum(data) & 0xFFFFFFFF
    magic = cmd ^ 0xFFFFFFFF
    header = struct.pack("<IIIIII", cmd, arg0, arg1, len(data), checksum, magic)
    sock.sendall(header + data)


def recv_exact(sock, n):
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise EOFError("Verbinding gesloten door tv")
        buf.extend(chunk)
    return bytes(buf)


def recv_packet(sock):
    header = recv_exact(sock, 24)
    cmd, arg0, arg1, length, _checksum, _magic = struct.unpack("<IIIIII", header)
    data = recv_exact(sock, length) if length else b""
    return cmd, arg0, arg1, data


def to_service(user_input):
    cleaned = user_input.strip()
    if not cleaned:
        raise ValueError("Commando mag niet leeg zijn")

    parts = cleaned.split(None, 1)
    head = parts[0].lower()
    rest = parts[1] if len(parts) > 1 else ""

    if head == "capability":
        return "capability:"
    if head == "root":
        return f"root:{rest or 'on'}"
    if head == "shell":
        return f"shell:{rest}"
    if ":" in cleaned:
        return cleaned
    return f"shell:{cleaned}"


def run_command(ip, user_input, port=PORT, timeout=10):
    with socket.create_connection((ip, port), timeout=timeout) as sock:
        send_packet(sock, CMD_CNXN, 0x01000000, MAX_DATA, b"host::\x00")
        cmd, _a0, _a1, banner = recv_packet(sock)
        if cmd != CMD_CNXN:
            return f"Onverwacht antwoord op CNXN: {cmd:#x} {banner!r}"

        if user_input.strip().lower() in ("device", "devices"):
            return banner.rstrip(b"\x00").decode("utf-8", errors="replace")

        service = to_service(user_input).encode("utf-8") + b"\x00"
        local_id = 1
        send_packet(sock, CMD_OPEN, local_id, 0, service)

        remote_id = None
        output = bytearray()
        while True:
            try:
                cmd, arg0, arg1, data = recv_packet(sock)
            except (EOFError, socket.timeout):
                break

            if cmd == CMD_OKAY:
                remote_id = arg0
            elif cmd == CMD_WRTE:
                output.extend(data)
                if remote_id is None:
                    remote_id = arg0
                send_packet(sock, CMD_OKAY, local_id, remote_id)
            elif cmd == CMD_CLSE:
                if remote_id is not None:
                    send_packet(sock, CMD_CLSE, local_id, remote_id)
                break

        return output.decode("utf-8", errors="replace").strip() or "(geen uitvoer)"


def main():
    if len(sys.argv) < 2:
        print("Gebruik: python3 sdb_client.py <tv-ip> [commando]")
        sys.exit(1)

    ip = sys.argv[1]
    if len(sys.argv) > 2:
        print(run_command(ip, " ".join(sys.argv[2:])))
        return

    while True:
        try:
            line = input("tizen$ ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            continue
        if line in ("exit", "quit"):
            break
        try:
            print(run_command(ip, line))
        except Exception as exc:
            print(f"Fout: {exc}")


if __name__ == "__main__":
    main()

