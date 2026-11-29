// copy buttons on code blocks (handoff commands), and highlight the TOC entry in view
document.querySelectorAll("pre").forEach(pre => {
  const b = document.createElement("button");
  b.className = "copy"; b.type = "button"; b.textContent = "Copy";
  b.onclick = () => {
    const done = () => { b.textContent = "Copied"; setTimeout(() => b.textContent = "Copy", 1200); };
    try { navigator.clipboard.writeText(pre.innerText.replace(/Copy(ed)?$/, "").trim()).then(done, () => {}); } catch (e) {}
  };
  pre.appendChild(b);
});
const links = [...document.querySelectorAll(".toc a")];
if ("IntersectionObserver" in window) {
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    const h = e.target.querySelector("h2");
    links.forEach(a => a.classList.toggle("on", h && a.getAttribute("href") === "#" + h.id));
  }), { rootMargin: "0px 0px -70% 0px" });
  document.querySelectorAll("main section").forEach(s => io.observe(s));
}
