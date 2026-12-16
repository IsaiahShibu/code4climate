// The on-screen keyboard. Python sends the keys; this types them into Sabha's box.
const views = new WeakMap();   // remembers each keyboard between Streamlit reruns

export default function ({ data, parentElement }) {
  const $ = selector => parentElement.querySelector(selector);
  let view = views.get(parentElement);
  if (!view) views.set(parentElement, view = { open: false, page: null });
  const pages = new Map(data.pages), names = [...pages.keys()];
  if (!names.includes(view.page)) view.page = names[0];
  const panel = () => document.querySelector(".st-key-assistant-panel");
  const question = () => panel()?.querySelector('[data-testid="stChatInput"] textarea');

  // Put text into the question box the way a real keyboard would, so Streamlit notices.
  function write(change) {
    const box = question();
    if (!box) return;
    const [text, caret] = change(box.value, box.selectionStart ?? box.value.length, box.selectionEnd ?? box.value.length);
    if (box.maxLength > 0 && text.length > box.maxLength) return;
    Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, "value").set.call(box, text);
    box.dispatchEvent(new Event("input", { bubbles: true }));
    box.setSelectionRange(caret, caret);
  }
  const type = key => write((text, from, to) => [text.slice(0, from) + key + text.slice(to), from + key.length]);
  const erase = () => write((text, from, to) => {
    if (from !== to) return [text.slice(0, from) + text.slice(to), from];
    const last = [...text.slice(0, from)].pop() || "";   // one whole letter or sign
    return [text.slice(0, from - last.length) + text.slice(from), from - last.length];
  });

  // Vowel signs and marks can't stand alone, so show them on a dotted circle.
  const face = key => /^\p{M}/u.test(key) ? `◌${key}` : key;
  function draw() {
    $(".board").hidden = !view.open;
    $(".open").setAttribute("aria-expanded", view.open);
    $(".open").textContent = view.open ? "Hide the keyboard" : `On-screen keyboard: ${data.language}`;
    if (panel()) panel().dataset.typing = view.open;   // the styling makes room for the keys
    if (!view.open) return;
    $(".pages").replaceChildren(...names.map(name => {
      const tab = document.createElement("button");
      tab.textContent = name;
      tab.setAttribute("role", "tab");
      tab.setAttribute("aria-selected", name === view.page);
      tab.onclick = () => { view.page = name; draw(); };
      return tab;
    }));
    $(".keys").classList.toggle("latin", /^abc$/i.test(view.page));
    $(".keys").dir = /Arabic|Urdu/.test(data.language) ? "rtl" : "ltr";
    $(".keys").replaceChildren(...pages.get(view.page).map(key => {
      const button = document.createElement("button");
      button.textContent = face(key);
      button.className = key.length > 3 || (key.length > 1 && view.page === "漢字") ? "wide" : "";
      button.setAttribute("aria-label", key);
      button.onclick = () => type(key);
      return button;
    }));
  }
  // Keep the cursor in the question box while keys are pressed.
  $(".board").onpointerdown = event => { if (event.target.closest("button")) event.preventDefault(); };
  $(".open").onclick = () => { view.open = !view.open; draw(); };
  $('[data-do="delete"]').onclick = erase;
  $('[data-do="space"]').onclick = () => type(" ");
  $('[data-do="send"]').onclick = () => panel()?.querySelector('[data-testid="stChatInputSubmitButton"]')?.click();
  draw();
  return () => { if (panel()) delete panel().dataset.typing; };
}
