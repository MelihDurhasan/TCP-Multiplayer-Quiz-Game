import socket
import threading
import tkinter as tk
from tkinter import messagebox

# Global
sock = None
connected = False
question_active = False,

# Network
def listen():
    buffer = ""
    while connected:
        try:
            data = sock.recv(1024).decode()
            if not data:
                break
            buffer += data
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                root.after(0, handle_msg, line.strip())
        except:
            break
    log("Disconnected from server.")

def send(msg):
    try:
        sock.send((msg + "\n").encode())
    except:
        pass

# Protocol
def handle_msg(msg):
    global question_active
    log(msg)

    if msg.startswith("QUESTION|"):
        _, q, a, b, c = msg.split("|")
        question_label.config(text=q)

        selected.set("")
        rb_a.config(text="A - " + a, value="A")
        rb_b.config(text="B - " + b, value="B")
        rb_c.config(text="C - " + c, value="C")

        submit_btn.config(state="normal")
        question_active = True

    elif msg.startswith("RESULT|"):
        submit_btn.config(state="disabled")
        question_active = False

    elif msg.startswith("GAME_OVER"):
        submit_btn.config(state="disabled")
        question_active = False

#UI Act
def connect():
    global sock, connected

    if connected:
        return

    ip = ip_entry.get().strip()
    port = port_entry.get().strip()
    username = user_entry.get().strip()

    if not ip or not port or not username:
        messagebox.showerror("Error", "IP, Port and Username are required")
        return

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((ip, int(port)))
        sock.send(f"JOIN|{username}\n".encode())

        reply = sock.recv(1024).decode().strip()
        if reply != "JOIN_OK":
            messagebox.showerror("Error", "Join rejected")
            sock.close()
            return

        connected = True
        connect_btn.config(state="disabled")
        disconnect_btn.config(state="normal")
        log("Connected")

        threading.Thread(target=listen, daemon=True).start()

    except:
        messagebox.showerror("Error", "Connection failed")

def submit():
    global question_active
    if not question_active:
        return
    if selected.get() == "":
        messagebox.showwarning("Warning", "Select an answer first")
        return
    send("ANSWER|" + selected.get())
    submit_btn.config(state="disabled")
    question_active = False

def disconnect():
    global connected
    if connected:
        connected = False
        try:
            sock.close()
        except:
            pass
        log("Disconnected manually")
        disconnect_btn.config(state="disabled")

def log(msg):
    log_box.insert(tk.END, msg)
    log_box.yview(tk.END)
#Uı
root = tk.Tk()
root.title("CS408 Quiz Client")
selected = tk.StringVar()

tk.Label(root, text="Server IP").pack()
ip_entry = tk.Entry(root)
ip_entry.pack()

tk.Label(root, text="Port").pack()
port_entry = tk.Entry(root)
port_entry.pack()

tk.Label(root, text="Username").pack()
user_entry = tk.Entry(root)
user_entry.pack()

connect_btn = tk.Button(root, text="Connect", command=connect)
connect_btn.pack(pady=5)

disconnect_btn = tk.Button(root, text="Disconnect", command=disconnect, state="disabled")
disconnect_btn.pack(pady=2)

question_label = tk.Label(root, text="Waiting...")
question_label.pack(pady=5)

rb_a = tk.Radiobutton(root, variable=selected)
rb_b = tk.Radiobutton(root, variable=selected)
rb_c = tk.Radiobutton(root, variable=selected)

rb_a.pack(anchor="w")
rb_b.pack(anchor="w")
rb_c.pack(anchor="w")

submit_btn = tk.Button(root, text="Submit Answer", command=submit, state="disabled")
submit_btn.pack(pady=5)

log_box = tk.Listbox(root, height=10)
log_box.pack(fill="both", expand=True)

root.mainloop()
