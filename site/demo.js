(function () {
  "use strict";
  var demo = document.getElementById("demo"), svg = document.getElementById("threads"), note = document.getElementById("note");
  var lines = Array.from(demo.querySelectorAll(".paper button")), answered = false, current = null, auto;
  var notes = [
    "[[One sentence, one story and two tasks. The limit became a criterion that can be verified.||Uma frase, uma história e duas tarefas. O limite virou um critério que dá para verificar.]]",
    "[[The exception counts too: refusing a reserved book is its own task.||A exceção também conta: recusar um livro reservado é uma tarefa própria.]]",
    "[[How long before? The document does not say, so that goes to your list of questions.||Quanto tempo antes? O documento não diz, então isso vai para a sua lista de perguntas.]]",
    "[[One task is blocked: which card reader will be used? Nobody guesses.||Uma tarefa está bloqueada: qual leitor de cartões será usado? Ninguém chuta.]]"
  ];

  /* the thread runs behind the blocks and ends at the story */
  function draw() {
    svg.textContent = "";
    if (!current) return;
    var base = demo.getBoundingClientRect(), from = current.getBoundingClientRect(), wide = innerWidth > 900;
    var to = document.getElementById(current.dataset.to.split(" ")[0]).getBoundingClientRect();
    var path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    var x1 = (wide ? from.right : from.left + from.width / 2) - base.left, y1 = (wide ? from.top + from.height / 2 : from.bottom) - base.top;
    var x2 = to.left + to.width / 2 - base.left, y2 = to.top + to.height / 2 - base.top, half = wide ? (x2 - x1) / 2 : (y2 - y1) / 2;
    path.setAttribute("pathLength", "1");
    path.setAttribute("d", "M" + x1 + " " + y1 + (wide
      ? " C" + (x1 + half) + " " + y1 + " " + (x2 - half) + " " + y2 + " "
      : " C" + x1 + " " + (y1 + half) + " " + x2 + " " + (y2 - half) + " ") + x2 + " " + y2);
    svg.appendChild(path);
  }

  function pick(line) {
    current = line;
    var ids = line.dataset.to.split(" "), n = lines.indexOf(line);
    lines.forEach(function (l) { l.setAttribute("aria-pressed", l === line); });
    demo.querySelectorAll(".tree b[id]").forEach(function (b) { b.classList.toggle("on", ids.includes(b.id)); });
    var text = document.createElement("span");
    text.textContent = n === 3 && answered ? "[[Answered. The task is free, and the decision stays written beside it.||Respondida. A tarefa está liberada, e a decisão fica registrada ao lado dela.]]" : notes[n];
    note.replaceChildren(text);
    if (n === 3) {
      var button = document.createElement("button");
      button.type = "button";
      button.textContent = answered ? "[[Ask again||Perguntar de novo]]" : "[[Answer the question||Responder à pergunta]]";
      button.addEventListener("click", function () {
        answered = !answered;
        document.getElementById("t7").classList.toggle("stop", !answered);
        pick(line);
        note.querySelector("button").focus();
      });
      note.appendChild(button);
    }
    draw();
  }

  lines.forEach(function (line) { line.addEventListener("click", function () { clearTimeout(auto); pick(line); }); });
  addEventListener("resize", draw);

  /* it plays once on arrival and stops at the question; any click takes over */
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) { pick(lines[3]); return; }
  (function play(i) {
    auto = setTimeout(function () { pick(lines[i]); if (i < 3) play(i + 1); }, i ? 2300 : 500);
  })(0);
  if (document.fonts) document.fonts.ready.then(draw);
})();
