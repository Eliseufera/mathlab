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

  // Contadores de caracteres dos campos longos.
  document.querySelectorAll("[data-counter]").forEach(function (field) {
    var counter = document.getElementById(field.getAttribute("data-counter"));
    if (!counter) { return; }
    var update = function () {
      counter.textContent = field.value.length + " / " + field.maxLength;
    };
    field.addEventListener("input", update);
    update();
  });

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
  // Prévia ao vivo do formulário de questão (texto escapado via textContent).
  var questionForm = document.querySelector("[data-question-form]");
  if (questionForm) {
    var previewStatement = document.querySelector("[data-preview-statement-label]");
    var previewSubject = document.querySelector("[data-preview-subject-label]");
    var previewDifficulty = document.querySelector("[data-preview-difficulty-label]");
    var statementField = questionForm.querySelector("[data-preview-statement]");
    var subjectField = questionForm.querySelector("[data-preview-subject]");
    var difficultyField = questionForm.querySelector("[data-preview-difficulty]");
    var alternativeFields = Array.prototype.slice.call(
      questionForm.querySelectorAll("[data-preview-alternative]")
    );
    var previewItems = Array.prototype.slice.call(
      document.querySelectorAll(".preview-alternatives li")
    );

    var updatePreview = function () {
      if (previewStatement && statementField) {
        previewStatement.textContent = statementField.value.trim() || "O enunciado aparece aqui.";
      }
      if (previewSubject && subjectField) {
        var option = subjectField.options[subjectField.selectedIndex];
        previewSubject.textContent = option && option.getAttribute("data-label") || "Assunto";
      }
      if (previewDifficulty && difficultyField) {
        previewDifficulty.textContent = difficultyField.value || "Dificuldade";
      }
      var checked = questionForm.querySelector('input[name="correct_alternative"]:checked');
      var correctIndex = checked ? Number(checked.value) : -1;
      alternativeFields.forEach(function (field, index) {
        var item = previewItems[index];
        if (!item) { return; }
        var text = item.querySelector("span:last-child");
        if (text) { text.textContent = field.value.trim() || "Alternativa"; }
        item.classList.toggle("is-preview-correct", index === correctIndex);
      });
    };

    questionForm.addEventListener("input", updatePreview);
    questionForm.addEventListener("change", updatePreview);
    updatePreview();
  }
})();