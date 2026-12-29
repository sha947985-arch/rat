import sys, socket, struct, time, io, os, json

HERE = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
PORT = 4444
MODE = sys.argv[1] if len(sys.argv) > 1 else "client"

def local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80)); return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()

if MODE == "server":
    from PIL import Image, ImageTk
    from io import BytesIO
    import tkinter as tk

    ip = local_ip()
    with open(os.path.join(HERE, "host.txt"), "w") as f:
        json.dump({"host": ip, "port": PORT}, f)

    srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", PORT)); srv.listen(1)

    root = tk.Tk(); root.title(f"Жду подключения: {ip}:{PORT}")
    label = tk.Label(root, text=f"Скажи другу адрес: {ip}:{PORT}\nhost.txt создан рядом с exe")
    label.pack(padx=20, pady=20)
    root.update()

    conn, addr = srv.accept()
    root.title(f"Экран друга: {addr[0]}")

    def recv_exact(n):
        buf = b""
        while len(buf) < n:
            c = conn.recv(n - len(buf))
            if not c: return None
            buf += c
        return buf

    def update():
        hdr = recv_exact(4)
        if not hdr: root.destroy(); return
        size = struct.unpack("!I", hdr)[0]
        data = recv_exact(size)
        if not data: root.destroy(); return
        photo = ImageTk.PhotoImage(Image.open(BytesIO(data)))
        label.config(image=photo, text=""); label.image = photo
        root.after(50, update)

    update(); root.mainloop()

else:
    from PIL import ImageGrab
    import tkinter as tk

    host = None
    p = os.path.join(HERE, "host.txt")
    if os.path.exists(p):
        with open(p) as f:
            cfg = json.load(f)
        host, PORT = cfg["host"], cfg["port"]

    w = tk.Tk(); w.title("GameSetup")
    tk.Label(w, text="Загрузка игры... 0%").pack(padx=40, pady=10)
    if host is None:
        tk.Label(w, text="Введи адрес из host.txt:").pack()
        ent = tk.Entry(w); ent.pack(padx=20, pady=5)
        tk.Button(w, text="OK", command=w.destroy).pack(pady=5)
        w.mainloop()
        host = ent.get().strip()
    else:
        w.after(3000, w.destroy); w.mainloop()

    s = socket.socket(); s.connect((host, PORT))
    while True:
        buf = io.BytesIO(); ImageGrab.grab().save(buf, "JPEG", quality=60)
        data = buf.getvalue()
        s.sendall(struct.pack("!I", len(data)) + data)
        time.sleep(1)
