// The microphone button, and reading answers aloud. Both use the browser's own
// speech tools, so there is nothing to install.
const views = new WeakMap();   // remembers each button between Streamlit reruns

export default function ({ data, parentElement, setTriggerValue }) {
  const mic = parentElement.querySelector("button");
  const note = parentElement.querySelector(".note");
  const Listener = window.SpeechRecognition || window.webkitSpeechRecognition;
  let view = views.get(parentElement);
  if (!view) {
    view = { spoken: data.speak?.id, listener: null };   // don't repeat an old answer when the pop-up opens
    views.set(parentElement, view);
  }
  const say = text => { note.textContent = text; };
  const live = on => parentElement.querySelector(".row").classList.toggle("live", on);   // the dancing bars

  // Read a new answer aloud, once. Python only sends one after a spoken question.
  if (data.speak && data.speak.id !== view.spoken) {
    view.spoken = data.speak.id;
    const speech = new SpeechSynthesisUtterance(data.speak.text);
    speech.lang = data.language;
    speech.onstart = () => { live(true); say("Speaking. Tap the mic to stop."); };
    speech.onend = speech.onerror = () => { live(false); say(""); };
    speechSynthesis.cancel();
    speechSynthesis.speak(speech);
  }

  mic.onclick = () => {
    if (speechSynthesis.speaking) return speechSynthesis.cancel();
    if (view.listener) return view.listener.stop();
    if (!Listener) return say("Voice needs Chrome, Edge or Safari. You can still type.");
    const listener = view.listener = new Listener();
    listener.lang = data.language;
    listener.interimResults = true;   // show the words while they are being said
    let words = "";
    listener.onstart = () => { mic.classList.add("on"); live(true); say("Listening..."); };
    listener.onresult = event => {
      words = [...event.results].map(result => result[0].transcript).join(" ");
      say(words);
    };
    listener.onerror = event => {
      view.problem = event.error === "not-allowed" ? "Allow the microphone in your browser, then try again."
        : event.error === "no-speech" ? "I didn't hear anything. Tap and try again."
        : event.error === "language-not-supported" ? "Your browser can't listen in this language. You can still type."
        : "Voice isn't working right now. You can still type.";
    };
    listener.onend = () => {
      mic.classList.remove("on");
      live(false);
      view.listener = null;
      say(view.problem || "");
      if (words.trim() && !view.problem) setTriggerValue("heard", words.trim());
      view.problem = "";
    };
    listener.start();
  };

  // Closing the pop-up stops listening and speaking.
  return () => { view.listener?.abort(); speechSynthesis.cancel(); };
}
