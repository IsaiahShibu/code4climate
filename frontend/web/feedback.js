// A soft click sound and a tiny vibration when something is pressed, so people
// who can't see the screen well know it worked. The sounds are made here with
// Web Audio: there are no sound files and there is no background music.
if (!window.solarFeedback) {
    // Each sound is a list of notes: [pitch, when it starts, how long, loudness], in Hz and seconds.
    // A bell is its main note plus a quieter one an octave up that dies sooner.
    const bell = (pitch, start, length) => [[pitch, start, length, 0.11], [pitch * 2, start, length / 2, 0.035]];
    const SOUNDS = {
        click: { notes: bell(1047, 0, 0.8), vibrate: 12 },                                      // diiiiing
        dingdong: { notes: [...bell(784, 0, 0.6), ...bell(622, 0.42, 1.0)], vibrate: [20, 60, 30] },
        done: { notes: [[523, 0, 0.09], [784, 0.09, 0.16]], vibrate: [15, 40, 25] },
        alert: { notes: [[587, 0, 0.16], [440, 0.2, 0.24]], vibrate: [60, 60, 60] },
    };
    let audio = null, last = 0;
    const isOn = () => { try { return localStorage.getItem("solar-sound") !== "off"; } catch { return true; } };

    window.solarFeedback = (kind, always = false) => {   // always: play even while being switched off
        const sound = SOUNDS[kind];
        if (!sound || !(isOn() || always) || performance.now() - last < 70) return;   // one press, one sound
        last = performance.now();
        try { if (navigator.userActivation?.hasBeenActive ?? true) navigator.vibrate?.(sound.vibrate); } catch { /* no vibration here */ }
        try {
            audio ??= new (window.AudioContext || window.webkitAudioContext)();
            if (audio.state === "suspended") audio.resume();
            for (const [pitch, start, length, loud = 0.09] of sound.notes) {
                const note = audio.createOscillator(), volume = audio.createGain(), at = audio.currentTime + start;
                note.type = "sine";
                note.frequency.value = pitch;
                volume.gain.setValueAtTime(0.0001, at);
                volume.gain.exponentialRampToValueAtTime(loud, at + 0.008);   // a soft start, so it doesn't pop
                volume.gain.exponentialRampToValueAtTime(0.0001, at + length);
                note.connect(volume).connect(audio.destination);
                note.start(at);
                note.stop(at + length + 0.02);
            }
        } catch { /* no sound in this browser: everything else still works */ }
    };

    // Any button, link, switch or menu. composedPath also sees inside the map and mic.
    const PRESSABLE = "button, a[href], summary, select, label, [role='tab'], [role='switch'], [role='option'], input[type='range']";
    document.addEventListener("click", event => {
        const pressed = event.composedPath().find(part => part.matches?.(PRESSABLE));
        if (pressed && !pressed.closest(".sound-toggle")) window.solarFeedback("click");
    }, true);

    // The 3D view is its own little page, so it sends a message instead.
    addEventListener("message", event => { if (event.data?.solar in SOUNDS) window.solarFeedback(event.data.solar); });

    // Python can ask for a sound by adding an element with data-sound="done" to the page.
    new MutationObserver(changes => {
        for (const change of changes) for (const node of change.addedNodes) {
            const asked = node.matches?.("[data-sound]") ? node : node.querySelector?.("[data-sound]");
            if (asked) setTimeout(() => window.solarFeedback(asked.dataset.sound), 120);
        }
    }).observe(document.body, { childList: true, subtree: true });

    document.addEventListener("click", event => {
        const toggle = event.target.closest(".sound-toggle");
        if (!toggle) return;
        try { localStorage.setItem("solar-sound", isOn() ? "off" : "on"); } catch { /* private browsing */ }
        window.showSoundSetting();
        window.solarFeedback("dingdong", true);
    });
    window.showSoundSetting = () => {
        const toggle = document.querySelector(".sound-toggle");
        if (toggle) toggle.setAttribute("aria-checked", isOn());
    };
}
window.showSoundSetting();
