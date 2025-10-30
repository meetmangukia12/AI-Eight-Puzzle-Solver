const boardEl = document.getElementById("board");
const startEl = document.getElementById("start");

const heuristicEl = document.getElementById("heuristic");
const btnRandom = document.getElementById("btnRandom");
const btnCheck = document.getElementById("btnCheck");
const btnSolve = document.getElementById("btnSolve");
const btnPrev = document.getElementById("btnPrev");
const btnPlay = document.getElementById("btnPlay");

const btnPause = document.getElementById("btnPause");
const btnNext = document.getElementById("btnNext");

const msgEl = document.getElementById("msg");
const stepInfoEl = document.getElementById("stepInfo");
const expandedEl = document.getElementById("expanded");
const costEl = document.getElementById("cost");

let path = []; // array of states 
let idx = 0;
let timer = null;

function renderState(state) {
  boardEl.innerHTML = "";
  state.forEach((v) => {
    const d = document.createElement("div");
    d.className = v === 0 ? "tile blank" : "tile"; // short version of if-else
    d.textContent = v === 0 ? "" : v;
    boardEl.appendChild(d);
  });
}

function enablePlayback(enabled) {
  btnPrev.disabled = !enabled;
  btnPlay.disabled = !enabled;
  btnPause.disabled = !enabled;
  btnNext.disabled = !enabled;
}

function updateStepInfo() {
  stepInfoEl.textContent = `Step ${idx} / ${Math.max(0, path.length - 1)}`;
  // animate
  boardEl.querySelectorAll(".tile").forEach(t => {
    t.classList.remove("bump");
    void t.offsetWidth; // reflow
    t.classList.add("bump");
  });
}



function stopTimer() {
  if (timer) {
    clearInterval(timer);
    timer = null;
  }
}

btnRandom.addEventListener("click", async () => {
  stopTimer();
  enablePlayback(false);
  msgEl.textContent = "Generating random solvable start…";
  const r = await fetch("/api/random");
  const j = await r.json();
  if (j.ok) {
    const s = j.state.join(" ");
    startEl.value = s;
    renderState(j.state);
    msgEl.textContent = "Random solvable state generated.";
  } else {
    msgEl.textContent = "Error generating random state.";
  }
  
});

btnCheck.addEventListener("click", async () => {
  stopTimer();
  enablePlayback(false);
  msgEl.textContent = "Checking solvability…";
  const body = {
    start: startEl.value.trim()
  };
  const r = await fetch("/api/check", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body) });
  const j = await r.json();
  if (!j.ok) {

    msgEl.textContent = `Error: ${j.error}`;
    return;
  }
  msgEl.textContent = j.solvable ? " This state is solvable." : " Not solvable (try Random).";
});

btnSolve.addEventListener("click", async () => {
  stopTimer();
  enablePlayback(false);
  msgEl.textContent = "Solving with A*…";
  const body = {
    start: startEl.value.trim(),
    heuristic: heuristicEl.value
  };
  try {
    const r = await fetch("/api/solve", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body) });
    const j = await r.json();

    if (!j.ok) {
      msgEl.textContent = `Error: ${j.error}`;
      return;
    }
    const res = j.result;
    if (!res.solvable) {
      msgEl.textContent = "No solution (state unsolvable).";
      expandedEl.textContent = "—";
      costEl.textContent = "—";
      path = [];
      idx = 0;
      updateStepInfo();
      return;
    }


    // converts tuple states to arrays for rendering
    path = res.path.map(t => Array.from(t));
    idx = 0;
    renderState(path[idx]);
    updateStepInfo();
    expandedEl.textContent = res.expanded;
    costEl.textContent = res.cost;
    msgEl.textContent = ` Solved using ${heuristicEl.value}. Moves: ${res.cost}`;
    enablePlayback(true);
  } catch (e) {
    msgEl.textContent = `Error: ${e}`;
  }
});

btnPrev.addEventListener("click", () => {
  if (idx > 0) {
    idx -= 1;
    renderState(path[idx]);
    updateStepInfo();
  }
});


btnNext.addEventListener("click", () => {
  if (idx < path.length - 1) {
    idx += 1;
    renderState(path[idx]);
    updateStepInfo();
  }
});

btnPlay.addEventListener("click", () => {
  if (!path.length) return;
  stopTimer();
  timer = setInterval(() => {
    if (idx < path.length - 1) {
      idx += 1;
      renderState(path[idx]);
      updateStepInfo();
    } else {
      stopTimer();
    }
  }, 500);
});

btnPause.addEventListener("click", stopTimer);


// Initialize board with goal state on first load
(async () => {
  const r = await fetch("/api/goal");
  const j = await r.json();
  if (j.ok) renderState(j.state);
})();
