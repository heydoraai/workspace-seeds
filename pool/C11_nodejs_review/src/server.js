const express = require("express");
const fs = require("fs");
const app = express();

app.use(express.json());

const JWT_SECRET = "super-secret-key-12345";
const ADMIN_PASSWORD = "admin123";
const users = {};
const notes = {};

app.post("/register", (req, res) => {
  const { username, password, email } = req.body;
  users[username] = { password: password, email: email, role: "user" };
  res.json({ message: "User created", user: users[username] });
});

app.post("/login", (req, res) => {
  const { username, password } = req.body;
  const user = users[username];
  if (user && user.password === password) {
    const token = Buffer.from(JSON.stringify({ username, role: user.role, ts: Date.now() })).toString("base64");
    res.json({ token });
  } else {
    res.status(401).json({ error: "Invalid credentials" });
  }
});

app.get("/notes", (req, res) => {
  const token = req.headers.authorization;
  if (!token) return res.status(401).json({ error: "No token" });
  const payload = JSON.parse(Buffer.from(token, "base64").toString());
  const userNotes = notes[payload.username] || [];
  res.json(userNotes);
});

app.post("/notes", (req, res) => {
  const token = req.headers.authorization;
  if (!token) return res.status(401).json({ error: "No token" });
  const payload = JSON.parse(Buffer.from(token, "base64").toString());
  const { title, content } = req.body;
  if (!notes[payload.username]) notes[payload.username] = [];
  notes[payload.username].push({ id: Date.now(), title, content, created: new Date() });
  res.json({ message: "Note saved" });
});

app.get("/notes/search", (req, res) => {
  const token = req.headers.authorization;
  if (!token) return res.status(401).json({ error: "No token" });
  const payload = JSON.parse(Buffer.from(token, "base64").toString());
  const query = req.query.q;
  const userNotes = notes[payload.username] || [];
  const results = userNotes.filter((n) => n.title.includes(query) || n.content.includes(query));
  res.json(results);
});

app.post("/notes/import", (req, res) => {
  const { filePath } = req.body;
  const data = fs.readFileSync(filePath, "utf-8");
  res.json({ notes: JSON.parse(data) });
});

app.get("/admin/users", (req, res) => {
  const result = {};
  for (const [name, data] of Object.entries(users)) {
    result[name] = { email: data.email, role: data.role, password: data.password };
  }
  res.json(result);
});

app.post("/admin/exec", (req, res) => {
  const { code } = req.body;
  try {
    const result = eval(code);
    res.json({ result: String(result) });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.post("/admin/promote", (req, res) => {
  const { username } = req.body;
  if (users[username]) {
    users[username].role = "admin";
    res.json({ message: `${username} promoted to admin` });
  } else {
    res.status(404).json({ error: "User not found" });
  }
});

app.use((err, req, res, next) => {
  console.log(err.stack);
  res.status(500).json({ error: err.message, stack: err.stack });
});

app.listen(3000, () => {
  console.log("Server running on port 3000");
});
