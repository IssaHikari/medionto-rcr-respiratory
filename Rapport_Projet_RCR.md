# Rapport de Projet RCR : Ontologie Médicale Hospitalière des Maladies Respiratoires (inspirée de SNOMED CT)

**Module :** Représentation des Connaissances et Raisonnement (RCR)  
**Thème :** Ontologie médicale pour un hôpital (inspirée de SNOMED CT) : maladies, symptômes, médicaments, organes et raisonnement de diagnostic simple.  
**Domaine d'application :** Pathologies respiratoires en milieu hospitalier (`RespiratoryDiseases.owl`)  
**Date :** Décembre 2026  

---

## Résumé

Ce projet présente la conception, l'implémentation et l'évaluation d'une ontologie médicale hospitalière en **OWL 2 DL** dédiée aux pathologies respiratoires, inspirée des principes hiérarchiques et méréologiques de **SNOMED CT**, accompagnée d'un prototype logiciel complet d'aide au diagnostic clinique (**MediOnto RCR**). À partir d'un noyau initial modélisant la rhinopharyngite aiguë (`AcuteNasopharyngitis`), l'ontologie `RespiratoryDiseases.owl` a été étendue à **105 classes OWL**, **17 propriétés objet**, **8 propriétés de données**, **3 propriétés d'annotation** (`snomedCode`, `icd10Code`, `clinicalGuideline`), **66 individus (ABox)** et **1 972 triplets RDF**, dont **78 concepts alignés sur de véritables identifiants SNOMED CT**.

L'application intègre : (1) un moteur de raisonnement sémantique exploitant la subsomption taxonomique, la méréologie transitive (`partOf`), la chaîne de propriétés `affects o partOf -> affects`, les classes définies (`owl:equivalentClass`) et la vérification des contre-indications médicamenteuses ; (2) une interface Web interactive hors ligne dotée d'un module de triage/diagnostic, d'un explorateur de graphe sémantique et d'une console **SPARQL 1.1** ; (3) un notebook Jupyter reproductible et une cohorte de validation de 10 cas cliniques obtenant **100,0 % de précision Top-1**, **100,0 % de précision de triage** et **2/2 détections de contre-indications**.

---

## Chapitre 1 : Présentation du thème et du domaine d'application

### 1.1 Contexte et problématique hospitalière
Dans un service hospitalier de pneumologie ou d'accueil des urgences, la prise en charge des patients souffrant d'affections respiratoires repose sur l'intégration rapide de données hétérogènes : symptômes rapportés, signes vitaux (température corporelle, saturation en oxygène $\text{SpO}_2$), antécédents ou facteurs de risque, localisation anatomique et compatibilité thérapeutique. Une base de données relationnelle classique stocke ces éléments de manière tabulaire sans en capturer la sémantique médicale implicite (par exemple, qu'une atteinte des alvéoles pulmonaires implique mécaniquement une atteinte des poumons et des voies respiratoires inférieures, ou qu'une allergie à la pénicilline contre-indique l'amoxicilline).

La **Représentation des Connaissances et le Raisonnement (RCR)** via le Web Sémantique (RDF, RDFS, OWL 2 DL, SPARQL) permet de formaliser explicitement ce savoir clinique et d'automatiser des inférences explicables.

### 1.2 Inspiration de SNOMED CT
**SNOMED CT** (*Systematized Nomenclature of Medicine — Clinical Terms*) constitue la terminologie clinique de référence internationale. Elle s'articule autour de hiérarchies poly-hiérarchiques orthogonales reliées par des relations sémantiques formelles (*Finding site*, *Causative agent*, *Part of*, *Associated morphology*). Notre ontologie s'inspire directement de cette philosophie selon trois axes :
1. **Séparation stricte des axes conceptuels** (*Disorder*, *Finding/Symptom*, *Body Structure*, *Pharmaceutical Product*, *Organism*, *Risk Factor*, *Patient*) rendus mutuellement disjoints via `owl:AllDisjointClasses`.
2. **Traçabilité terminologique** par l'ajout des propriétés d'annotation `:snomedCode` (78 concepts annotés avec des codes SNOMED CT réels tels que `82272006` pour la rhinopharyngite aiguë, `385093006` pour la pneumonie communautaire, `195967001` pour l'asthme bronchique) et `:icd10Code` pour les pathologies.
3. **Modélisation méréologique SEP** (*Structure-Entire-Part*) permettant de propager une atteinte d'un sous-organe vers son organe contenant.

### 1.3 Choix et délimitation du domaine d'application
Le travail initial amorcé dans `RespiratoryDiseases.owl` portait sur la rhinopharyngite aiguë (`AcuteNasopharyngitis`), quatre virus respiratoires, huit symptômes initiaux, trois structures nasales et quatre facteurs de risque. Nous avons conservé intégralement ces 26 classes et 4 propriétés initiales tout en élargissant le domaine à **10 pathologies respiratoires hospitalières majeures** couvrant l'ensemble du spectre clinique :
- **Voies respiratoires supérieures :** Rhinopharyngite aiguë (`J00`), Sinusite aiguë (`J01`), Pharyngite / Angine aiguë (`J02`).
- **Voies respiratoires inférieures :** Bronchite aiguë (`J20`), Pneumonie aiguë communautaire (`J18`), Grippe saisonnière (`J10`), COVID-19 (`U07.1`).
- **Pathologies respiratoires chroniques :** Asthme bronchique (`J45`), Bronchopneumopathie chronique obstructive — BPCO (`J44`), Rhinite allergique (`J30`).

---

## Chapitre 2 : Démarche de modélisation et choix techniques

### 2.1 Méthodologie de conception ontologique
La construction de `RespiratoryDiseases.owl` a suivi une démarche itérative inspirée de *Methontology* et du guide *Ontology Development 101* :
1. **Spécification des besoins (Competency Questions)** :
   - *CQ1 :* Quelles pathologies expliquent un ensemble de symptômes et facteurs de risque donnés ?
   - *CQ2 :* Si une pathologie affecte les `Alveoli`, affecte-t-elle automatiquement les `Lungs` et le `LowerRespiratoryTract` ?
   - *CQ3 :* Quelles maladies relèvent d'une étiologie virale ou bactérienne (bon usage des antibiotiques) ?
   - *CQ4 :* Quels patients doivent être classés en urgence respiratoire (`UrgentTriagePatient`) ?
   - *CQ5 :* Quels médicaments recommandés doivent être écartés compte tenu des allergies ou antécédents du patient ?
2. **Conceptualisation TBox** : Structuration des 7 super-classes disjointes, de la taxonomie des symptômes (`UpperAirwaySymptom`, `LowerAirwaySymptom`, `SystemicSymptom`), des agents pathogènes (`Virus` vs `Bacteria` disjoints), des classes médicamenteuses et des structures anatomiques.
3. **Formalisation OWL 2 DL** : Expression des profils cliniques par restrictions existentielles (`owl:someValuesFrom`), ajout d'axiomes de transitivité, d'inverses et de chaînes de propriétés.
4. **Peuplement ABox et vérification** : Création des individus anatomiques canoniques et de 6 dossiers patients hospitaliers, puis validation structurelle et sémantique.

### 2.2 Architecture conceptuelle (TBox) et axiomes logiques

| Axe ontologique | Super-classe | Nb. classes | Exemples de concepts & codes SNOMED CT |
| :--- | :--- | :---: | :--- |
| Maladies | `:Disease` | 19 | `AcuteNasopharyngitis` (`82272006`), `CommunityAcquiredPneumonia` (`385093006`), `BronchialAsthma` (`195967001`), `COPD` (`13645005`), `COVID19` (`1119302008`) |
| Symptômes | `:Symptom` | 23 | `Cough` (`49727002`), `Dyspnea` (`267036007`), `Fever` (`386661006`), `SoreThroat` (`162388002`), `Anosmia` (`44169009`) |
| Médicaments | `:Medication` | 19 | `Amoxicillin` (`372687004`), `Azithromycin` (`387531004`), `Salbutamol` (`372895004`), `Paracetamol` (`387517004`), `Oseltamivir` (`777006006`) |
| Organes | `:AnatomicalStructure` | 16 | `UpperRespiratoryTract` (`40240009`), `Lungs` (`39607008`), `Bronchi` (`955009`), `Alveoli` (`361364000`), `Nasopharynx` (`71836000`) |
| Pathogènes | `:Pathogen` | 12 | `Rhinovirus` (`71248009`), `InfluenzaVirus` (`407479009`), `SARS_CoV_2` (`840533007`), `StreptococcusPneumoniae` (`9861002`) |
| Facteurs de risque | `:RiskFactor` | 11 | `Smoking` (`77176002`), `PenicillinAllergy` (`91936005`), `Childhood`, `ElderlyAge`, `WeakenedImmuneSystem` |
| Dossiers patients | `:Patient` | 5 | `Patient`, `UrgentTriagePatient`, `SuspectedBacterialPatient`, `SuspectedViralUpperPatient`, `SuspectedAsthmaPatient` |

#### Propriétés objet et axiomes avancés
L'ontologie définit **17 propriétés objet**, incluant des relations inverses (`hasSymptom` / `isSymptomOf`, `affects` / `affectedBy`, `causedBy` / `causes`, `treatedBy` / `treats`, `partOf` / `hasPart`), la transitivité (`partOf`, `hasPart`) et l'axiome de chaîne de propriétés OWL 2 :
$$\text{affects} \circ \text{partOf} \sqsubseteq \text{affects}$$
Ainsi, dès lors que `CommunityAcquiredPneumonia` affecte `Alveoli` et que `Alveoli partOf Lungs` et `Lungs partOf LowerRespiratoryTract`, le raisonneur déduit automatiquement l'atteinte des `Lungs`, du `LowerRespiratoryTract` et du `RespiratorySystem`.

#### Classes définies (`owl:equivalentClass`) pour le raisonnement automatique
- `InfectiousDisease` $\equiv \text{Disease} \sqcap \exists \text{causedBy}.\text{Pathogen}$
- `ViralRespiratoryDisease` $\equiv \text{RespiratoryDisease} \sqcap \exists \text{causedBy}.\text{Virus}$
- `BacterialRespiratoryDisease` $\equiv \text{RespiratoryDisease} \sqcap \exists \text{causedBy}.\text{Bacteria}$
- `UpperRespiratoryTractDisease` $\equiv \text{RespiratoryDisease} \sqcap \exists \text{affects}.\text{UpperRespiratoryTract}$
- `LowerRespiratoryTractDisease` $\equiv \text{RespiratoryDisease} \sqcap \exists \text{affects}.\text{LowerRespiratoryTract}$
- `UrgentTriagePatient` $\equiv \text{Patient} \sqcap \exists \text{presentsSymptom}.(\text{Dyspnea} \sqcup \text{ChestPain} \sqcup \text{HighFever})$

#### Propriétés de données, annotations et suivi clinique ABox
Les 8 propriétés de données (`patientName`, `patientAge`, `bodyTemperature`, `oxygenSaturation`, `severityLevel`, `isContagious`, `requiresPrescription`, `typicalDurationDays`), les 3 annotations (`snomedCode`, `icd10Code`, `clinicalGuideline`) ainsi que les relations thérapeutiques et de suivi (`treatsSymptom`, `diagnosedWith`, `prescribedMedication`) sont toutes exploitées :
- Sur les classes de maladies et médicaments via des restrictions `owl:hasValue` (gravité, contagiosité, durée typique, prescription obligatoire) et des annotations `clinicalGuideline`.
- Sur les 6 dossiers patients de l'ABox (`Patient_01_Karim` à `Patient_06_Nadia`), reliés aux individus canoniques `dis_*` et `med_*` via `diagnosedWith` et `prescribedMedication` (par ex. `Azithromycin` et `Paracetamol` prescrits à Nadia Toumi en excluant `Amoxicillin` pour `PenicillinAllergy`).

### 2.3 Choix techniques et stack logicielle
- **Format de sérialisation :** Passage du format OWL/XML initial vers **RDF/XML standard** afin de garantir une compatibilité bidirectionnelle totale entre **Protégé Desktop (HermiT/Pellet)**, **RDFLib (SPARQL 1.1)** et **Owlready2**.
- **Moteur d'inférence hybride Python :** `OntologyManager` (`src/ontology_manager.py`) combine Owlready2 et RDFLib pour calculer en Python pur la fermeture transitive `partOf+`, la propagation `affects o partOf`, la classification `EquivalentClass` et l'exposition d'un endpoint SPARQL 1.1, sans dépendance bloquante au runtime lors du déploiement Web.
- **Moteur diagnostique pondéré et explicable :** `DiagnosticEngine` (`src/diagnostic_engine.py`) associe la subsomption hiérarchique OWL (par ex. `DryCough` $\sqsubseteq$ `Cough`), la pondération clinique des symptômes spécifiques (`Anosmia`, `Wheezing`, `FacialPain`, `Dyspnea`), des règles sur les constantes vitales ($\text{T} \ge 38{,}5^\circ\text{C} \Rightarrow \text{HighFever}$, $\text{SpO}_2 \le 93\% \Rightarrow \text{UrgentTriagePatient}$), l'exploitation des propriétés `treatsSymptom`, `requiresPrescription`, `severityLevel`, `isContagious`, `typicalDurationDays` et `clinicalGuideline`, la proposition d'assertions ABox (`diagnosedWith`, `prescribedMedication`, `severityLevel`) et un module de sécurité médicamenteuse vérifiant `contraindicatedFor`.
- **Interface Web autonome :** Serveur HTTP Python (`src/web_app.py`) et SPA HTML5/Canvas (`static/index.html`) fonctionnant intégralement **hors ligne**.

---

## Chapitre 3 : Présentation des résultats et évaluation

### 3.1 Architecture et couverture de l'ontologie
La figure ci-dessous présente la distribution des 105 classes OWL sur les 7 axes SNOMED CT ainsi que le volume de réponses produit par les 11 requêtes SPARQL hospitalières implémentées dans `src/sparql_queries.py`.

![Métriques de l'ontologie et résultats SPARQL](docs/figures/fig1_ontology_metrics_sparql.png)

### 3.2 Visualisation du graphe sémantique et raisonnement méréologique
L'exploration du sous-graphe centré sur la pneumonie aiguë communautaire et l'asthme bronchique met en évidence le maillage multi-relationnel entre symptômes, organes, pathogènes, facteurs de risque et traitements.

![Sous-graphe sémantique OWL](docs/figures/fig2_knowledge_graph_subgraph.png)

La figure suivante illustre le mécanisme de méréologie anatomique transitive (`partOf`) et la chaîne de propriétés `affects o partOf -> affects` entre les deux grands étages respiratoires.

![Méréologie anatomique transitive et chaîne affects o partOf](docs/figures/fig3_mereology_partof.png)

### 3.3 Exécution des requêtes SPARQL 1.1
Les 11 requêtes prédéfinies démontrent la capacité d'interrogation sémantique de l'ontologie :
- **Q1 (Catalogue maladies & codes SNOMED/CIM-10) :** 16 lignes (incluant les classes mères et les 10 pathologies feuilles).
- **Q2 (Profils cliniques `hasSymptom`) :** 54 paires maladie-symptôme extraites directement des restrictions `owl:Restriction`.
- **Q3 (Virus vs Bactéries) :** 16 associations étiologiques permettant de distinguer les pathologies justifiant une antibiothérapie.
- **Q4 (Médicaments & contre-indications) :** 27 associations thérapeutiques enrichies des alertes `contraindicatedFor`.
- **Q5 (Méréologie `partOf+`) :** 25 relations transitives anatomiques calculées via les *Property Paths* SPARQL 1.1.
- **Q6 (Dossiers patients ABox) :** 6 patients hospitalisés avec constantes vitales et symptômes agrégés (`GROUP_CONCAT`).
- **Q7 (Détection critique $\text{SpO}_2 \le 94\%$ ou $\text{T} \ge 38{,}5^\circ\text{C}$) :** 5 patients prioritaires identifiés.
- **Q8 (Diagnostic différentiel sur `Dyspnea`) :** 12 couples maladie-organe associés à la dyspnée.
- **Q9 (Métadonnées cliniques `owl:hasValue` & `clinicalGuideline`) :** 10 pathologies avec gravité, contagiosité, durée typique et recommandation clinique.
- **Q10 (Médicaments, `treatsSymptom` & `requiresPrescription`) :** 11 médicaments avec statut d'ordonnance et symptômes soulagés.
- **Q11 (Diagnostics posés & prescriptions ABox) :** 6 dossiers patients avec `severityLevel`, `diagnosedWith` et `prescribedMedication`.

### 3.4 Résultats sur la cohorte hospitalière et évaluation quantitative
L'évaluation systématique conduite par `scripts/evaluate_system.py` sur les **10 cas cliniques étiquetés** (`data/patients_hospital.json`) donne les résultats suivants :
- **Précision diagnostique Top-1 :** **100,0 %** (10/10 cas correctement classés en première hypothèse).
- **Précision diagnostique Top-3 :** **100,0 %** (10/10).
- **Précision du triage clinique :** **100,0 %** (10/10).
- **Sécurité médicamenteuse (`contraindicatedFor`) :** **2/2 alertes détectées** (`Amoxicillin` écartée chez Nadia Toumi pour `PenicillinAllergy` au profit d'`Azithromycin` ; `Ibuprofen` écarté chez Mehdi Brahimi pour `PepticUlcerHistory` au profit du `Paracetamol`).

| Cas | Patient | Pathologie attendue | Prédiction Top-1 | Score | Triage | Contrôle sécurité |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| CASE_01 | Karim Benali (68 ans) | `CommunityAcquiredPneumonia` | `CommunityAcquiredPneumonia` | 92,3 % | URGENT | OK |
| CASE_02 | Lina Mansouri (9 ans) | `AcuteNasopharyngitis` | `AcuteNasopharyngitis` | 81,0 % | MODÉRÉ | OK |
| CASE_03 | Yanis Haddad (14 ans) | `BronchialAsthma` | `BronchialAsthma` | 84,6 % | URGENT | OK |
| CASE_04 | Salma Khelifi (34 ans) | `COVID19` | `COVID19` | 76,9 % | URGENT | OK |
| CASE_05 | Omar Ziani (71 ans) | `COPD` | `COPD` | 99,0 % | URGENT | OK |
| CASE_06 | Nadia Toumi (27 ans) | `AcutePharyngitis` | `AcutePharyngitis` | 91,0 % | URGENT | `Amoxicillin` bloquée |
| CASE_07 | Mehdi Brahimi (41 ans) | `AcuteSinusitis` | `AcuteSinusitis` | 91,0 % | MODÉRÉ | `Ibuprofen` bloqué |
| CASE_08 | Samira Boudiaf (52 ans) | `AcuteBronchitis` | `AcuteBronchitis` | 97,0 % | URGENT | OK |
| CASE_09 | Rayan Cherif (29 ans) | `ViralInfluenza` | `ViralInfluenza` | 89,6 % | URGENT | OK |
| CASE_10 | Ines Merabet (22 ans) | `AllergicRhinitis` | `AllergicRhinitis` | 81,7 % | MODÉRÉ | OK |

![Évaluation quantitative du moteur diagnostique](docs/figures/fig4_diagnostic_evaluation.png)

---

## Chapitre 4 : Analyse critique — Limites et perspectives d'amélioration

### 4.1 Limites actuelles
1. **Hypothèse du monde ouvert (OWA) vs raisonnement diagnostique fermé :** OWL 2 DL repose sur l'hypothèse du monde ouvert (*Open World Assumption*), selon laquelle l'absence d'un symptôme dans le dossier patient ne signifie pas son absence clinique réelle. Pour le diagnostic différentiel, notre moteur Python complète donc OWL par une évaluation en monde fermé (*Closed World*) des symptômes présents et absents.
2. **Absence d'incertitude probabiliste native dans OWL 2 DL :** Les restrictions existentielles (`hasSymptom some Fever`) sont booléennes et ne permettent pas d'exprimer nativement la prévalence statistique d'un symptôme. La pondération par spécificité (`SYMPTOM_SPECIFICITY_WEIGHTS`) a dû être implémentée dans la couche Python plutôt que dans l'ontologie.
3. **Couverture clinique ciblée et absence de données paracliniques :** L'ontologie couvre 10 pathologies respiratoires et s'appuie sur les signes cliniques et vitaux, sans intégrer encore d'examens complémentaires (radiographie thoracique, PCR virale, gaz du sang, CRP).
4. **Persistance en mémoire :** Le graphe RDF est chargé en mémoire vive au démarrage du serveur, ce qui convient parfaitement à une ontologie de quelques milliers de triplets mais ne passerait pas à l'échelle d'un entrepôt hospitalier de millions de dossiers patients.

### 4.2 Perspectives d'amélioration
1. **Intégration de logiques probabilistes ou floues (PR-OWL / Fuzzy OWL / Réseaux Bayésiens) :** Coupler l'ontologie OWL à un réseau bayésien ou à des annotations probabilistes pour pondérer les arcs `hasSymptom` selon des données épidémiologiques réelles.
2. **Enrichissement par règles SWRL et examens complémentaires :** Ajouter des règles SWRL (*Semantic Web Rule Language*) pour modéliser des scores cliniques standards (score CURB-65 pour la pneumonie, critère de Centor pour l'angine bactérienne) et intégrer les examens biologiques et radiologiques.
3. **Déploiement sur Triplestore et interopérabilité HL7 FHIR :** Migrer le stockage ABox vers un triplestore dédié (**Ontotext GraphDB** ou **Apache Jena Fuseki**) et connecter les entrées patients à l'API hospitalière standard **HL7 FHIR** (`Condition`, `Observation`, `MedicationRequest`).
4. **Validation médicale par des praticiens :** Soumettre la base de règles et les poids cliniques à une validation par des médecins pneumologues sur des dossiers hospitaliers anonymisés.

---

## Conclusion
Ce projet démontre l'intérêt concret de la modélisation ontologique OWL 2 DL inspirée de SNOMED CT pour l'aide à la décision médicale en milieu hospitalier. L'architecture réalisée — associant une ontologie rigoureuse (`RespiratoryDiseases.owl`), un moteur d'inférence explicable, une interface Web interactive, une console SPARQL et une évaluation quantitative reproductible — constitue un prototype fonctionnel complet, pédagogique et extensible.
