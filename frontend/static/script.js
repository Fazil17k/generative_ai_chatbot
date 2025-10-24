const chatBox = document.getElementById("chat-box");

function appendMessage(text, cls){
  const div = document.createElement("div");
  div.className = `message ${cls}`;
  div.innerText = text;
  chatBox.appendChild(div);
  chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage(){
  const input = document.getElementById("message");
  const text = input.value.trim();
  if(!text) return false;
  appendMessage(text, "user");
  input.value = "";
  appendMessage("...thinking", "bot");
  try {
    const res = await fetch("/send", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({message: text})
    });
    const data = await res.json();
    // remove thinking
    const last = chatBox.lastChild;
    if(last && last.innerText === "...thinking") last.remove();
    if(data.reply) appendMessage(data.reply, "bot");
    else appendMessage("No reply from server", "bot");
  } catch (err) {
    const last = chatBox.lastChild;
    if(last && last.innerText === "...thinking") last.remove();
    appendMessage("Network error: " + err, "bot");
  }
  return false;
}
