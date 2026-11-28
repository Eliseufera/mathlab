// MathLab — conveniências opcionais. Todo fluxo funciona sem JavaScript.

(function () {
  "use strict";

  // Confirmação antes de ações destrutivas.
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (!window.confirm(form.getAttribute("data-confirm"))) {
        event.preventDefault();
      }
    });
  });

  // Contador de caracteres do enunciado.
  var statement = document.getElementById("statement");
  var counter = document.getElementById("statement-counter");
  if (statement && counter) {
    var update = function () {
      counter.textContent = statement.value.length + " / " + statement.maxLength;
    };
    statement.addEventListener("input", update);
    update();
  }

  // Espelha a validação principal do servidor de forma amigável.
  var form = document.querySelector(".form-card");
  if (form) {
    form.addEventListener("submit", function (event) {
      var texts = Array.prototype.slice.call(
        form.querySelectorAll('input[name="alternative_text"]')
      );
      var filled = texts.filter(function (input) { return input.value.trim() !== ""; });
      if (filled.length < 2) {
        window.alert("Informe pelo menos 2 alternativas.");
        event.preventDefault();
        if (texts[0]) { texts[0].focus(); }
        return;
      }
      var correct = form.querySelector('input[name="correct_alternative"]:checked');
      if (!correct) {
        window.alert("Marque qual alternativa é a correta.");
        event.preventDefault();
        return;
      }
      var chosen = texts[Number(correct.value)];
      if (!chosen || chosen.value.trim() === "") {
        window.alert("A alternativa marcada como correta precisa ter texto.");
        event.preventDefault();
        if (chosen) { chosen.focus(); }
      }
    });
  }
})();