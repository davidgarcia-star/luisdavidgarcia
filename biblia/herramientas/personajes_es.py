# Datos en español de los personajes principales: función, reino, reinado, edad que da la Biblia, siglo y reyes de su tiempo.
# en = nombre en Theographic, ref = un versículo donde aparece (para distinguir a los que se llaman igual).
# Fechas aproximadas (cronología de E. R. Thiele para los reyes). a. C. = antes de Cristo.
P = []
def p(en, ref, es, funcion, **k):
    P.append(dict(en=en, ref=ref, es=es, funcion=funcion, **k))

# ---- Antes del diluvio y patriarcas (edades que da la Biblia: Génesis 5, 11, 23, 25, 35, 47, 50)
for en, ref, es, edad, cita in [
    ("Adam", "Gen.5.5", "Adán", 930, "Génesis 5:5"), ("Seth", "Gen.5.8", "Set", 912, "Génesis 5:8"), ("Enosh", "Gen.5.11", "Enós", 905, "Génesis 5:11"),
    ("Kenan", "Gen.5.14", "Cainán", 910, "Génesis 5:14"), ("Mahalalel", "Gen.5.17", "Mahalaleel", 895, "Génesis 5:17"), ("Jared", "Gen.5.20", "Jared", 962, "Génesis 5:20"),
    ("Enoch", "Gen.5.23", "Enoc", 365, "Génesis 5:23 (Dios se lo llevó)"), ("Methuselah", "Gen.5.27", "Matusalén", 969, "Génesis 5:27"), ("Lamech", "Gen.5.31", "Lamec", 777, "Génesis 5:31"),
    ("Noah", "Gen.9.29", "Noé", 950, "Génesis 9:29"), ("Shem", "Gen.11.11", "Sem", 600, "Génesis 11:10-11"), ("Arphaxad", "Gen.11.13", "Arfaxad", 438, "Génesis 11:12-13"),
    ("Shelah", "Gen.11.15", "Sala", 433, "Génesis 11:14-15"), ("Eber", "Gen.11.17", "Heber", 464, "Génesis 11:16-17"), ("Peleg", "Gen.11.19", "Peleg", 239, "Génesis 11:18-19"),
    ("Reu", "Gen.11.21", "Reu", 239, "Génesis 11:20-21"), ("Serug", "Gen.11.23", "Serug", 230, "Génesis 11:22-23"), ("Nahor", "Gen.11.25", "Nacor", 148, "Génesis 11:24-25"),
    ("Terah", "Gen.11.32", "Taré", 205, "Génesis 11:32")]:
    p(en, ref, es, "patriarca antes de Abraham" if edad not in (950,) else "patriarca; construyó el arca", edad=edad, edad_cita=cita, siglo="antes de la historia escrita")
p("Abraham", "Gen.25.7", "Abraham", "patriarca, padre de la fe; Dios hizo pacto con él", edad=175, edad_cita="Génesis 25:7", siglo="c. siglos XXI–XIX a. C.")
p("Sarah", "Gen.23.1", "Sara", "matriarca, esposa de Abraham, madre de Isaac", edad=127, edad_cita="Génesis 23:1")
p("Ishmael", "Gen.25.17", "Ismael", "hijo de Abraham y Agar; padre de doce príncipes", edad=137, edad_cita="Génesis 25:17")
p("Isaac", "Gen.35.28", "Isaac", "patriarca, hijo de la promesa", edad=180, edad_cita="Génesis 35:28")
p("Jacob", "Gen.47.28", "Jacob (Israel)", "patriarca; sus doce hijos son las tribus de Israel", edad=147, edad_cita="Génesis 47:28")
p("Joseph", "Gen.50.26", "José", "hijo de Jacob; gobernador de Egipto", edad=110, edad_cita="Génesis 50:26")
p("Levi", "Exod.6.16", "Leví", "hijo de Jacob; padre de la tribu sacerdotal", edad=137, edad_cita="Éxodo 6:16")
p("Kohath", "Exod.6.18", "Coat", "hijo de Leví", edad=133, edad_cita="Éxodo 6:18")
p("Amram", "Exod.6.20", "Amram", "padre de Moisés, Aarón y María", edad=137, edad_cita="Éxodo 6:20")
p("Moses", "Deut.34.7", "Moisés", "profeta y legislador; sacó a Israel de Egipto", edad=120, edad_cita="Deuteronomio 34:7", siglo="c. siglo XV o XIII a. C.")
p("Aaron", "Num.33.39", "Aarón", "primer sumo sacerdote de Israel", edad=123, edad_cita="Números 33:39")
p("Miriam", "Exod.15.20", "María (hermana de Moisés)", "profetisa")
p("Joshua", "Josh.24.29", "Josué", "líder de Israel después de Moisés; conquistó Canaán", edad=110, edad_cita="Josué 24:29")
p("Caleb", "Josh.14.10", "Caleb", "espía fiel; heredó Hebrón")
p("Job", "Job.42.16", "Job", "hombre justo probado por Dios", edad_cita="Job 42:16 (vivió 140 años después de su prueba)")
p("Phinehas", "Num.25.11", "Finees", "sacerdote, nieto de Aarón")

# ---- Jueces
for en, ref, es, extra in [("Othniel", "Judg.3.9", "Otoniel", "40 años de paz (Jueces 3:11)"), ("Ehud", "Judg.3.15", "Aod", "80 años de paz (Jueces 3:30)"),
    ("Shamgar", "Judg.3.31", "Samgar", ""), ("Deborah", "Judg.4.4", "Débora", "jueza y profetisa; 40 años de paz (Jueces 5:31)"),
    ("Gideon", "Judg.6.11", "Gedeón", "40 años de paz (Jueces 8:28)"), ("Tola", "Judg.10.1", "Tola", "juzgó 23 años (Jueces 10:2)"),
    ("Jair", "Judg.10.3", "Jair", "juzgó 22 años (Jueces 10:3)"), ("Jephthah", "Judg.11.1", "Jefté", "juzgó 6 años (Jueces 12:7)"),
    ("Ibzan", "Judg.12.8", "Ibzán", "juzgó 7 años"), ("Elon", "Judg.12.11", "Elón", "juzgó 10 años"), ("Abdon", "Judg.12.13", "Abdón", "juzgó 8 años"),
    ("Samson", "Judg.15.20", "Sansón", "juzgó 20 años (Jueces 15:20)")]:
    p(en, ref, es, "juez de Israel" + (f" — {extra}" if extra else ""), siglo="c. siglos XIV–XI a. C.")
p("Eli", "1Sam.4.15", "Elí", "sumo sacerdote y juez de Israel; juzgó 40 años", edad=98, edad_cita="1 Samuel 4:15", siglo="siglo XI a. C.")
p("Samuel", "1Sam.7.15", "Samuel", "profeta y último juez de Israel; ungió a Saúl y a David", siglo="siglo XI a. C.", reyes="Saúl y David")
p("Ruth", "Ruth.4.13", "Rut", "moabita, bisabuela del rey David")
p("Boaz", "Ruth.4.13", "Booz", "redentor de Rut; bisabuelo de David")

# ---- Reino unido
p("Saul", "1Sam.10.1", "Saúl", "primer rey de Israel (reino unido)", reino="Israel unido", reinado="c. 1050–1010 a. C.", anios="40 años (Hechos 13:21)")
p("Ish-bosheth", "2Sam.2.10", "Is-boset", "rey de Israel (norte) después de Saúl", reino="Israel", anios="2 años (2 Samuel 2:10)", edad_inicio=40)
p("David", "2Sam.5.4", "David", "rey de Israel (reino unido), salmista; de su linaje viene el Mesías", reino="Israel unido", reinado="c. 1010–970 a. C.", anios="40 años (2 Samuel 5:4)", edad=70, edad_cita="2 Samuel 5:4 (empezó a reinar a los 30 y reinó 40)")
p("Solomon", "1Kgs.11.42", "Salomón", "rey de Israel (reino unido); construyó el templo", reino="Israel unido", reinado="c. 970–931 a. C.", anios="40 años (1 Reyes 11:42)")

# ---- Reyes de Judá (sur)  (edad al empezar, años de reinado)
for en, ref, es, rein, ini, an, cita in [
    ("Rehoboam", "1Kgs.14.21", "Roboam", "c. 931–913 a. C.", 41, "17 años", "1 Reyes 14:21"),
    ("Abijah", "1Kgs.15.1", "Abiam", "c. 913–911 a. C.", None, "3 años", "1 Reyes 15:2"),
    ("Asa", "1Kgs.15.10", "Asa", "c. 911–870 a. C.", None, "41 años", "1 Reyes 15:10"),
    ("Jehoshaphat", "1Kgs.22.42", "Josafat", "c. 872–848 a. C.", 35, "25 años", "1 Reyes 22:42"),
    ("Jehoram", "2Kgs.8.17", "Joram (de Judá)", "c. 848–841 a. C.", 32, "8 años", "2 Reyes 8:17"),
    ("Ahaziah", "2Kgs.8.26", "Ocozías (de Judá)", "c. 841 a. C.", 22, "1 año", "2 Reyes 8:26"),
    ("Athaliah", "2Kgs.11.3", "Atalía (reina)", "c. 841–835 a. C.", None, "6 años", "2 Reyes 11:3"),
    ("Joash", "2Kgs.12.1", "Joás (de Judá)", "c. 835–796 a. C.", 7, "40 años", "2 Reyes 11:21; 12:1"),
    ("Amaziah", "2Kgs.14.2", "Amasías", "c. 796–767 a. C.", 25, "29 años", "2 Reyes 14:2"),
    ("Uzziah", "2Chr.26.3", "Uzías (Azarías)", "c. 792–740 a. C.", 16, "52 años", "2 Crónicas 26:3"),
    ("Jotham", "2Kgs.15.33", "Jotam", "c. 750–732 a. C.", 25, "16 años", "2 Reyes 15:33"),
    ("Ahaz", "2Kgs.16.2", "Acaz", "c. 735–715 a. C.", 20, "16 años", "2 Reyes 16:2"),
    ("Hezekiah", "2Kgs.18.2", "Ezequías", "c. 715–686 a. C.", 25, "29 años", "2 Reyes 18:2"),
    ("Manasseh", "2Kgs.21.1", "Manasés", "c. 697–642 a. C.", 12, "55 años", "2 Reyes 21:1"),
    ("Amon", "2Kgs.21.19", "Amón", "c. 642–640 a. C.", 22, "2 años", "2 Reyes 21:19"),
    ("Josiah", "2Kgs.22.1", "Josías", "c. 640–609 a. C.", 8, "31 años", "2 Reyes 22:1"),
    ("Jehoahaz", "2Kgs.23.31", "Joacaz (de Judá)", "609 a. C.", 23, "3 meses", "2 Reyes 23:31"),
    ("Jehoiakim", "2Kgs.23.36", "Joacim", "c. 609–598 a. C.", 25, "11 años", "2 Reyes 23:36"),
    ("Jehoiachin", "2Kgs.24.8", "Joaquín", "598–597 a. C.", 18, "3 meses", "2 Reyes 24:8"),
    ("Zedekiah", "2Kgs.24.18", "Sedequías", "c. 597–586 a. C.", 21, "11 años", "2 Reyes 24:18")]:
    d = dict(reino="Judá (reino del sur)", reinado=rein, anios=f"{an} ({cita})")
    if ini is not None: d["edad_inicio"] = ini
    p(en, ref, es, "rey de Judá (reino del sur)" if es != "Atalía (reina)" else "reina de Judá (reino del sur)", **d)

# ---- Reyes de Israel (norte)
for en, ref, es, rein, an, cita in [
    ("Jeroboam", "1Kgs.14.20", "Jeroboam I", "c. 931–910 a. C.", "22 años", "1 Reyes 14:20"),
    ("Nadab", "1Kgs.15.25", "Nadab", "c. 910–909 a. C.", "2 años", "1 Reyes 15:25"),
    ("Baasha", "1Kgs.15.33", "Baasa", "c. 909–886 a. C.", "24 años", "1 Reyes 15:33"),
    ("Elah", "1Kgs.16.8", "Ela", "c. 886–885 a. C.", "2 años", "1 Reyes 16:8"),
    ("Zimri", "1Kgs.16.15", "Zimri", "885 a. C.", "7 días", "1 Reyes 16:15"),
    ("Omri", "1Kgs.16.23", "Omri", "c. 885–874 a. C.", "12 años", "1 Reyes 16:23"),
    ("Ahab", "1Kgs.16.29", "Acab", "c. 874–853 a. C.", "22 años", "1 Reyes 16:29"),
    ("Ahaziah", "1Kgs.22.51", "Ocozías (de Israel)", "c. 853–852 a. C.", "2 años", "1 Reyes 22:51"),
    ("Jehoram", "2Kgs.3.1", "Joram (de Israel)", "c. 852–841 a. C.", "12 años", "2 Reyes 3:1"),
    ("Jehu", "2Kgs.10.36", "Jehú", "c. 841–814 a. C.", "28 años", "2 Reyes 10:36"),
    ("Jehoahaz", "2Kgs.13.1", "Joacaz (de Israel)", "c. 814–798 a. C.", "17 años", "2 Reyes 13:1"),
    ("Jehoash", "2Kgs.13.10", "Joás (de Israel)", "c. 798–782 a. C.", "16 años", "2 Reyes 13:10"),
    ("Jeroboam", "2Kgs.14.23", "Jeroboam II", "c. 793–753 a. C.", "41 años", "2 Reyes 14:23"),
    ("Zechariah", "2Kgs.15.8", "Zacarías (rey de Israel)", "753 a. C.", "6 meses", "2 Reyes 15:8"),
    ("Shallum", "2Kgs.15.13", "Salum", "752 a. C.", "1 mes", "2 Reyes 15:13"),
    ("Menahem", "2Kgs.15.17", "Manahem", "c. 752–742 a. C.", "10 años", "2 Reyes 15:17"),
    ("Pekahiah", "2Kgs.15.23", "Pekaía", "c. 742–740 a. C.", "2 años", "2 Reyes 15:23"),
    ("Pekah", "2Kgs.15.27", "Peka", "c. 752–732 a. C.", "20 años", "2 Reyes 15:27"),
    ("Hoshea", "2Kgs.17.1", "Oseas (rey de Israel)", "c. 732–722 a. C.", "9 años", "2 Reyes 17:1")]:
    p(en, ref, es, "rey de Israel (reino del norte)", reino="Israel (reino del norte)", reinado=rein, anios=f"{an} ({cita})")

# ---- Profetas (siglo y reyes de su tiempo)
for en, ref, es, siglo, reyes, cita in [
    ("Nathan", "2Sam.12.1", "Natán", "siglo X a. C.", "David y Salomón", "2 Samuel 7; 12"),
    ("Gad", "1Sam.22.5", "Gad (el vidente)", "siglo X a. C.", "David", "2 Samuel 24:11"),
    ("Ahijah", "1Kgs.11.29", "Ahías silonita", "siglo X a. C.", "Salomón y Jeroboam I", "1 Reyes 11:29"),
    ("Elijah", "1Kgs.17.1", "Elías", "siglo IX a. C.", "Acab y Ocozías, reyes de Israel", "1 Reyes 17–2 Reyes 2"),
    ("Elisha", "2Kgs.2.15", "Eliseo", "siglo IX a. C.", "Joram, Jehú, Joacaz y Joás, reyes de Israel", "2 Reyes 2–13"),
    ("Micaiah", "1Kgs.22.8", "Micaías hijo de Imla", "siglo IX a. C.", "Acab (Israel) y Josafat (Judá)", "1 Reyes 22"),
    ("Jonah", "Jonah.1.1", "Jonás", "siglo VIII a. C.", "Jeroboam II, rey de Israel", "2 Reyes 14:25"),
    ("Amos", "Amos.1.1", "Amós", "siglo VIII a. C.", "Uzías (Judá) y Jeroboam II (Israel)", "Amós 1:1"),
    ("Hosea", "Hos.1.1", "Oseas (profeta)", "siglo VIII a. C.", "Uzías, Jotam, Acaz y Ezequías (Judá); Jeroboam II (Israel)", "Oseas 1:1"),
    ("Isaiah", "Isa.1.1", "Isaías", "siglo VIII a. C.", "Uzías, Jotam, Acaz y Ezequías, reyes de Judá", "Isaías 1:1"),
    ("Micah", "Mic.1.1", "Miqueas", "siglo VIII a. C.", "Jotam, Acaz y Ezequías, reyes de Judá", "Miqueas 1:1"),
    ("Joel", "Joel.1.1", "Joel", "fecha incierta (quizá siglo IX o V a. C.)", "", "Joel 1:1"),
    ("Nahum", "Nah.1.1", "Nahúm", "siglo VII a. C. (entre 663 y 612)", "probablemente Manasés o Josías", "Nahúm 1:1"),
    ("Zephaniah", "Zeph.1.1", "Sofonías", "siglo VII a. C.", "Josías, rey de Judá", "Sofonías 1:1"),
    ("Habakkuk", "Hab.1.1", "Habacuc", "finales del siglo VII a. C.", "probablemente Joacim, rey de Judá", "Habacuc 1:1"),
    ("Huldah", "2Kgs.22.14", "Hulda (profetisa)", "siglo VII a. C.", "Josías, rey de Judá", "2 Reyes 22:14"),
    ("Jeremiah", "Jer.1.1", "Jeremías", "siglos VII–VI a. C.", "Josías, Joacim y Sedequías, reyes de Judá", "Jeremías 1:2-3"),
    ("Ezekiel", "Ezek.1.3", "Ezequiel", "siglo VI a. C.", "en el exilio, desde el cautiverio del rey Joaquín", "Ezequiel 1:2-3"),
    ("Daniel", "Dan.1.6", "Daniel", "siglo VI a. C.", "Nabucodonosor, Belsasar, Darío el medo y Ciro", "Daniel 1:1; 5; 6; 10:1"),
    ("Obadiah", "Obad.1.1", "Abdías", "siglo VI a. C. (probablemente después de 586)", "", "Abdías 1"),
    ("Haggai", "Hag.1.1", "Hageo", "siglo VI a. C. (520 a. C.)", "Darío I, rey de Persia", "Hageo 1:1"),
    ("Zechariah", "Zech.1.1", "Zacarías (profeta)", "siglo VI a. C. (520–518 a. C.)", "Darío I, rey de Persia", "Zacarías 1:1"),
    ("Malachi", "Mal.1.1", "Malaquías", "siglo V a. C.", "época persa", "Malaquías 1:1"),
    ("John", "Luke.3.2", "Juan el Bautista", "siglo I d. C.", "Tiberio César; Herodes Antipas", "Lucas 3:1-2"),
    ("Agabus", "Acts.11.28", "Agabo", "siglo I d. C.", "Claudio César", "Hechos 11:28")]:
    p(en, ref, es, "profeta" if "profetisa" not in es else "profetisa", siglo=siglo, reyes=reyes, cita=cita)

# ---- Sacerdotes y otros
p("Jehoiada", "2Chr.24.15", "Joiada", "sumo sacerdote; protegió al rey Joás", edad=130, edad_cita="2 Crónicas 24:15")
p("Ezra", "Ezra.7.6", "Esdras", "sacerdote y escriba; restauró la ley tras el exilio", siglo="siglo V a. C.", reyes="Artajerjes, rey de Persia")
p("Nehemiah", "Neh.1.1", "Nehemías", "gobernador de Judá; reconstruyó los muros de Jerusalén", siglo="siglo V a. C.", reyes="Artajerjes, rey de Persia")
p("Esther", "Esth.2.17", "Ester", "reina de Persia; salvó a su pueblo", siglo="siglo V a. C.", reyes="Asuero (Jerjes I)")
p("Mordecai", "Esth.2.5", "Mardoqueo", "primo de Ester; segundo después del rey", siglo="siglo V a. C.", reyes="Asuero (Jerjes I)")
p("Zerubbabel", "Ezra.3.2", "Zorobabel", "gobernador de Judá; reconstruyó el templo", siglo="siglo VI a. C.", reyes="Ciro y Darío I")

# ---- Nuevo Testamento
p("Jesus", "Matt.1.16", "Jesús", "el Mesías, Hijo de Dios", siglo="siglo I d. C.", reyes="Augusto y Tiberio César; Herodes el Grande, Herodes Antipas")
p("Mary", "Matt.1.16", "María (madre de Jesús)", "madre de Jesús")
p("Joseph", "Matt.1.16", "José (esposo de María)", "carpintero, esposo de María")
for en, ref, es in [("Simon", "Matt.10.2", "Pedro (Simón Pedro)"), ("Andrew", "Matt.10.2", "Andrés"), ("James", "Matt.10.2", "Jacobo hijo de Zebedeo"), ("John", "Matt.10.2", "Juan (apóstol)"),
    ("Philip", "Matt.10.3", "Felipe"), ("Bartholomew", "Matt.10.3", "Bartolomé"), ("Thomas", "Matt.10.3", "Tomás"), ("Matthew", "Matt.10.3", "Mateo"),
    ("James", "Matt.10.3", "Jacobo hijo de Alfeo"), ("Thaddaeus", "Matt.10.3", "Tadeo (Judas hijo de Jacobo)"), ("Simon", "Matt.10.4", "Simón el cananista"),
    ("Judas", "Matt.10.4", "Judas Iscariote"), ("Matthias", "Acts.1.26", "Matías")]:
    p(en, ref, es, "apóstol de Jesús", siglo="siglo I d. C.")
p("Paul", "Acts.13.9", "Pablo (Saulo)", "apóstol a los gentiles; escribió 13 cartas del Nuevo Testamento", siglo="siglo I d. C.", reyes="Claudio y Nerón, emperadores")
