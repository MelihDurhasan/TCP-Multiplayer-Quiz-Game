import socket
import threading
import tkinter as tk
from tkinter import messagebox
import random

# ================= GLOBAL STATE =================

clients = {}
scores = {}
active_users = set()

all_questions = []
questions = []

answers = {}
answer_order = []

q_index = 0
correct_answer = ""
game_running = False
quiz_loaded = False

# ================= HELPER =================

def get_local_ip():
    try:
        return socket.gethostbyname(socket.gethostname())
    except:
        return "Unknown"

# ================= NETWORK HELPERS =================

def broadcast(msg):
    for c in clients.values():
        try:
            c.send((msg + "\n").encode())
        except:
            pass

def send_scoreboard():
    ordered = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    result = []
    prev_score = None
    rank = 0

    for i, (user, score) in enumerate(ordered):
        if score != prev_score:
            rank = i + 1
        result.append(f"{rank}.{user}:{score}")
        prev_score = score

    broadcast("SCOREBOARD|" + ",".join(result))

# ================= GAME LOGIC =================

def ask_question():
    global q_index, correct_answer

    if q_index >= len(questions):
        end_game()
        return

    q, a, b, c, corr = questions[q_index]
    correct_answer = corr
    broadcast(f"QUESTION|{q}|{a}|{b}|{c}")
    q_index += 1

def evaluate_answers():
    global answers, answer_order

    first_correct = None
    for u in answer_order:
        if answers[u] == correct_answer:
            first_correct = u
            break

    for u in answers:
        gained = 0
        if answers[u] == correct_answer:
            gained = 1
            if u == first_correct:
                gained += max(len(active_users) - 1, 0)

        scores[u] += gained
        try:
            clients[u].send(
                f"RESULT|{answers[u]}|{answers[u]==correct_answer}|{gained}\n".encode()
            )
        except:
            pass

    send_scoreboard()
    answers.clear()
    answer_order.clear()
    ask_question()

def end_game():
    global game_running, q_index

    send_scoreboard()
    broadcast("GAME_OVER")

    game_running = False

    for c in clients.values():
        try:
            c.close()
        except:
            pass

    clients.clear()
    scores.clear()
    active_users.clear()
    answers.clear()
    answer_order.clear()
    q_index = 0

    status_label.config(
        text=f"Server listening on port {port_entry.get()}",
        fg="green"
    )

# ================= CLIENT THREAD =================

def client_thread(conn, username):
    try:
        while True:
            data = conn.recv(1024).decode()
            if not data:
                break

            for line in data.strip().split("\n"):
                if line.startswith("ANSWER|") and game_running:
                    if username not in answers:
                        answers[username] = line.split("|")[1]
                        answer_order.append(username)

                    if len(answers) == len(active_users):
                        evaluate_answers()
    except:
        pass

    if username in active_users:
        active_users.remove(username)

    answers.pop(username, None)
    if username in answer_order:
        answer_order.remove(username)

    conn.close()

    if game_running:
        if len(active_users) < 2:
            end_game()
        elif len(answers) == len(active_users):
            evaluate_answers()

# ================= SERVER CONTROL =================

def start_server():
    port_text = port_entry.get().strip()
    if not port_text:
        messagebox.showerror("Error", "Port number is required")
        return

    try:
        port = int(port_text)
    except:
        messagebox.showerror("Error", "Invalid port number")
        return

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("", port))
    server.listen()

    ip_label.config(text=f"Server IP: {get_local_ip()}")
    status_label.config(
        text=f"Server listening on port {port}",
        fg="green"
    )

    def accept_loop():
        while True:
            conn, _ = server.accept()
            msg = conn.recv(1024).decode().strip()

            if game_running or not msg.startswith("JOIN|"):
                conn.send(b"JOIN_FAIL\n")
                conn.close()
                continue

            username = msg.split("|")[1]
            if username in clients:
                conn.send(b"JOIN_FAIL\n")
                conn.close()
                continue

            clients[username] = conn
            scores[username] = 0
            active_users.add(username)
            conn.send(b"JOIN_OK\n")

            threading.Thread(
                target=client_thread,
                args=(conn, username),
                daemon=True
            ).start()

    threading.Thread(target=accept_loop, daemon=True).start()

def start_game():
    global game_running, questions, q_index

    if not quiz_loaded:
        messagebox.showerror("Error", "Quiz not loaded")
        return

    if len(active_users) < 2:
        messagebox.showerror("Error", "Need at least 2 players")
        return

    try:
        n = int(q_count_entry.get())
    except:
        messagebox.showerror("Error", "Invalid question count")
        return

    send_scoreboard()  # initial scoreboard

    questions.clear()
    i = 0
    while n == 0 or len(questions) < n:
        questions.append(all_questions[i % len(all_questions)])
        i += 1
        if n != 0 and len(questions) == n:
            break

    random.shuffle(questions)

    q_index = 0
    game_running = True
    ask_question()

def load_questions():
    global quiz_loaded, all_questions

    path = quiz_entry.get().strip()
    if not path:
        messagebox.showerror("Error", "Quiz file path required")
        return

    try:
        with open(path, encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip()]

        all_questions.clear()
        i = 0
        while i < len(lines):
            q = lines[i]; i += 1
            a = lines[i].split("-",1)[1].strip(); i += 1
            b = lines[i].split("-",1)[1].strip(); i += 1
            c = lines[i].split("-",1)[1].strip(); i += 1
            corr = lines[i].split(":")[-1].strip().upper(); i += 1
            all_questions.append((q,a,b,c,corr))

        quiz_loaded = True

    except:
        quiz_loaded = False
        messagebox.showerror("Error", "Invalid quiz file")

# ================= GUI =================

root = tk.Tk()
root.title("CS408 Quiz Server")

tk.Label(root, text="Port").pack()
port_entry = tk.Entry(root)
port_entry.pack()

ip_label = tk.Label(root, text="Server IP: -")
ip_label.pack()

tk.Label(root, text="Quiz file path (full path)").pack()
quiz_entry = tk.Entry(root, width=40)
quiz_entry.pack()

tk.Button(root, text="Load Quiz", command=load_questions).pack()

tk.Label(root, text="Number of Questions").pack()
q_count_entry = tk.Entry(root)
q_count_entry.insert(0, "0")
q_count_entry.pack()

tk.Button(root, text="Start Server", command=start_server).pack()
tk.Button(root, text="Start Game", command=start_game).pack()

status_label = tk.Label(root, text="Server not started", fg="red")
status_label.pack()

root.mainloop()
