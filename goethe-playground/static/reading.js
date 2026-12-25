// 읽기 설정 (설계 3.2절 "읽기 설정". PG-06d): 면주에 붙는 <details> 하나와 그 저장.
//
// 지면(기기를 따름, 밝은 지면, 어두운 지면), 맞춤(왼쪽 맞춤, 양끝맞춤), 문단(들여쓰기, 문단 띄우기)을 고른다. 고른 것은 html 의
// data-theme, data-justify, data-spacing 이 되고 양식(static/book.css, static/workshop.css)이 그것을 읽는다. 이 브라우저의
// localStorage 에 남겨 책의 쪽(static/book.js 가 들인다), 문서 한 벌의 쪽(치트북, AI용 작성법, 어휘 정리, 언어 안내서), 작업실이 같이
// 쓴다(PG-22). 모듈은 쪽을 읽은 뒤에 돌므로, 첫 그림 전에 고른 값을 html 에 다는 일은 쪽 머리의 짧은 스크립트(press/build.py 의
// READING_BOOT)가 한다. 스크립트가 없으면 이 <details> 가 쪽에 없고(죽은 단추가 남지 않는다), 지면은 기기의 설정을 따르고 맞춤과
// 문단은 기본값이다.

const READING_KEY = "goethe-book:reading";
const READING = [
  { key: "theme", legend: "지면", options: [["auto", "기기를 따름"], ["light", "밝은 지면"], ["dark", "어두운 지면"]] },
  { key: "justify", legend: "맞춤", options: [["off", "왼쪽 맞춤"], ["on", "양끝맞춤"]] },
  { key: "spacing", legend: "문단", options: [["off", "들여쓰기"], ["on", "문단 띄우기"]] },
];

const reading = {
  get() {
    let v = {};
    try { v = JSON.parse(localStorage.getItem(READING_KEY) || "{}") || {}; } catch { v = {}; }
    const out = {};
    for (const s of READING) out[s.key] = s.options.some(([o]) => o === v[s.key]) ? v[s.key] : s.options[0][0];
    return out;
  },
  // 저장이 막혀도 이 쪽에는 든다. 고른 것은 아래 readingNow 가 들고 있으므로 다른 설정이 기본값으로 돌아가지 않는다
  set(v) { try { localStorage.setItem(READING_KEY, JSON.stringify(v)); } catch { /* 이 쪽에만 든다 */ } },
  // 기본값(각 목록의 첫 값)은 속성을 지운다. 양식은 속성이 없을 때 기본값이다
  apply(v) {
    const root = document.documentElement;
    for (const s of READING) {
      if (v[s.key] === s.options[0][0]) delete root.dataset[s.key];
      else root.dataset[s.key] = v[s.key];
    }
  },
};
// 지금 고른 것. 저장소가 막혀 있으면 reading.get() 은 늘 기본값이므로, 고칠 때는 이것에 덧붙인다
let readingNow = reading.get();
reading.apply(readingNow);

function attachReading() {
  const r = document.querySelector(".runhead .r");
  if (!r || r.querySelector("details.reading")) return;
  // 쪽이 쓰는 묶음만 붙인다. 문서의 쪽은 문단을 들여 쓰지 않으므로 지면과 맞춤만(data-reading="theme justify"), 작업실에는 책의 문단이 없어
  // 지면만 고른다(data-reading="theme")
  const only = r.dataset.reading ? r.dataset.reading.split(" ") : READING.map((s) => s.key);
  const now = readingNow;
  const d = document.createElement("details");
  d.className = "reading";
  const sum = document.createElement("summary");
  sum.textContent = "읽기 설정";
  const panel = document.createElement("div");
  panel.className = "panel";
  for (const s of READING.filter((x) => only.includes(x.key))) {
    const fs = document.createElement("fieldset");
    const lg = document.createElement("legend");
    lg.textContent = s.legend;
    fs.append(lg);
    for (const [val, text] of s.options) {
      const lab = document.createElement("label");
      const inp = document.createElement("input");
      inp.type = "radio";
      inp.name = "reading-" + s.key;
      inp.value = val;
      inp.checked = now[s.key] === val;
      inp.autocomplete = "off";   // 뒤로 가기에서 브라우저가 떠날 때의 선택을 되살려 지금의 지면과 어긋나지 않게 한다
      inp.addEventListener("change", () => {
        readingNow = { ...readingNow, [s.key]: val };
        reading.set(readingNow);
        reading.apply(readingNow);
      });
      lab.append(inp, " " + text);
      fs.append(lab);
    }
    panel.append(fs);
  }
  d.append(sum, panel);
  // "차례 · 작업실 · 판" 의 판 앞에 둔다: 차례 · 작업실 · 읽기 설정 · 판 (설계 3.1절 와이어프레임)
  const ban = r.querySelector('a[href="#colophon"]');
  if (ban) r.insertBefore(d, ban), r.insertBefore(document.createTextNode(" · "), ban);
  else r.prepend(d);
  // 펼친 판은 Esc 와 바깥 누름으로 닫는다. 닫을 때 Esc 면 표지로 초점을 돌린다
  // 마우스로 연 판에서 초점이 판 밖(본문)에 있어도 Esc 가 닫도록 문서에서 듣는다(Safari 와 macOS 의 Firefox 는 누른 표지에 초점을 주지 않는다)
  document.addEventListener("keydown", (ev) => {
    if (ev.key !== "Escape" || !d.open) return;
    const inside = d.contains(document.activeElement);
    d.open = false;
    ev.preventDefault();   // Esc 한 번은 하나만 닫는다: 책의 이름 풀이(book.js)는 다음 Esc 가 접는다
    if (inside) sum.focus();
  });
  document.addEventListener("click", (ev) => { if (d.open && !d.contains(ev.target)) d.open = false; });
  // 초점이 판 밖으로 나가면(Tab) 닫는다. 펼친 판이 초점을 받은 본문을 덮지 않게 한다
  d.addEventListener("focusout", (ev) => { if (d.open && ev.relatedTarget && !d.contains(ev.relatedTarget)) d.open = false; });
}
attachReading();
function syncReading() {
  reading.apply(readingNow);
  document.querySelectorAll("details.reading input").forEach((i) => { i.checked = readingNow[i.name.slice("reading-".length)] === i.value; });
}
// 다른 탭에서 고친 설정(저장소를 통째로 비운 것 포함)을 이 탭에도 들인다
addEventListener("storage", (ev) => {
  if (ev.key !== null && ev.key !== READING_KEY) return;
  readingNow = reading.get();
  syncReading();
});
// 뒤로 가기로 돌아온 쪽(bfcache 에서 되살아난 쪽 포함): 다른 쪽에서 고친 것을 들이고 단추를 지금의 값에 맞춘다.
// 저장소가 막혀 있으면 이 쪽이 들고 있던 값 그대로다
addEventListener("pageshow", () => {
  try { if (localStorage.getItem(READING_KEY) !== null) readingNow = reading.get(); } catch { /* 이 쪽의 값 그대로 */ }
  syncReading();
});
