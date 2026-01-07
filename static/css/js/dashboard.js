async function loadCustomers() {
    const res = await fetch("/dashboard/customers");
    const customers = await res.json();
    const box = document.getElementById("customer-list");
    box.innerHTML = "";

    customers.forEach(c => {
        const div = document.createElement("div");
        div.className = "customer";
        div.innerHTML = `
            <b>${c.name}</b>
            <small>${c.mode}</small>
            <button onclick="takeover('${c.id}')">Tôi tiếp quản</button>
            <button onclick="release('${c.id}')">AI xử lý</button>
        `;
        box.appendChild(div);
    });
}

async function takeover(id) {
    await fetch("/dashboard/takeover", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({user_id: id, mode: "human"})
    });
    loadCustomers();
}

async function release(id) {
    await fetch("/dashboard/takeover", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({user_id: id, mode: "ai"})
    });
    loadCustomers();
}

async function askAssistant() {
    const input = document.getElementById("assistant-input");
    const msg = input.value;
    if (!msg) return;

    addMsg(msg, "user");
    input.value = "";

    const res = await fetch("/dashboard/assistant", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({message: msg})
    });
    const data = await res.json();
    addMsg(data.reply, "ai");
}

function addMsg(text, sender) {
    const box = document.getElementById("assistant-chat");
    const div = document.createElement("div");
    div.className = `msg ${sender}`;
    div.innerText = text;
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
}

setInterval(loadCustomers, 3000);
loadCustomers();
