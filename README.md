# TCP Multiplayer Quiz Game

Sabancı University – CS408 Computer Networks  
Umut Köprülü   
Melih Durhasan

This project implements a simple **multiplayer quiz game using TCP socket programming in Python**.  
The system follows a **client–server architecture**, where a central server manages the quiz and multiple clients can connect and compete in real time.

---

## Project Overview

The server loads quiz questions from a text file and coordinates the entire game session.  
Clients connect to the server, receive questions, submit answers, and view the live scoreboard.

The system demonstrates several networking and programming concepts:

- TCP socket communication
- Client–server architecture
- Multi-threaded server handling multiple clients
- Custom application-layer protocol
- Real-time scoreboard updates
- GUI interfaces built with Tkinter

---

## Project Structure

server.py  
client.py  
quiz_qa.txt  
README.md

- **server.py** → quiz server that hosts the game  
- **client.py** → player application used to connect and answer questions  
- **quiz_qa.txt** → text file containing quiz questions and answers  

---

## Game Features

- Multiple players can join the same quiz session
- Real-time question broadcasting
- Scoreboard updates after each question
- Bonus points for the **first correct answer**
- Simple graphical interfaces for both server and client

---

## Scoring Rules

- Correct answer: **+1 point**
- First correct answer: **+1 plus bonus points based on other players**
- Wrong answer: **0 points**

Example:

If 4 players are active and you are the first correct responder:

1 + (4 − 1) = **4 points**

---

## Quiz File Format

Questions are loaded from `quiz_qa.txt`.

Example format:

Question text  
A - option one  
B - option two  
C - option three  
Answer: A  

Each question must follow this structure.

---

## How to Run

### 1. Start the Server

Run the server:

```
python server.py
```

Then in the server interface:

1. Enter a port number (example: **5000**)
2. Provide the full path of the quiz file (`quiz_qa.txt`)
3. Click **Load Quiz**
4. Click **Start Server**
5. Set number of questions (`0` uses every question in the file once)
6. Click **Start Game**

At least **two players** are required to start the game.

---

### 2. Start Clients

Run the client program:

```
python client.py
```

Then:

1. Enter server IP and port
2. Enter a username
3. Connect to the server
4. Answer questions using **A / B / C**

---

## Communication Protocol (Simplified)

Client → Server messages:

- `JOIN|username`
- `ANSWER|A`

Server → Client messages:

- `JOIN_OK`
- `QUESTION|...`
- `RESULT|...`
- `SCOREBOARD|...`
- `GAME_OVER`

---

## Technologies Used

- Python 3
- TCP sockets
- Threading
- Tkinter (GUI)

---

## Skills Demonstrated

- Network programming with TCP sockets
- Client–server system design
- Multi-threaded server implementation
- Custom communication protocol design
- Real-time multiplayer application logic
- GUI development with Tkinter

---

## Contributions

This was a two-person project. [Umut Köprülü](https://github.com/UmutKoprulu) and [Melih Durhasan](https://github.com/MelihDurhasan) worked on it together and shared the work equally across:

- Server and game logic
- Client application
- Communication protocol
- Tkinter interfaces

The original code was uploaded from Umut's account, so the commit history does not reflect how the work was shared.

---

## Original Repository

https://github.com/UmutKoprulu/TCP-Multiplayer-Quiz-Game

---

## Author

Umut Köprülü  
Melih Durhasan

Sabancı University – Computer Engineering
