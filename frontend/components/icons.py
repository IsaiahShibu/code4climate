"""The moving pictures on the benefit cards. Each one is a small SVG drawing."""

import base64
from pathlib import Path

# Colours used in the drawings.
G, Y, D, R = "#0F766E", "#FBBF24", "#0B2B28", "#D9534F"


def shade(name, top, bottom):
    """A soft top-to-bottom colour blend, which makes flat shapes look solid."""
    return f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'


# Every scene gets slow clouds and a soft shading at the bottom, like daylight.
LIFE = (
    ".cloud{animation:drift 22s linear infinite}.far{animation-duration:34s;animation-delay:-17s}"
    "@keyframes drift{from{transform:translateX(-50px)}to{transform:translateX(230px)}}"
    ".glint{animation:glint 4s ease-in-out infinite;opacity:0}@keyframes glint{45%{opacity:0}55%{opacity:.55}68%{opacity:0}}"
    ".walk{animation:walk 9s linear infinite}@keyframes walk{from{transform:translateX(-20px)}to{transform:translateX(220px)}}"
    ".leg{animation:step .7s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:top}.other{animation-delay:-.7s}@keyframes step{from{transform:rotate(24deg)}to{transform:rotate(-24deg)}}"
)
CLOUD = '<g fill="#fff" opacity="{see}"><ellipse cx="0" cy="{y}" rx="17" ry="6"/><ellipse cx="-7" cy="{top}" rx="9" ry="7"/><ellipse cx="6" cy="{top}" rx="11" ry="8"/></g>'
CLOUDS = (
    f'<g class="cloud">{CLOUD.format(y=20, top=16, see=0.85)}</g>'
    f'<g class="cloud far">{CLOUD.format(y=44, top=41, see=0.55)}</g>'
)


def person(y=100, shirt="#2F6DB5"):
    """Someone walking past, with their feet at height y."""
    leg = f'<rect x="-1.5" y="{y - 9}" width="3" height="9" rx="1.5" fill="#2B333B"/>'
    return (
        f'<g class="walk"><ellipse cx="0" cy="{y}" rx="7" ry="1.8" fill="#000" opacity="0.18"/>'
        f'<g class="leg">{leg}</g><g class="leg other">{leg}</g>'
        f'<rect x="-4" y="{y - 20}" width="8" height="12" rx="4" fill="{shirt}"/><circle cx="0" cy="{y - 24}" r="4" fill="#8D5A3B"/></g>'
    )


def svg(style, shapes, sky=("#BFE3F7", "#FDF6E3"), blends=""):
    """One scene: a sky, the drawing, and its movements."""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 120">'
        f"<style>{LIFE}{style} @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}</style>"
        f"<defs>{shade('sky', *sky)}{shade('panel', '#3D6FA8', '#0E2442')}{shade('ground', '#8DBF6A', '#5E9446')}{blends}</defs>"
        f'<rect width="200" height="120" fill="url(#sky)"/>{CLOUDS}{shapes}'
        '<linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0.6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.18"/></linearGradient>'
        '<rect width="200" height="120" fill="url(#dusk)"/></svg>'
    )


def panel(x, y, w=26, h=13):
    """One tilted solar panel with its grid lines."""
    lean = h * 0.45
    return (
        f'<path d="M{x} {y + h} L{x + lean} {y} H{x + lean + w} L{x + w} {y + h} Z" fill="url(#panel)" stroke="#E5EDF5" stroke-width="1"/>'
        f'<path d="M{x + lean / 2} {y + h / 2} h{w} M{x + w / 3 + lean} {y} L{x + w / 3} {y + h} M{x + 2 * w / 3 + lean} {y} L{x + 2 * w / 3} {y + h}" stroke="#E5EDF5" stroke-width="0.6" fill="none"/>'
        f'<path class="glint" d="M{x} {y + h} L{x + lean} {y} H{x + lean + w * 0.4} L{x + w * 0.4} {y + h} Z" fill="#fff"/>'   # sunlight catching the glass
    )


def sun(x, y, r=11):
    return (
        f'<circle cx="{x}" cy="{y}" r="{r + 7}" fill="{Y}" opacity="0.25" class="glow"/><circle cx="{x}" cy="{y}" r="{r}" fill="{Y}"/>'
    )


GLOW = ".glow{animation:glow 2s ease-in-out infinite alternate}@keyframes glow{to{opacity:.55}}"


def wheel(x, y, r=7):
    return (
        f'<g class="wheel"><circle cx="{x}" cy="{y}" r="{r}" fill="#1B1F22"/><circle cx="{x}" cy="{y}" r="{r * 0.5}" fill="#C9D0D6"/>'
        f'<path d="M{x - r * 0.5} {y} h{r} M{x} {y - r * 0.5} v{r}" stroke="#5B656C" stroke-width="1"/></g>'
    )


def car(body):
    """A side view of a car, about 74 wide, standing with its wheels at y = 98."""
    return (
        f'<path d="M4 94 q-2 -13 8 -15 l12 -2 q10 -13 22 -13 h9 q9 1 17 13 q9 2 9 10 v7 Z" fill="url(#{body})"/>'
        '<path d="M28 77 q8 -9 17 -9 v9 Z M48 68 h5 q7 1 12 9 h-17 Z" fill="#CFE9F8"/>'
        '<rect x="72" y="83" width="6" height="4" rx="1.5" fill="#FFF3B0"/><rect x="3" y="83" width="5" height="4" rx="1.5" fill="#E5574F"/>'
        + wheel(21, 94) + wheel(61, 94)
    )


SPIN = ".wheel{transform-box:fill-box;transform-origin:center;animation:spin 1s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}"


def piggy_scene():
    coin = f'<ellipse cx="96" cy="14" rx="9" ry="9" fill="url(#gold)" stroke="#A86F12" stroke-width="1.5"/><text x="96" y="18" font-size="11" font-weight="bold" text-anchor="middle" fill="#7A4E0E">₹</text>'
    return svg(
        ".coin{animation:drop 2.4s cubic-bezier(.5,0,1,.6) infinite}.c2{animation-delay:.8s}.c3{animation-delay:1.6s}"
        "@keyframes drop{0%{transform:translateY(-22px) scaleX(1);opacity:0}8%{opacity:1}22%{transform:translateY(0) scaleX(.25)}36%{transform:translateY(14px) scaleX(1);opacity:1}46%,100%{transform:translateY(34px) scaleX(.6);opacity:0}}"
        ".coin{transform-box:fill-box;transform-origin:center}"
        ".pig{animation:fed 0.8s ease-in-out infinite;transform-origin:100px 100px}@keyframes fed{50%{transform:scale(1.025,.975)}}",
        '<ellipse cx="100" cy="106" rx="58" ry="6" fill="#000" opacity="0.12"/>'
        f'<g class="coin">{coin}</g><g class="coin c2">{coin}</g><g class="coin c3">{coin}</g>'
        '<g class="pig"><path d="M48 70 q-14 -2 -9 -12 q6 -5 6 4" stroke="#D9738E" stroke-width="3" fill="none"/>'
        '<rect x="66" y="90" width="12" height="16" rx="5" fill="#D9738E"/><rect x="118" y="90" width="12" height="16" rx="5" fill="#D9738E"/>'
        '<ellipse cx="96" cy="72" rx="50" ry="32" fill="url(#pink)"/>'
        '<path d="M124 46 L130 27 L146 45 Z" fill="#D9738E"/><circle cx="138" cy="65" r="23" fill="url(#pink)"/>'
        '<ellipse cx="158" cy="71" rx="10" ry="12" fill="#E8899F"/><circle cx="155" cy="71" r="2" fill="#7D3648"/><circle cx="161" cy="71" r="2" fill="#7D3648"/>'
        '<circle cx="141" cy="57" r="3.4" fill="#2B1B20"/><circle cx="142" cy="56" r="1" fill="#fff"/>'
        '<rect x="84" y="44" width="25" height="5" rx="2.5" fill="#7D3648"/><ellipse cx="80" cy="60" rx="18" ry="8" fill="#fff" opacity="0.25"/></g>',
        sky=("#FFF3CC", "#FCE7D6"),
        blends=shade("pink", "#F9C0CD", "#E57F98") + shade("gold", "#FFE58A", "#E6A817"),
    )


def lift_scene():
    floors = "".join(f'<path d="M58 {y} h84" stroke="#8A8F93" stroke-width="2"/>' for y in (44, 76))
    windows = "".join(f'<rect x="{x}" y="{y}" width="14" height="18" rx="1" fill="#CFE9F8" stroke="#8A6A52"/>' for x in (34, 152) for y in (20, 52, 84))
    person = '<circle cx="100" cy="90" r="5" fill="#8D5A3B"/><path d="M92 110 q0 -15 8 -15 q8 0 8 15 Z" fill="#2F6DB5"/>'
    return svg(
        ".car{animation:ride 6s ease-in-out infinite}@keyframes ride{0%,28%{transform:translateY(0)}50%,78%{transform:translateY(-64px)}100%{transform:translateY(0)}}"
        ".l{animation:left 6s ease-in-out infinite}.r{animation:right 6s ease-in-out infinite}"
        "@keyframes left{0%,22%,32%,48%,55%,72%,82%,100%{transform:translateX(0)}8%,18%,60%,68%{transform:translateX(-13px)}}"
        "@keyframes right{0%,22%,32%,48%,55%,72%,82%,100%{transform:translateX(0)}8%,18%,60%,68%{transform:translateX(13px)}}",
        '<rect x="26" y="8" width="148" height="112" fill="url(#brick)"/>' + windows +
        '<rect x="76" y="10" width="48" height="108" fill="#3B4248"/><path d="M100 10 V40" stroke="#C9D0D6" stroke-width="1.5"/>'
        '<clipPath id="shaft"><rect x="76" y="10" width="48" height="108"/></clipPath><g clip-path="url(#shaft)"><g class="car"><path d="M100 0 V78" stroke="#C9D0D6" stroke-width="1.5"/><rect x="79" y="78" width="42" height="36" rx="2" fill="#FFF0BE"/>'
        + person +
        '<rect class="l" x="79" y="78" width="21" height="36" fill="url(#steel)" stroke="#6B747A"/><rect class="r" x="100" y="78" width="21" height="36" fill="url(#steel)" stroke="#6B747A"/>'
        '<rect x="79" y="76" width="42" height="4" fill="#59636A"/></g></g>'
        # The wall carries on across the first floor, so the lift is only seen on the ground and second floors.
        '<rect x="74" y="44" width="52" height="32" fill="#DFC8A8"/>'
        '<rect x="86" y="51" width="28" height="18" rx="1" fill="#CFE9F8" stroke="#8A6A52"/><path d="M100 51 V69" stroke="#8A6A52"/>' + floors,
        blends=shade("brick", "#EBD9BE", "#D2B896") + shade("steel", "#E7ECEF", "#9AA5AD"),
    )


def years_scene():
    pages = "".join(
        f'<g class="page p{i}"><rect x="66" y="42" width="68" height="62" rx="4" fill="#fff"/><text x="100" y="82" font-size="27" font-weight="bold" text-anchor="middle" fill="{D}">{year}</text><text x="100" y="97" font-size="10" text-anchor="middle" fill="{G}">{note}</text></g>'
        for i, (year, note) in enumerate([("2051", "year 25"), ("2041", "year 15"), ("2031", "year 5"), ("2026", "switch on")])
    )
    return svg(
        GLOW + ".page{animation:flip 6s ease-in infinite;transform-origin:100px 42px}.p3{animation-delay:0s}.p2{animation-delay:1.5s}.p1{animation-delay:3s}.p0{animation-delay:4.5s}"
        "@keyframes flip{0%,18%{transform:rotateX(0);opacity:1}25%,92%{transform:rotateX(88deg);opacity:0}93%,100%{transform:rotateX(0);opacity:1}}",
        sun(30, 28) + '<ellipse cx="100" cy="112" rx="44" ry="5" fill="#000" opacity="0.12"/>'
        '<rect x="62" y="28" width="76" height="80" rx="7" fill="#E9E4D6"/>' + pages +
        f'<rect x="62" y="26" width="76" height="18" rx="6" fill="{R}"/><g fill="#59636A"><rect x="76" y="19" width="5" height="16" rx="2.5"/><rect x="119" y="19" width="5" height="16" rx="2.5"/></g>'
        + panel(146, 86, 30, 16) + '<path d="M162 102 v8" stroke="#59636A" stroke-width="3"/>',
    )


def car_scene():
    # The car drives in, stops under the solar roof, then drives out. The wheels
    # follow the same timetable, so they only turn while the car is moving.
    timing = "6s ease-in-out infinite"
    rays = "".join(f'<path class="ray" d="M36 {y} L{x} {end}" stroke="#F59E0B" stroke-width="2" fill="none" stroke-linecap="round"/>' for x, y, end in ((66, 24, 30), (96, 19, 25), (128, 14, 21)))
    return svg(
        GLOW + f".auto{{transform:translateX(62px);animation:park {timing}}}"
        "@keyframes park{0%{transform:translateX(-90px)}35%,68%{transform:translateX(62px)}100%{transform:translateX(212px)}}"
        f".wheel{{transform-box:fill-box;transform-origin:center;animation:roll {timing}}}"
        "@keyframes roll{0%{transform:rotate(0)}35%,68%{transform:rotate(1243deg)}100%{transform:rotate(2470deg)}}"
        ".ray{stroke-dasharray:6 5;animation:shine 1s linear infinite}@keyframes shine{to{stroke-dashoffset:-11}}"
        ".bounce{animation:bounce .45s ease-in-out infinite alternate}@keyframes bounce{to{transform:translateY(-1.2px)}}",
        sun(22, 22) + rays +
        '<rect y="96" width="200" height="24" fill="#5B6167"/><path d="M8 110 h24 M56 110 h24 M104 110 h24 M152 110 h24" stroke="#E8E8E2" stroke-width="2"/>'
        # the shade under the roof, then the posts and the roof itself
        '<path d="M52 46 L164 36 L172 104 L60 104 Z" fill="#0B2B28" opacity="0.13"/>'
        '<path d="M52 46 V100 M164 36 V100" stroke="#59636A" stroke-width="5"/>'
        '<g transform="rotate(-5.4 44 46)">'
        + "".join(panel(46 + n * 31, 33, 27, 12) for n in range(4)) +
        '<rect x="44" y="45" width="130" height="4" rx="2" fill="#59636A"/></g>'
        '<ellipse class="auto" cx="40" cy="103" rx="40" ry="3" fill="#000" opacity="0.3"/><g class="auto"><g class="bounce">' + car("paint") + "</g></g>",
        blends=shade("paint", "#F0756B", "#B7322C"),
    )


def cool_scene():
    rays = "".join(f'<path class="ray" d="M{x} 4 L{x - 12} 36 L{x - 30} 18" stroke="#F59E0B" stroke-width="2.5" fill="none" stroke-linecap="round"/>' for x in (96, 130, 164))
    return svg(
        GLOW + ".ray{stroke-dasharray:14 10;animation:flow 1s linear infinite}@keyframes flow{to{stroke-dashoffset:-24}}"
        ".level{animation:fall 4s ease-in-out infinite;transform-origin:30px 90px}@keyframes fall{0%,20%{transform:scaleY(1)}70%,90%{transform:scaleY(.42)}100%{transform:scaleY(1)}}"
        ".air{animation:breeze 4s ease-in-out infinite}@keyframes breeze{0%,30%{opacity:0;transform:translateX(-5px)}60%,85%{opacity:1;transform:translateX(3px)}100%{opacity:0}}",
        sun(182, 16) + rays +
        '<rect y="106" width="200" height="14" fill="url(#ground)"/><rect x="60" y="52" width="112" height="56" fill="#EBD9BE"/><rect x="56" y="47" width="120" height="7" fill="#B8643E"/>'
        + "".join(panel(62 + i * 27, 34, 22, 13) for i in range(4)) +
        '<g class="air" stroke="#3B9BD6" stroke-width="2.5" fill="none" stroke-linecap="round"><path d="M72 68 q8 -6 16 0 t16 0"/><path d="M112 66 q8 -6 16 0 t16 0"/></g>'
        '<rect x="70" y="76" width="24" height="20" fill="#CFE9F8" stroke="#8A6A52"/><circle cx="82" cy="84" r="5" fill="#8D5A3B"/><path d="M74 96 q8 -12 16 0 Z" fill="#2F6DB5"/>'
        '<rect x="122" y="76" width="18" height="30" fill="#8A5A36"/><rect x="148" y="76" width="16" height="16" fill="#CFE9F8" stroke="#8A6A52"/>'
        f'<rect x="23" y="24" width="14" height="70" rx="7" fill="#fff" stroke="{D}" stroke-width="2"/><rect class="level" x="27" y="38" width="6" height="52" fill="{R}"/><circle cx="30" cy="96" r="11" fill="{R}" stroke="{D}" stroke-width="2"/>',
    )


def roof_scene():
    slots = "".join(f'<g class="p p{i}">{panel(48 + i * 29, 30, 24, 14)}</g>' for i in range(4))
    windows = "".join(f'<rect x="{x}" y="{y}" width="14" height="13" fill="#CFE9F8" stroke="#8A6A52"/>' for x in (56, 82, 108, 134) for y in (58, 80))
    return svg(
        GLOW + ".p{animation:install 5s cubic-bezier(.3,1.3,.6,1) infinite}.p1{animation-delay:.4s}.p2{animation-delay:.8s}.p3{animation-delay:1.2s}"
        "@keyframes install{0%{transform:translateY(-34px);opacity:0}14%,82%{transform:translateY(0);opacity:1}94%,100%{opacity:0}}",
        sun(24, 24) + '<rect y="102" width="200" height="18" fill="url(#ground)"/><rect x="46" y="48" width="112" height="56" fill="url(#brick)"/>' + windows +
        '<rect x="42" y="43" width="120" height="7" fill="#B8643E"/>' + slots +
        '<circle cx="172" cy="88" r="13" fill="#4F9D5D"/><path d="M172 96 v10" stroke="#8A5A36" stroke-width="4"/>' + person(114),
        blends=shade("brick", "#F4E7CF", "#D9C3A0"),
    )


def charge_scene():
    return svg(
        SPIN.replace(".wheel{", ".still{") + ".fill{animation:fill 3.5s ease-out infinite;transform-origin:164px 0}@keyframes fill{0%{transform:scaleX(.05)}85%,100%{transform:scaleX(1)}}"
        ".flow{stroke-dasharray:6 8;animation:flow .7s linear infinite}@keyframes flow{to{stroke-dashoffset:-14}}",
        '<rect y="98" width="200" height="22" fill="#5B6167"/>' + panel(6, 14, 40, 18) + '<path d="M28 32 V50" stroke="#59636A" stroke-width="3"/>'
        '<rect x="14" y="46" width="28" height="54" rx="6" fill="url(#post)"/><rect x="19" y="53" width="18" height="14" rx="2" fill="#CFF5E3"/>'
        f'<path d="M30 70 l-7 11 h5 l-2 10 9 -14 h-5 l3 -7 Z" fill="{Y}"/>'
        '<path d="M42 74 C60 74 56 96 78 86" stroke="#1B1F22" stroke-width="4" fill="none"/><path class="flow" d="M42 74 C60 74 56 96 78 86" stroke="#7CF2B0" stroke-width="2" fill="none"/>'
        '<g transform="translate(74 0)">' + car("paint") + "</g>"
        f'<rect x="96" y="22" width="68" height="22" rx="5" fill="#fff" stroke="{D}" stroke-width="2"/><rect x="164" y="28" width="5" height="10" fill="{D}"/><rect class="fill" x="100" y="26" width="60" height="14" rx="2" fill="#4CB860"/>',
        blends=shade("paint", "#F4F7F9", "#A9B8C4") + shade("post", "#1F9D8A", "#0B5A50"),
    )


def leaf_scene():
    smoke = "".join(f'<circle class="smoke s{i}" cx="36" cy="44" r="9" fill="#8B9096"/>' for i in range(3))
    return svg(
        GLOW + ".smoke{animation:rise 4.5s ease-out infinite}.s1{animation-delay:1.5s}.s2{animation-delay:3s}"
        "@keyframes rise{0%{transform:translate(0,0) scale(.4);opacity:.9}100%{transform:translate(22px,-36px) scale(1.7);opacity:0}}"
        ".tree{animation:sway 3.5s ease-in-out infinite;transform-origin:132px 104px}@keyframes sway{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}"
        ".bird{animation:fly 7s linear infinite}@keyframes fly{0%{transform:translate(0,0)}100%{transform:translate(120px,-8px)}}",
        sun(176, 22) + smoke + '<path d="M16 104 V74 L28 66 V74 L40 66 V48 H48 V104 Z" fill="#6B7178"/>'
        '<rect y="102" width="200" height="18" fill="url(#ground)"/>'
        '<path class="bird" d="M62 34 q5 -6 10 0 q5 -6 10 0" stroke="#33383D" stroke-width="1.8" fill="none"/>'
        '<g class="tree"><path d="M132 104 V68 M132 84 l-12 -10 M132 78 l12 -10" stroke="#7A4A2B" stroke-width="6" stroke-linecap="round" fill="none"/>'
        '<circle cx="132" cy="50" r="24" fill="url(#leaves)"/><circle cx="112" cy="64" r="16" fill="url(#leaves)"/><circle cx="154" cy="62" r="17" fill="url(#leaves)"/></g>'
        '<circle cx="174" cy="96" r="10" fill="#5C9E58"/>',
        blends=shade("leaves", "#7FC274", "#2F7A45"),
    )


def bolt_scene():
    return svg(
        GLOW + ".flow{stroke-dasharray:8 10;animation:flow .8s linear infinite}@keyframes flow{to{stroke-dashoffset:-18}}"
        ".lamp{animation:on 3s ease-in-out infinite}@keyframes on{0%,15%{fill:#6E7F8C}45%,90%{fill:#FFD95A}}",
        sun(100, 20) + '<rect y="102" width="200" height="18" fill="url(#ground)"/>'
        + panel(14, 58, 46, 26) + '<path d="M38 84 V102" stroke="#59636A" stroke-width="4"/>'
        '<path d="M46 88 H74 V96 H122" stroke="#33383D" stroke-width="4" fill="none"/><path class="flow" d="M46 88 H74 V96 H122" stroke="#FFD95A" stroke-width="2.4" fill="none"/>'
        '<rect x="122" y="58" width="60" height="46" fill="#EBD9BE"/><path d="M116 60 L152 34 L188 60 Z" fill="#B8643E"/>'
        '<rect class="lamp" x="130" y="66" width="14" height="14"/><rect class="lamp" x="160" y="66" width="14" height="14"/><rect x="146" y="82" width="13" height="22" fill="#8A5A36"/>' + person(115, "#D9534F")
    )


ICONS = {
    "piggy": piggy_scene(), "lift": lift_scene(), "years": years_scene(), "car": car_scene(), "cool": cool_scene(),
    "roof": roof_scene(), "charge": charge_scene(), "leaf": leaf_scene(), "bolt": bolt_scene(),
}


def icon_html(name, width="100%"):
    """The drawing as a picture tag, so each one keeps its own animation."""
    code = base64.b64encode(ICONS[name].encode()).decode()
    return f'<img src="data:image/svg+xml;base64,{code}" width="{width}" style="border-radius:12px" alt="">'


def logo_link():
    """The SolarSabha logo, packed into a link."""
    code = base64.b64encode((Path(__file__).parent.parent / "web" / "logo.svg").read_bytes()).decode()
    return f"data:image/svg+xml;base64,{code}"


def sabha_link():
    """Sabha, the sun character of the chat helper, packed into a link."""
    code = base64.b64encode((Path(__file__).parent.parent / "web" / "sabha.svg").read_bytes()).decode()
    return f"data:image/svg+xml;base64,{code}"
