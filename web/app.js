const form = document.getElementById("form");
const errorBox = document.getElementById("error");
const result = document.getElementById("result");
const shortUrl = document.getElementById("short-url");
const clicks = document.getElementById("clicks");

let currentCode = null;

async function callApi(path, options) {
  const response = await fetch(window.API_BASE_URL + path, options);
  const body = await response.json();
  if (!response.ok) {
    throw new Error(body.error || "Something went wrong");
  }
  return body;
}

// Run an action and show its error message, if any
async function run(action) {
  errorBox.hidden = true;
  try {
    await action();
  } catch (error) {
    errorBox.textContent = error.message;
    errorBox.hidden = false;
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  run(async () => {
    const link = await callApi("/links", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: document.getElementById("url").value }),
    });
    currentCode = link.code;
    shortUrl.href = link.short_url;
    shortUrl.textContent = link.short_url;
    clicks.textContent = "0";
    result.hidden = false;
  });
});

document.getElementById("refresh").addEventListener("click", () => {
  run(async () => {
    const stats = await callApi(`/stats/${currentCode}`);
    clicks.textContent = stats.clicks;
  });
});
