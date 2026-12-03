// Filtrering af smykker på forsiden efter kategori og pris — uden at siden genindlæses.
(function () {
  var form = document.getElementById("filter");
  var kategoriValg = document.getElementById("filter-kategori");
  var prisValg = document.getElementById("filter-pris");
  var ingenBesked = document.getElementById("ingen-smykker");
  var kategorier = document.querySelectorAll("#smykker .kategori");

  if (!form || !kategoriValg || !prisValg || !ingenBesked) return;

  function prisPasser(pris, interval) {
    switch (interval) {
      case "under-1000": return pris < 1000;
      case "1000-3000": return pris >= 1000 && pris <= 3000;
      case "over-3000": return pris > 3000;
      default: return true;
    }
  }

  function filtrer() {
    var kategori = kategoriValg.value;
    var interval = prisValg.value;
    var antalVist = 0;

    kategorier.forEach(function (gruppe) {
      var kategoriPasser = kategori === "alle" || gruppe.dataset.kategori === kategori;
      var vistIGruppe = 0;

      gruppe.querySelectorAll("li[data-pris]").forEach(function (smykke) {
        var vis = kategoriPasser && prisPasser(Number(smykke.dataset.pris), interval);
        smykke.hidden = !vis;
        if (vis) vistIGruppe++;
      });

      gruppe.hidden = vistIGruppe === 0;
      antalVist += vistIGruppe;
    });

    ingenBesked.hidden = antalVist > 0;
  }

  form.addEventListener("submit", function (e) { e.preventDefault(); });
  kategoriValg.addEventListener("change", filtrer);
  prisValg.addEventListener("change", filtrer);
  filtrer();
})();
