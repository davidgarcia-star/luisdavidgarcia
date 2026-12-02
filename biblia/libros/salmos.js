/* Salmos — traducido directamente del texto hebreo masorético (Códice de Leningrado).
   La numeración de versículos sigue la de las Biblias en español (el título va como versículo 0). */
window.BIBLIA = window.BIBLIA || { libros: [] };
window.BIBLIA.libros.push({
  id: "salmos",
  nombre: "Salmos",
  hebreo: "תְּהִלִּים (Tehilim, «Alabanzas»)",
  testamento: "AT",
  idiomaOriginal: "hebreo",
  capitulos: {
    23: [
      { v: 0, t: "Salmo de David.", titulo: true },
      { v: 1, t: "{YHWH} es mi pastor; nada me faltará.",
        n: ["En hebreo son solo cuatro palabras: YHWH roí lo ejsar."],
        interlineal: [
          { o: "יְהוָה", tr: "YHWH", g: "el SEÑOR (el Nombre)", s: "H3068" },
          { o: "רֹעִי", tr: "roí", g: "mi pastor", s: "H7462" },
          { o: "לֹא", tr: "lo", g: "no", s: "H3808" },
          { o: "אֶחְסָר", tr: "ejsar", g: "tendré falta", s: "H2637" }
        ] },
      { v: 2, t: "En pastos verdes me hace descansar; junto a aguas tranquilas me conduce.",
        n: ["«Aguas tranquilas» es literalmente «aguas de reposo» (mé menujot)."] },
      { v: 3, t: "Él renueva mi vida; me guía por senderos de justicia por amor de su nombre.",
        n: ["«Mi vida» traduce nafshí (נַפְשִׁי), «mi alma, mi ser entero». «Renueva» es literalmente «hace volver»."] },
      { v: 4, t: "Aunque camine por el valle de sombra de muerte, no temeré ningún mal, porque tú estás conmigo; tu vara y tu cayado me dan aliento.",
        n: ["«Sombra de muerte» traduce tsalmávet (צַלְמָוֶת), oscuridad profunda.",
            "Aquí el salmista deja de hablar de Dios («él») y comienza a hablarle a Dios («tú»)."] },
      { v: 5, t: "Preparas una mesa delante de mí en presencia de mis enemigos; unges mi cabeza con aceite; mi copa está rebosando." },
      { v: 6, t: "Ciertamente el bien y el amor leal me perseguirán todos los días de mi vida, y habitaré en la casa de {YHWH} por largos días.",
        n: ["«Amor leal» traduce jésed (חֶסֶד): amor fiel al pacto, misericordia que no abandona.",
            "«Me perseguirán» traduce yirdefúni, el verbo que se usa para un perseguidor que no se rinde: la bondad de Dios va tras el creyente.",
            "«Por largos días» traduce leórej yamim, literalmente «por longitud de días»."] }
    ]
  }
});
