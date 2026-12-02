# Comentarios de Flavio Josefo (siglo I d. C.) junto a los versículos de la Biblia.
# Texto griego: edición de B. Niese (1885-1895), vía Perseus Digital Library. Traducción al español propia, fiel al griego.
import json, sys
sys.path.insert(0, "/home/claude/fuentes")
from josefo_griego import pasaje
ANT, GUE = "Antigüedades de los judíos", "La guerra de los judíos"
E = []
def j(refs, obra, libro, s1, s2, titulo, es, nota=""):
    o = "Ant" if obra == ANT else "Guerra"
    E.append({"refs": refs, "obra": obra, "cita": f"{libro}.{s1}" + (f"–{s2}" if s2 and s2 != s1 else ""), "titulo": titulo, "es": es,
              "gr": pasaje(o, libro, s1, s2 or s1), "nota": nota})

j(["genesis.1.1"], ANT, 1, 27, None, "La creación",
  "En el principio creó Dios el cielo y la tierra. Pero como la tierra no se dejaba ver, sino que estaba escondida en una profunda oscuridad, y un espíritu corría sobre ella desde lo alto, Dios mandó que se hiciera la luz.")
j(["genesis.5.27"], ANT, 1, 106, None, "Por qué vivían tanto los antiguos",
  "Porque ellos eran amados por Dios y habían sido hechos por Dios mismo, y su alimento era más adecuado para vivir largo tiempo; con razón vivieron tantos años. Además, por su virtud y por la utilidad de lo que descubrían en astronomía y geometría, Dios les concedió vivir más, porque no habrían podido predecir nada con seguridad si no hubieran vivido seiscientos años: en ese tiempo se completa el gran año.")
j(["genesis.8.4"], ANT, 1, 93, None, "El arca, recordada por otros historiadores",
  "De este diluvio y del arca hacen memoria todos los que escribieron las historias de los pueblos extranjeros, entre ellos Beroso el caldeo, que al contar lo del diluvio dice más o menos así: «Se cuenta que todavía queda una parte de la nave en Armenia, junto al monte de los cordieos, y que algunos se llevan trozos del betún que la cubría; y la gente usa lo que se lleva como amuleto contra los males».")
j(["genesis.11.4"], ANT, 1, 113, 114, "Nimrod y la torre de Babel",
  "Quien los incitó a esta afrenta y desprecio contra Dios fue Nimrod, nieto de Cam, el hijo de Noé, hombre atrevido y de mano fuerte. Los persuadía de que no atribuyeran a Dios su prosperidad, sino que creyeran que era su propio valor el que se la daba; y poco a poco convirtió el gobierno en una tiranía, pensando que solo así apartaría a los hombres del temor de Dios: haciendo que dependieran siempre de su poder. Decía también que se vengaría de Dios si quería inundar otra vez la tierra, porque construiría una torre más alta de lo que el agua pudiera subir, y que vengaría la destrucción de sus antepasados.")
j(["genesis.12.1"], ANT, 1, 155, None, "Abraham anuncia a un solo Dios",
  "Por eso, como había comenzado a pensar con más grandeza que los demás en cuanto a la virtud, decidió renovar y cambiar la idea que todos tenían acerca de Dios. Así, fue el primero que se atrevió a declarar que Dios, creador de todas las cosas, es uno solo, y que si alguna otra cosa contribuye a la felicidad de los hombres, lo hace por mandato de él y no por su propia fuerza.")
j(["genesis.22.9"], ANT, 1, 227, None, "Isaac en el monte",
  "Llevaban consigo todo lo que se necesitaba para el sacrificio, menos la víctima. Isaac, que tenía veinticinco años, estaba preparando el altar y preguntó qué iban a sacrificar si no había víctima. Abraham le dijo que Dios se la daría, porque él es capaz de dar a los hombres en abundancia lo que no tienen y de quitar lo que tienen a los que confían en sus bienes; así que también a él le daría una víctima, si quería mostrarse favorable a su sacrificio.")
j(["deuteronomio.34.5"], ANT, 4, 326, None, "La muerte de Moisés",
  "Mientras se despedía de Eleazar y de Josué y todavía hablaba con ellos, de repente una nube se puso sobre él y desapareció en un valle. Pero él escribió en los libros sagrados que había muerto, por temor a que, por la grandeza de su virtud, se atrevieran a decir que se había ido a Dios.")
j(["1reyes.6.1"], ANT, 8, 61, None, "Cuándo se comenzó el templo de Salomón",
  "Salomón comenzó a construir el templo en el cuarto año de su reinado, en el segundo mes, que los macedonios llaman artemisio y los hebreos iar, quinientos noventa y dos años después de la salida de los israelitas de Egipto, mil veinte años después de la llegada de Abram a Canaán desde Mesopotamia, y mil cuatrocientos cuarenta años después del diluvio.",
  "La Biblia (1 Reyes 6:1) dice 480 años desde la salida de Egipto; Josefo da otra cifra.")
j(["2reyes.2.11"], ANT, 9, 28, None, "Elías desaparece de entre los hombres",
  "En ese tiempo Elías desapareció de entre los hombres, y nadie supo hasta hoy cómo fue su fin. Dejó como discípulo a Eliseo, como ya dijimos. Sobre Elías y sobre Enoc, que vivió antes del diluvio, está escrito en los libros sagrados que desaparecieron, y nadie conoce su muerte.")
j(["jonas.2.10"], ANT, 9, 213, None, "Jonás y el monstruo marino",
  "La tormenta se calmó; y se cuenta que él, tragado por el monstruo marino durante tres días y otras tantas noches, fue arrojado vivo a la orilla del Ponto Euxino, sin ningún daño en su cuerpo.",
  "El Ponto Euxino es el mar Negro. La Biblia solo dice que el pez lo vomitó «en tierra».")
j(["daniel.9.25"], ANT, 10, 267, 268, "Daniel, profeta que fijaba los tiempos",
  "Los libros que escribió y dejó se leen entre nosotros todavía hoy, y por ellos estamos convencidos de que Daniel hablaba con Dios. Porque no solo profetizaba lo que había de venir, como los demás profetas, sino que también fijaba el tiempo en que sucedería. Y mientras los profetas anunciaban males y por eso eran mal vistos por los reyes y por el pueblo, Daniel fue para ellos profeta de cosas buenas: por lo favorable de sus predicciones se ganaba el aprecio de todos, y por su cumplimiento obtenía entre la gente fama de verdadero y, a la vez, de divino.")
j(["isaias.44.28", "esdras.1.2"], ANT, 11, 5, 6, "Ciro lee la profecía de Isaías",
  "Ciro supo esto al leer el libro que Isaías había dejado con su profecía doscientos diez años antes. Porque Isaías dijo en secreto que Dios hablaba así: «Quiero que Ciro, a quien haré rey de muchas y grandes naciones, envíe a mi pueblo a su propia tierra y edifique mi templo». Isaías profetizó esto ciento cuarenta años antes de que el templo fuera destruido. Cuando Ciro lo leyó, admirado del poder divino, le vino un fuerte deseo de cumplir lo que estaba escrito; y llamando a los judíos más distinguidos de Babilonia, les dijo que les permitía volver a su patria y reconstruir la ciudad de Jerusalén y el templo de Dios.")
j(["daniel.8.21"], ANT, 11, 337, None, "Alejandro Magno y el libro de Daniel",
  "Le mostraron el libro de Daniel, en el que se anunciaba que uno de los griegos destruiría el imperio de los persas; y pensando que él era el señalado, se alegró y despidió a la multitud. Al día siguiente los llamó y les dijo que pidieran los regalos que quisieran.",
  "Josefo cuenta que Alejandro Magno visitó Jerusalén y allí le mostraron la profecía de Daniel.")
j(["juan.2.20"], ANT, 15, 380, None, "Herodes reconstruye el templo",
  "En el año dieciocho de su reinado, después de los hechos que ya contamos, Herodes emprendió una obra extraordinaria: reconstruir a su costa el templo de Dios, ampliar su recinto y levantarlo a una altura más digna, pensando que esta sería la más famosa de todas sus obras, como en efecto lo fue, y que bastaría para dejar de él un recuerdo eterno.",
  "El año dieciocho de Herodes corresponde a los años 20–19 a. C.; cuarenta y seis años después se llega a los días de Jesús (Juan 2:20).")
j(["mateo.2.19"], ANT, 17, 191, None, "La muerte de Herodes el Grande",
  "Después de hacer esto, murió cinco días después de haber matado a su hijo Antípatro. Había reinado treinta y cuatro años desde que dio muerte a Antígono, y treinta y siete desde que los romanos lo nombraron rey. Fue un hombre cruel con todos por igual, esclavo de su ira y por encima de la justicia, aunque favorecido por la fortuna como pocos.")
j(["lucas.2.2"], ANT, 18, 1, 2, "El censo de Cirenio (Quirinio)",
  "Cirenio, miembro del senado, que había ejercido los demás cargos y pasando por todos había llegado a cónsul, hombre de gran dignidad, vino a Siria con unos pocos, enviado por César como juez de la nación y para hacer el censo de los bienes. Con él fue enviado Coponio, del orden de los caballeros, para gobernar a los judíos con plena autoridad. Cirenio vino también a Judea, que había sido añadida a Siria, para hacer el censo de sus bienes y liquidar los bienes de Arquelao.",
  "Este censo fue en el año 6 d. C. Cómo se relaciona con el censo de Lucas 2:2 es un tema que los historiadores discuten.")
j(["hechos.5.37"], ANT, 18, 4, None, "Judas el galileo",
  "Pero un tal Judas, gaulanita, de una ciudad llamada Gamala, se unió a Sadoc, un fariseo, y apresuraba al pueblo a la rebelión, diciendo que el censo no traía otra cosa que una esclavitud manifiesta, y exhortando a la nación a reclamar su libertad.",
  "En otros lugares Josefo lo llama «Judas el galileo» (Antigüedades 18.23; Guerra 2.118).")
j(["hechos.23.8", "mateo.22.23"], ANT, 18, 16, None, "Lo que creían los saduceos",
  "La doctrina de los saduceos enseña que las almas desaparecen junto con los cuerpos, y no se preocupan de guardar nada fuera de las leyes; incluso consideran una virtud discutir con los maestros de la sabiduría que siguen.")
j(["mateo.26.3", "juan.11.49"], ANT, 18, 35, None, "Caifás, sumo sacerdote",
  "Tampoco este tuvo el cargo más de un año, y le sucedió José, llamado Caifás. Grato, después de hacer esto, volvió a Roma tras pasar once años en Judea, y le sucedió Poncio Pilato.")
j(["mateo.27.2"], ANT, 18, 55, None, "Poncio Pilato, gobernador de Judea",
  "Pilato, gobernador de Judea, trajo el ejército de Cesarea y lo puso a pasar el invierno en Jerusalén; y quiso abolir las costumbres judías introduciendo en la ciudad los bustos del César que iban en las insignias, aunque nuestra ley nos prohíbe hacer imágenes.")
j(["lucas.23.33"], ANT, 18, 63, 64, "Jesús, según el texto que se conserva de Josefo",
  "Por este tiempo vivió Jesús, un hombre sabio, si es que se le debe llamar hombre; porque hacía obras sorprendentes, era maestro de los hombres que reciben con gusto la verdad, y atrajo a muchos judíos y también a muchos griegos. Él era el Cristo. Y cuando Pilato, por acusación de los hombres principales entre nosotros, lo condenó a la cruz, no dejaron de amarlo los que lo habían amado al principio; porque se les apareció vivo otra vez al tercer día, pues los divinos profetas habían dicho de él estas y otras diez mil maravillas. Y hasta hoy no ha desaparecido la tribu de los cristianos, que de él recibe su nombre.",
  "Así dice este pasaje en todos los manuscritos griegos de Josefo que se conservan (el más antiguo es del siglo XI). La mayoría de los historiadores piensa que Josefo sí escribió aquí sobre Jesús, pero que algunas frases, como «si es que se le debe llamar hombre», «él era el Cristo» y «se les apareció vivo al tercer día», fueron añadidas más tarde por copistas cristianos. En otro pasaje, aceptado casi por todos, Josefo nombra a «Jesús, el llamado Cristo» (ver Gálatas 1:19).")
j(["mateo.14.3", "marcos.6.17"], ANT, 18, 116, 119, "Juan el Bautista",
  "Algunos judíos pensaron que el ejército de Herodes había sido destruido por Dios, que con toda justicia lo castigaba por lo que había hecho a Juan, llamado el Bautista. Porque Herodes lo mató, aunque era un hombre bueno, que mandaba a los judíos practicar la virtud, la justicia unos con otros y la piedad hacia Dios, y así venir al bautismo; porque decía que el bautismo sería agradable a Dios si no lo usaban para obtener el perdón de algunos pecados, sino para la purificación del cuerpo, cuando el alma ya había sido purificada antes por la justicia. Y como otros se juntaban a él, porque se entusiasmaban mucho al oír sus palabras, Herodes temió que su gran influencia sobre la gente los llevara a alguna rebelión, pues parecía que harían todo lo que él les aconsejara; y pensó que era mucho mejor adelantarse y matarlo antes de que surgiera algún levantamiento por causa de él, que arrepentirse después, metido ya en dificultades. Así, por la sospecha de Herodes, Juan fue enviado preso a Maqueronte, la fortaleza que ya mencionamos, y allí lo mataron. Y los judíos pensaron que la destrucción del ejército fue un castigo por él, porque Dios quería castigar a Herodes.")
j(["hechos.12.23"], ANT, 19, 344, 346, "La muerte de Herodes Agripa I",
  "El segundo día de los espectáculos se puso un vestido hecho todo de plata, de un tejido admirable, y entró en el teatro al comenzar el día. Allí, herida la plata por los primeros rayos del sol, resplandecía de un modo maravilloso, con un brillo que causaba temor y escalofrío a los que lo miraban. Enseguida sus aduladores, unos por un lado y otros por otro, comenzaron a gritar palabras que no eran para su bien, llamándolo dios y diciendo: «Sé propicio; si hasta ahora te hemos temido como a un hombre, desde ahora reconocemos que eres superior a la naturaleza mortal». El rey no los reprendió ni rechazó aquella adulación impía. Poco después, al levantar la vista, vio un búho posado sobre una cuerda encima de su cabeza, y entendió enseguida que era mensajero (ángelos) de males, como antes lo había sido de bienes; sintió un dolor que le atravesó el corazón, y de golpe le vino un dolor de vientre muy violento.",
  "Josefo añade (Antigüedades 19.350) que murió cinco días después, a los 54 años. Hechos 12:21-23 cuenta el mismo hecho: el pueblo gritó «¡voz de un dios y no de un hombre!», y un ángel del Señor lo hirió porque no dio la gloria a Dios.")
j(["hechos.11.28"], ANT, 20, 51, None, "El hambre en tiempos de Claudio",
  "Su llegada fue de gran provecho para los habitantes de Jerusalén, porque en aquel tiempo el hambre oprimía la ciudad y muchos morían por falta de lo necesario. La reina Elena envió a algunos de los suyos, unos a Alejandría, para comprar trigo por mucho dinero, y otros a Chipre, para traer un cargamento de higos secos.",
  "Se trata de Elena, reina de Adiabene, convertida al judaísmo. Josefo sitúa esta hambre en tiempos del emperador Claudio, como Hechos 11:28.")
j(["hechos.5.36"], ANT, 20, 97, 98, "Teudas",
  "Siendo Fado procurador de Judea, un mago llamado Teudas convenció a la mayor parte del pueblo de que tomara sus bienes y lo siguiera hasta el río Jordán; porque decía que era profeta y que, con una orden suya, dividiría el río y les daría un paso fácil. Con estas palabras engañó a muchos. Pero Fado no les dejó disfrutar de su locura, sino que envió contra ellos un escuadrón de caballería, que cayó sobre ellos por sorpresa, mató a muchos y tomó vivos a muchos otros; y apresando vivo al mismo Teudas, le cortaron la cabeza y la llevaron a Jerusalén.",
  "Fado gobernó hacia el año 45 d. C.; Gamaliel (Hechos 5:36) habla de un Teudas anterior, y los historiadores discuten si se trata del mismo.")
j(["hechos.24.24"], ANT, 20, 141, 142, "Félix y Drusila",
  "No mucho tiempo después se deshizo el matrimonio de Drusila con Aziz, por esta causa: en el tiempo en que Félix era procurador de Judea, la vio, y como superaba en belleza a todas las mujeres, se enamoró de ella; y le envió a uno de sus amigos, un judío de Chipre llamado Átomo, que se hacía pasar por mago, para persuadirla de que dejara a su marido y se casara con él, prometiéndole hacerla dichosa si no lo despreciaba.")
j(["hechos.21.38"], ANT, 20, 169, 171, "El egipcio que se decía profeta",
  "En este tiempo llegó a Jerusalén uno de Egipto que decía ser profeta, y aconsejaba a la gente común que fuera con él al monte llamado de los Olivos, que está frente a la ciudad, a cinco estadios de distancia; porque decía que desde allí quería mostrarles cómo, a una orden suya, caerían los muros de Jerusalén, y prometía darles entrada por ellos. Cuando Félix lo supo, mandó a los soldados tomar las armas, salió de Jerusalén con muchos jinetes y soldados de a pie, atacó a los que estaban con el egipcio, mató a cuatrocientos y tomó vivos a doscientos. Pero el egipcio mismo escapó de la batalla y desapareció.")
j(["galatas.1.19", "hechos.15.13"], ANT, 20, 200, None, "Jacobo, el hermano de Jesús",
  "Como Anano era de este carácter, pensando que tenía una ocasión oportuna porque Festo había muerto y Albino todavía estaba en camino, reunió el sanedrín de los jueces y llevó ante él al hermano de Jesús, el llamado Cristo, cuyo nombre era Jacobo, y a algunos otros; los acusó de haber violado la ley y los entregó para que fueran apedreados.",
  "Este pasaje es aceptado como auténtico por la gran mayoría de los historiadores. Ocurrió en el año 62 d. C.")
j(["juan.18.13"], ANT, 20, 198, None, "Anás y sus cinco hijos sumos sacerdotes",
  "Dicen que este Anano, el mayor, fue muy afortunado, porque tuvo cinco hijos, y a todos les tocó ser sumos sacerdotes de Dios, después de haber disfrutado él mismo antes de esa dignidad durante mucho tiempo; lo cual no le sucedió a ningún otro de nuestros sumos sacerdotes.",
  "El Anano de Josefo es el Anás de los Evangelios, suegro de Caifás.")
j(["lucas.19.43"], GUE, 5, 508, 509, "Tito rodea Jerusalén con un muro (año 70 d. C.)",
  "El muro tenía treinta y nueve estadios de largo, y por fuera se le añadieron trece fuertes, cuyo contorno sumaba diez estadios. Todo se construyó en tres días, de modo que una obra digna de meses se hizo con una rapidez que no parece creíble.",
  "Jesús había anunciado: «tus enemigos te rodearán con vallado» (Lucas 19:43).")
j(["mateo.24.2"], GUE, 6, 250, None, "El templo arde (año 70 d. C.)",
  "Dios había condenado al fuego aquel templo desde hacía mucho tiempo; y llegó el día fijado por el ciclo de los tiempos, el día diez del mes de loo, el mismo día en que antes había sido quemado por el rey de Babilonia.",
  "El mes de loo corresponde a julio-agosto.")
j(["mateo.3.7"], ANT, 18, 11, None, "Fariseos, saduceos y esenios",
  "Entre los judíos había, desde tiempos muy antiguos, tres escuelas de pensamiento sobre las costumbres de sus padres: la de los esenios, la de los saduceos, y una tercera, la de los llamados fariseos. Ya hablé de ellas en el segundo libro de la Guerra de los judíos, pero ahora también las mencionaré brevemente.")
j(["marcos.7.3"], ANT, 13, 297, None, "La tradición de los ancianos",
  "Ahora quiero explicar que los fariseos transmitieron al pueblo ciertas normas recibidas por sucesión de sus padres, que no están escritas en las leyes de Moisés; y por eso la secta de los saduceos las rechaza, diciendo que solo deben tenerse por normas las que están escritas, y que no hay que guardar las que vienen de la tradición de los padres.")

por_ref = {}
for i, e in enumerate(E):
    for r in e["refs"]: por_ref.setdefault(r, []).append(i)
out = {"fuente": "Flavio Josefo (37–c. 100 d. C.). Texto griego de la edición de B. Niese (1885–1895), Perseus Digital Library (CC BY-SA). Traducción al español: Biblia Rollo y Códice.",
       "c": [{k: v for k, v in e.items() if k != "refs"} for e in E], "ref": por_ref}
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(E), "comentarios;", len(por_ref), "versículos; sin griego:", [e["cita"] for e in E if not e["gr"]])
