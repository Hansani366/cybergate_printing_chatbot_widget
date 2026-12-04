/*
 * Cybergate Printing chat widget (FR-001 to FR-006).
 * Add one line to any page of the website:
 *   <script src="https://ORDER-PAGE-HOST/widget.js" async></script>
 *
 * It adds a round chat button at the bottom right corner. The button opens the chat
 * in an iframe (/embed). The iframe stays loaded when the popup closes. So the chat
 * is not lost (FR-004). On a phone the popup fills the screen (FR-006). While it is
 * closed only the button covers the page (NFR-004). Plain JavaScript with no
 * libraries keeps the script far below 100 KB (NFR-006).
 *
 * The button and the iframe sit inside a Shadow DOM on one host element. The styles
 * of the website cannot reach them and their styles cannot reach the website.
 * Before this, rules such as `button {...}` or `iframe {...}` on a test website
 * changed the look of the widget. The chat itself stays in the iframe (NFR-023).
 */
(function () {
  if (window.__cpWidget) return;
  window.__cpWidget = true;

  var script = document.currentScript;
  var origin = new URL(script ? script.src : "/", window.location.href).origin;
  var brand = (script && script.getAttribute("data-color")) || "#0f4c75";
  var open = false;
  var frame = null;

  var css =
    // The host takes no inherited styles from the website (font, colour, line height)
    ":host{all:initial}" +
    ".cp-btn{margin:0;padding:0;font:inherit;line-height:0;position:fixed;right:20px;bottom:20px;z-index:2147483000;width:60px;height:60px;border-radius:50%;border:0;" +
    "background:" + brand + ";color:#fff;cursor:pointer;box-shadow:0 6px 20px rgba(0,0,0,.25);display:flex;align-items:center;justify-content:center}" +
    ".cp-btn:focus-visible{outline:3px solid #e8762b;outline-offset:3px}" +
    ".cp-pop{position:fixed;right:20px;bottom:92px;z-index:2147483001;width:380px;height:600px;max-height:calc(100vh - 112px);" +
    "margin:0;padding:0;border:0;border-radius:16px;overflow:hidden;box-shadow:0 12px 40px rgba(0,0,0,.25);background:#fff;display:none}" +
    ".cp-pop.cp-open{display:block}" +
    "@media (max-width:480px){.cp-pop{right:0;bottom:0;width:100vw;height:100%;max-height:none;border-radius:0}" +
    ".cp-btn.cp-hide{display:none}}";

  // One host element on the page. Everything else lives in its shadow root.
  var host = document.createElement("div");
  host.id = "cybergate-printing-chat";
  var root = host.attachShadow ? host.attachShadow({ mode: "open" }) : host;

  var style = document.createElement("style");
  style.textContent = css;
  root.appendChild(style);
  document.body.appendChild(host);

  var chatIcon =
    '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M4 5h16a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H9l-5 4v-4H4a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1z" fill="#fff"/></svg>';
  var closeIcon =
    '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/></svg>';

  var button = document.createElement("button");
  button.type = "button";
  button.className = "cp-btn";
  button.setAttribute("aria-label", "Open the printing order chat");
  button.innerHTML = chatIcon;
  root.appendChild(button);

  function setOpen(value) {
    open = value;
    if (open && !frame) {
      frame = document.createElement("iframe");
      frame.className = "cp-pop";
      frame.title = "Cybergate Printing order chat";
      frame.src = origin + "/embed";
      frame.allow = "clipboard-write";
      root.appendChild(frame);
    }
    if (frame) frame.classList.toggle("cp-open", open);
    button.classList.toggle("cp-hide", open);
    button.innerHTML = open ? closeIcon : chatIcon;
    button.setAttribute("aria-label", open ? "Close the printing order chat" : "Open the printing order chat");
    button.setAttribute("aria-expanded", String(open));
  }

  button.addEventListener("click", function () {
    setOpen(!open);
  });

  window.addEventListener("message", function (event) {
    if (event.origin !== origin) return;
    if (event.data && event.data.type === "cp-widget-close") setOpen(false);
  });
})();
