// Load the Discord panel only after the visitor asks for it.
document.querySelectorAll("[data-discord]").forEach((box) => {
  box.querySelector("button").addEventListener("click", () => {
    const frame = document.createElement("iframe");
    frame.src = `https://discord.com/widget?id=${box.dataset.discord}&theme=dark`;
    frame.title = "Virtlantis on Discord";
    frame.sandbox = "allow-popups allow-popups-to-escape-sandbox allow-same-origin allow-scripts";
    box.classList.add("on");
    box.replaceChildren(frame);
  });
});
