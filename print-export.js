// Static export for print/PDF — ornaments + visible content, no scroll intro.

document.querySelectorAll("[data-map]").forEach((a) => {
  a.href = "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(a.dataset.map);
});

document.querySelectorAll(".reveal, .arch.reveal, .arch-line.reveal, .rangoli.reveal").forEach((el) => {
  el.classList.add("in");
});

(() => {
  const svgNS = "http://www.w3.org/2000/svg";
  const el = (name, attrs) => {
    const node = document.createElementNS(svgNS, name);
    Object.entries(attrs).forEach(([k, v]) => node.setAttribute(k, v));
    return node;
  };
  const stroke = (node) => {
    node.setAttribute("pathLength", "1");
    node.setAttribute("class", "draw");
    return node;
  };

  const fill = (layer, count, seed) => {
    let r = seed;
    const rnd = () => {
      r = (r * 1103515245 + 12345) & 0x7fffffff;
      return r / 0x7fffffff;
    };
    for (let i = 0; i < count; i += 1) {
      const lantern = document.createElement("img");
      lantern.className = "lantern";
      lantern.src = "lantern.png";
      lantern.alt = "";
      lantern.decoding = "sync";
      const scale = 0.55 + rnd() * 0.85;
      lantern.style.left = (rnd() * 96).toFixed(2) + "%";
      lantern.style.width = (46 * scale).toFixed(1) + "px";
      lantern.style.animation = "none";
      lantern.style.opacity = "0.85";
      layer.append(lantern);
    }
  };

  const hero = document.getElementById("lanterns");
  const baraat = document.getElementById("lanterns2");
  if (hero) fill(hero, 8, 42);
  if (baraat) fill(baraat, 6, 77);

  const rangoli = document.getElementById("rangoli");
  if (rangoli && !rangoli.firstChild) {
    const svg = el("svg", { viewBox: "0 0 400 400" });
    svg.append(stroke(el("circle", { cx: 200, cy: 200, r: 192 })));
    svg.append(stroke(el("circle", { cx: 200, cy: 200, r: 183 })));
    for (let i = 0; i < 16; i += 1) {
      svg.append(stroke(el("path", {
        d: "M200 12 C211 32 211 46 200 58 C189 46 189 32 200 12 Z",
        transform: `rotate(${i * 22.5} 200 200)`,
      })));
    }
    svg.append(stroke(el("circle", { cx: 200, cy: 200, r: 134 })));
    for (let i = 0; i < 8; i += 1) {
      svg.append(stroke(el("path", {
        d: "M200 74 C224 106 224 132 200 156 C176 132 176 106 200 74 Z",
        transform: `rotate(${i * 45} 200 200)`,
      })));
    }
    svg.append(stroke(el("circle", { cx: 200, cy: 200, r: 30 })));
    svg.append(stroke(el("circle", { cx: 200, cy: 200, r: 19 })));
    rangoli.append(svg);
    rangoli.classList.add("in");
  }

  const petals = document.getElementById("petals");
  if (petals) {
    for (let i = 0; i < 10; i += 1) {
      const petal = document.createElement("i");
      const size = 7 + (i % 5) * 1.4;
      petal.style.left = (8 + i * 9).toFixed(2) + "%";
      petal.style.width = size.toFixed(1) + "px";
      petal.style.height = (size * 0.66).toFixed(1) + "px";
      petal.style.animation = "none";
      petal.style.top = (12 + (i % 4) * 8) + "%";
      petals.append(petal);
    }
  }

  const fireworks = document.getElementById("fireworks");
  if (fireworks) {
    const colours = ["#ffd98a", "#ffb3c6", "#fff1cd", "#ffc46b"];
    for (let i = 0; i < 6; i += 1) {
      const burst = document.createElement("i");
      const colour = colours[i % colours.length];
      const sparks = [];
      for (let k = 0; k < 20; k += 1) {
        const angle = (k / 20) * Math.PI * 2;
        const reach = 38 + (k % 5) * 8;
        sparks.push(
          `${(Math.cos(angle) * reach).toFixed(1)}px ${(Math.sin(angle) * reach).toFixed(1)}px 0 ${colour}`
        );
      }
      burst.style.boxShadow = sparks.join(",");
      burst.style.left = (i % 2 === 0 ? 12 : 82) + "%";
      burst.style.top = (14 + i * 6) + "%";
      burst.style.animation = "none";
      fireworks.append(burst);
    }
  }
})();