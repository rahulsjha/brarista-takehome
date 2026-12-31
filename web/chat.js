const messages = document.getElementById("messages");
const form = document.getElementById("form");
const input = document.getElementById("input");
const send = document.getElementById("send");

// What she has said so far. Fitbot asks questions now, so her answer must not arrive on its own.
const said = [];

function addBubble(text, kind) {
  const bubble = document.createElement("div");
  bubble.className = "bubble bubble--" + kind;
  bubble.textContent = text;
  messages.appendChild(bubble);
  messages.scrollTop = messages.scrollHeight;
  return bubble;
}

function addSizeCard(data) {
  const card = document.createElement("div");
  card.className = "size-card";
  card.dataset.testid = "size-card";
  const where = data.product_name ? " in " + data.product_name : "";
  const size = document.createElement("strong");
  size.textContent = data.size;
  card.append("Your size: ", size, where);
  messages.appendChild(card);
  messages.scrollTop = messages.scrollHeight;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text) return;

  addBubble(text, "shopper");
  input.value = "";
  send.disabled = true;
  const thinking = addBubble("Fitbot is thinking…", "bot");

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, history: said }),
    });
    const data = await response.json();
    thinking.remove();
    if (!response.ok) {
      addBubble(data.reply || "Something went wrong.", "error");
    } else {
      addBubble(data.reply, "bot");
      if (data.size) addSizeCard(data);
      said.push(text);
    }
  } catch (error) {
    thinking.remove();
    addBubble("Sorry, I couldn't connect. Please check your internet and try again.", "error");
  } finally {
    send.disabled = false;
    input.focus();
  }
});
