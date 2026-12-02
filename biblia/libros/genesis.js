/* Génesis — traducido directamente del texto hebreo masorético
   (Códice de Leningrado, 1008 d. C.), comparado con los Rollos del Mar Muerto
   y la Septuaginta griega donde corresponde.
   {YHWH} = el Nombre divino (se muestra según la opción elegida por el lector). */
window.BIBLIA = window.BIBLIA || { libros: [] };
window.BIBLIA.libros.push({
  id: "genesis",
  nombre: "Génesis",
  hebreo: "בְּרֵאשִׁית (Bereshit, «En el principio»)",
  testamento: "AT",
  idiomaOriginal: "hebreo",
  capitulos: {
    1: [
      { v: 1, t: "En el principio, Dios creó los cielos y la tierra.",
        n: ["«Creó» traduce el verbo hebreo bará (בָּרָא), que en la Biblia siempre tiene a Dios como sujeto: es un crear que solo Dios realiza.",
            "«Dios» traduce Elohim (אֱלֹהִים), forma plural en hebreo pero usada aquí con verbo en singular."],
        interlineal: [
          { o: "בְּרֵאשִׁית", tr: "bereshit", g: "en el principio", s: "H7225" },
          { o: "בָּרָא", tr: "bará", g: "creó", s: "H1254" },
          { o: "אֱלֹהִים", tr: "Elohim", g: "Dios", s: "H430" },
          { o: "אֵת", tr: "et", g: "(marca de objeto)", s: "H853" },
          { o: "הַשָּׁמַיִם", tr: "hashamáyim", g: "los cielos", s: "H8064" },
          { o: "וְאֵת", tr: "veet", g: "y (marca de objeto)", s: "H853" },
          { o: "הָאָרֶץ", tr: "haárets", g: "la tierra", s: "H776" }
        ] },
      { v: 2, t: "La tierra era caos y vacío, y había oscuridad sobre la superficie del abismo; y el Espíritu de Dios se movía revoloteando sobre la superficie de las aguas.",
        n: ["«Caos y vacío» traduce tohu vabohu (תֹהוּ וָבֹהוּ): sin forma y sin habitantes.",
            "«Espíritu» traduce rúaj (רוּחַ), que también significa «viento» o «aliento».",
            "«Se movía revoloteando» traduce merajéfet, el mismo verbo que describe al águila que revolotea sobre sus polluelos (Deuteronomio 32:11)."] },
      { v: 3, t: "Entonces dijo Dios: «Que exista la luz». Y la luz existió." },
      { v: 4, t: "Dios vio que la luz era buena, y Dios hizo separación entre la luz y la oscuridad." },
      { v: 5, t: "Dios llamó a la luz «día», y a la oscuridad la llamó «noche». Y hubo tarde y hubo mañana: día uno.",
        n: ["El hebreo dice literalmente yom ejad, «día uno», no «día primero»; los días siguientes sí usan ordinales (segundo, tercero…)."] },
      { v: 6, t: "Luego dijo Dios: «Que haya una bóveda en medio de las aguas, para que separe unas aguas de otras aguas».",
        n: ["«Bóveda» traduce raquía (רָקִיעַ): algo extendido o batido, como una lámina de metal; la expansión del cielo."] },
      { v: 7, t: "Y Dios hizo la bóveda, y separó las aguas que estaban debajo de la bóveda de las aguas que estaban encima de la bóveda. Y así fue." },
      { v: 8, t: "Dios llamó a la bóveda «cielos». Y hubo tarde y hubo mañana: segundo día." },
      { v: 9, t: "Después dijo Dios: «Que las aguas que están debajo de los cielos se reúnan en un solo lugar, y que aparezca lo seco». Y así fue." },
      { v: 10, t: "Dios llamó a lo seco «tierra», y a la reunión de las aguas la llamó «mares». Y Dios vio que era bueno." },
      { v: 11, t: "Entonces dijo Dios: «Que la tierra haga brotar vegetación verde: plantas que den semilla y árboles frutales que, sobre la tierra, den fruto según su especie, con su semilla dentro». Y así fue." },
      { v: 12, t: "La tierra produjo vegetación verde: plantas que dan semilla según su especie, y árboles que dan fruto con su semilla dentro, según su especie. Y Dios vio que era bueno." },
      { v: 13, t: "Y hubo tarde y hubo mañana: tercer día." },
      { v: 14, t: "Luego dijo Dios: «Que haya lumbreras en la bóveda de los cielos para separar el día de la noche; que sirvan de señales, para marcar los tiempos señalados, los días y los años;",
        n: ["«Tiempos señalados» traduce moadim (מוֹעֲדִים), la misma palabra que más adelante designa las fiestas sagradas de Israel."] },
      { v: 15, t: "y que sirvan de lumbreras en la bóveda de los cielos para alumbrar sobre la tierra». Y así fue." },
      { v: 16, t: "Dios hizo las dos grandes lumbreras: la lumbrera mayor para gobernar el día y la lumbrera menor para gobernar la noche; e hizo también las estrellas.",
        n: ["El texto evita los nombres «sol» y «luna», que en los pueblos vecinos eran nombres de dioses; aquí son solo «lumbreras» creadas."] },
      { v: 17, t: "Dios las colocó en la bóveda de los cielos para alumbrar sobre la tierra," },
      { v: 18, t: "para gobernar el día y la noche, y para separar la luz de la oscuridad. Y Dios vio que era bueno." },
      { v: 19, t: "Y hubo tarde y hubo mañana: cuarto día." },
      { v: 20, t: "Después dijo Dios: «Que las aguas se llenen de multitudes de seres vivientes, y que las aves vuelen sobre la tierra, a lo ancho de la bóveda de los cielos»." },
      { v: 21, t: "Y Dios creó los grandes animales marinos y todo ser viviente que se mueve, de los cuales las aguas están llenas, según su especie, y toda ave con alas según su especie. Y Dios vio que era bueno.",
        n: ["«Grandes animales marinos» traduce taninim (תַּנִּינִם), criaturas enormes del mar; aquí aparece de nuevo el verbo bará (crear)."] },
      { v: 22, t: "Dios los bendijo, diciendo: «Sean fecundos y multiplíquense; llenen las aguas de los mares, y que las aves se multipliquen en la tierra»." },
      { v: 23, t: "Y hubo tarde y hubo mañana: quinto día." },
      { v: 24, t: "Entonces dijo Dios: «Que la tierra produzca seres vivientes según su especie: ganado, animales que se arrastran y animales salvajes, según su especie». Y así fue." },
      { v: 25, t: "Dios hizo los animales salvajes según su especie, el ganado según su especie y todos los animales que se arrastran por el suelo según su especie. Y Dios vio que era bueno." },
      { v: 26, t: "Luego dijo Dios: «Hagamos al ser humano a nuestra imagen, conforme a nuestra semejanza; y que gobierne sobre los peces del mar, sobre las aves de los cielos, sobre el ganado, sobre toda la tierra y sobre todo animal que se arrastra sobre la tierra».",
        n: ["«Ser humano» traduce adam (אָדָם), palabra relacionada con adamá, «tierra, suelo».",
            "«Imagen» (tsélem) y «semejanza» (demut): el ser humano representa a Dios en la creación."] },
      { v: 27, t: "Y Dios creó al ser humano a su imagen; a imagen de Dios lo creó; varón y hembra los creó.",
        n: ["En hebreo este versículo es un pequeño poema de tres líneas, y el verbo bará (crear) se repite tres veces."] },
      { v: 28, t: "Dios los bendijo y les dijo: «Sean fecundos y multiplíquense; llenen la tierra y sométanla; gobiernen sobre los peces del mar, sobre las aves de los cielos y sobre todo ser viviente que se arrastra sobre la tierra»." },
      { v: 29, t: "Y dijo Dios: «Miren, yo les he dado toda planta que da semilla sobre la superficie de toda la tierra, y todo árbol que tiene fruto con semilla; eso les servirá de alimento." },
      { v: 30, t: "Y a todo animal de la tierra, a toda ave de los cielos y a todo lo que se arrastra sobre la tierra, a todo lo que tiene aliento de vida, les doy toda planta verde como alimento». Y así fue.",
        n: ["«Aliento de vida» traduce néfesh jayá (נֶפֶשׁ חַיָּה), literalmente «alma viviente»."] },
      { v: 31, t: "Dios vio todo lo que había hecho, y era muy bueno. Y hubo tarde y hubo mañana: el sexto día.",
        n: ["«Muy bueno» traduce tov meod (טוֹב מְאֹד). Solo el sexto día lleva el artículo en hebreo: «el sexto día», señalando su culminación."] }
    ]
  }
});
