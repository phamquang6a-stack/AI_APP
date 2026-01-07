let currentUser = null;

function loadChat(userId) {
  currentUser = userId;
  fetch(`/api/messages/${userId}`)
    .then(r => r.json())
    .then(showMessages);
}

function showMessages(msgs) {
  const box = document.getElementById("messages");
  box.innerHTML = "";
  msgs.forEach(m => {
    const div = document.createElement("div");
    div.className = "msg " + m.role;
    div.innerText = m.text;
    box.appendChild(div);
  });
}

function setMode(mode) {
  if (!currentUser) return;
  fetch("/api/mode", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({user_id: currentUser, mode})
  });
}

// auto refresh mỗi 3s
setInterval(() => {
  if (currentUser) loadChat(currentUser);
}, 3000);
