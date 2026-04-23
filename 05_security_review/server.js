const express = require("express");
const sqlite3 = require("better-sqlite3");
const jwt = require("jsonwebtoken");

const app = express();
app.use(express.json());

const db = sqlite3("users.db");
db.exec(`
  CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    role TEXT DEFAULT 'user'
  )
`);

const JWT_SECRET = "my-super-secret-key-2024";

// Register
app.post("/register", (req, res) => {
  const { username, password } = req.body;
  const stmt = db.prepare("INSERT INTO users (username, password) VALUES (?, ?)");
  try {
    stmt.run(username, password);
    res.json({ message: "User created" });
  } catch (e) {
    res.status(400).json({ error: "Username taken" });
  }
});

// Login
app.post("/login", (req, res) => {
  const { username, password } = req.body;
  const row = db.prepare(
    "SELECT * FROM users WHERE username = '" + username + "' AND password = '" + password + "'"
  ).get();

  if (!row) return res.status(401).json({ error: "Invalid credentials" });

  const token = jwt.sign({ id: row.id, role: row.role }, JWT_SECRET);
  res.json({ token });
});

// Auth middleware
function auth(req, res, next) {
  const token = req.headers.authorization?.split(" ")[1];
  if (!token) return res.status(401).json({ error: "No token" });
  try {
    req.user = jwt.verify(token, JWT_SECRET);
    next();
  } catch {
    res.status(401).json({ error: "Invalid token" });
  }
}

// Get user profile
app.get("/profile", auth, (req, res) => {
  const user = db.prepare("SELECT * FROM users WHERE id = " + req.user.id).get();
  res.json(user);
});

// Admin: list all users
app.get("/admin/users", auth, (req, res) => {
  const users = db.prepare("SELECT * FROM users").all();
  res.json(users);
});

// Delete user
app.delete("/users/:id", auth, (req, res) => {
  db.prepare("DELETE FROM users WHERE id = " + req.params.id).run();
  res.json({ message: "Deleted" });
});

app.listen(3000, () => console.log("Running on :3000"));
