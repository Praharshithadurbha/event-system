from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

# ---------- DB ----------
def init_db():
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            event TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------- HOME ----------
@app.route('/')
def home():
    return """
    <html>
    <head>
        <title>evenTra</title>

        <style>
            body {
                margin: 0;
                font-family: 'Segoe UI';
                background: #050d0c;
                color: #ccffe6;
            }

            .navbar {
                display: flex;
                align-items: center;
                padding: 20px 40px;
                background: #071412;
                box-shadow: 0 0 20px rgba(0,255,150,0.2);
            }

            .logo {
                width: 250px;
                filter: drop-shadow(0 0 25px rgba(0,255,150,0.5));
            }

            .ai-btn {
                margin-left: auto;
                padding: 10px 18px;
                background: transparent;
                border: 1px solid #00ff9f;
                color: #00ff9f;
                border-radius: 10px;
                cursor: pointer;
            }

            .container {
                display: flex;
                justify-content: center;
                align-items: center;
                height: calc(100vh - 120px);
            }

            .card {
                background: #0f1f1c;
                padding: 40px;
                border-radius: 24px;
                width: 350px;
                box-shadow: 0 0 60px rgba(0,255,159,0.4);
            }

            h1 {
                text-align: center;
                color: #00ff9f;
            }

            input {
                width: 100%;
                padding: 14px;
                margin: 12px 0;
                border-radius: 14px;
                border: none;
                background: #050d0c;
                color: #ccffe6;
            }

            button {
                width: 100%;
                padding: 14px;
                background: linear-gradient(135deg, #00ff9f, #00e68a);
                border: none;
                border-radius: 14px;
                cursor: pointer;
                font-weight: bold;
            }

            a {
                display: block;
                text-align: center;
                margin-top: 18px;
                color: #00e68a;
                text-decoration: none;
            }

            .popup {
                position: fixed;
                top: 20px;
                right: 20px;
                background: #00ff9f;
                color: #003d2e;
                padding: 15px 25px;
                border-radius: 12px;
                display: none;
                font-weight: bold;
            }

            #aiBox {
                position: fixed;
                bottom: 20px;
                right: 20px;
                background: #0f1f1c;
                padding: 20px;
                border-radius: 16px;
                display: none;
                width: 260px;
            }
        </style>
    </head>

    <body>

        <div class="navbar">
            <a href="/"><img src="/static/logo.png" class="logo"></a>
            <button class="ai-btn" onclick="getSuggestions()">✨ Discover Events</button>
        </div>

        <div class="container">
            <div class="card">
                <h1>Track Your Moment</h1>

                <form id="form">
                    <input name="name" placeholder="Name" required>
                    <input name="email" placeholder="Email" required>
                    <input name="event" placeholder="Event" required>
                    <button type="submit">Submit</button>
                </form>

                <a href="/data">View Records</a>
            </div>
        </div>

        <div id="popup" class="popup">Saved ✨</div>

        <div id="aiBox">
            <h3 style="color:#00ff9f;">Suggested Events</h3>
            <ul id="aiList"></ul>
        </div>

        <script>
            document.getElementById('form').addEventListener('submit', async (e) => {
                e.preventDefault();

                const formData = new FormData(e.target);

                await fetch('/submit', {
                    method: 'POST',
                    body: formData
                });

                document.getElementById('popup').style.display = 'block';
                e.target.reset();

                setTimeout(() => {
                    document.getElementById('popup').style.display = 'none';
                }, 2000);
            });

            function getSuggestions() {
                const suggestions = [
                    "Hackathon", "NGO Drive", "Startup Event",
                    "Tech Fest", "Women in Tech", "Workshop"
                ];

                let list = document.getElementById("aiList");
                list.innerHTML = "";

                suggestions.slice(0,4).forEach(item => {
                    let li = document.createElement("li");
                    li.innerText = item;
                    list.appendChild(li);
                });

                document.getElementById("aiBox").style.display = "block";
            }
        </script>

    </body>
    </html>
    """

# ---------- SUBMIT ----------
@app.route('/submit', methods=['POST'])
def submit():
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (name, email, event) VALUES (?, ?, ?)",
                   (request.form['name'], request.form['email'], request.form['event']))
    conn.commit()
    conn.close()
    return '', 204

# ---------- DELETE ----------
@app.route('/delete/<int:id>', methods=['DELETE'])
def delete(id):
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return '', 204

# ---------- DATA ----------
@app.route('/data')
def data():
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    rows = cursor.execute("SELECT * FROM users").fetchall()
    conn.close()

    table = ""
    for r in rows:
        table += f"""
        <tr id="row-{r[0]}">
            <td>{r[0]}</td>
            <td>{r[1]}</td>
            <td>{r[2]}</td>
            <td>{r[3]}</td>
            <td><button onclick="deleteRow({r[0]})">Delete</button></td>
        </tr>
        """

    return f"""
    <html>
    <head>
        <style>
            body {{
                background: #050d0c;
                color: #ccffe6;
                font-family: 'Segoe UI';
                padding: 40px;
            }}

            table {{
                width: 100%;
                background: #0f1f1c;
                border-collapse: collapse;
            }}

            th {{
                background: #00ff9f;
                color: black;
                padding: 12px;
            }}

            td {{
                padding: 12px;
            }}

            button {{
                background: red;
                border: none;
                padding: 8px;
                border-radius: 6px;
                color: white;
                cursor: pointer;
            }}
        </style>
    </head>

    <body>

        <h2>All Events</h2>

        <table>
            <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Email</th>
                <th>Event</th>
                <th>Action</th>
            </tr>
            {table}
        </table>

        <script>
            async function deleteRow(id) {{
                await fetch('/delete/' + id, {{
                    method: 'DELETE'
                }});
                document.getElementById('row-' + id).remove();
            }}
        </script>

    </body>
    </html>
    """

# ---------- RUN ----------
if __name__ == '__main__':
    app.run(debug=True)