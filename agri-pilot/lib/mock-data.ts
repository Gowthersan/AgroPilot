import { images } from "@/lib/assets";
import type { AssistantMessage, Crop, DiagnosisResult, Disease, TimelineEvent, WeatherInsight } from "@/types";

export const weatherInsight: WeatherInsight = {
  city: "Libreville",
  temperature: 27,
  humidity: "Humidite elevee",
  risk: "Pluie possible dans 3 h",
  advice: "Evitez les traitements foliaires avant la pluie et surveillez les jeunes feuilles.",
};

export const crops: Crop[] = [
  {
    id: "manioc-akanda",
    name: "Manioc",
    variety: "Boutures locales",
    plot: "Parcelle Akanda",
    location: "Akanda",
    soil: "Sablo-limoneux",
    growthStage: "Croissance vegetative",
    healthScore: 64,
    status: "risk",
    lastAnalysis: "Aujourd'hui, 08:20",
    imageUrl: images.cassava,
    recommendations: ["Isoler les plants atteints", "Surveiller les jeunes feuilles", "Eviter les boutures suspectes"],
  },
  {
    id: "tomate-serre-1",
    name: "Tomate",
    variety: "Roma",
    plot: "Serre 1",
    location: "Ntoum",
    soil: "Terre enrichie",
    growthStage: "Floraison",
    healthScore: 76,
    status: "watch",
    lastAnalysis: "Hier, 17:10",
    imageUrl: images.tomato,
    recommendations: ["Aeration de la serre", "Limiter l'arrosage du soir", "Observer les taches brunes"],
  },
  {
    id: "bananier-essassa",
    name: "Bananier",
    variety: "Plantain",
    plot: "Jardin Essassa",
    location: "Essassa",
    soil: "Argilo-limoneux",
    growthStage: "Reprise",
    healthScore: 88,
    status: "healthy",
    lastAnalysis: "Il y a 2 jours",
    imageUrl: images.banana,
    recommendations: ["Maintenir le paillage", "Planifier fertilisation douce"],
  },
  {
    id: "piment-test",
    name: "Piment",
    variety: "Antillais",
    plot: "Parcelle test",
    location: "Franceville",
    soil: "Ferralitique",
    growthStage: "Fructification",
    healthScore: 72,
    status: "watch",
    lastAnalysis: "Il y a 4 jours",
    imageUrl: images.pepper,
    recommendations: ["Verifier stress hydrique", "Observer attaques de chenilles"],
  },
];

export const diseases: Disease[] = [
  {
    id: "cassava-mosaic",
    name: "Mosaique du manioc",
    scientificName: "Cassava mosaic virus",
    risk: "critical",
    crops: ["Manioc"],
    imageUrl: images.leafDisease,
    description: "Maladie virale provoquant des motifs jaunes irreguliers et une baisse de vigueur.",
    symptoms: ["Jaunissement en mosaique", "Feuilles deformees", "Ralentissement de croissance"],
    causes: ["Boutures infectees", "Mouches blanches", "Propagation entre parcelles"],
    prevention: ["Utiliser des boutures saines", "Arracher les plants tres atteints", "Observer les jeunes feuilles"],
  },
  {
    id: "tomato-mildew",
    name: "Mildiou tomate",
    scientificName: "Phytophthora infestans",
    risk: "risk",
    crops: ["Tomate"],
    imageUrl: images.tomato,
    description: "Risque eleve en conditions humides avec taches sombres sur feuilles et fruits.",
    symptoms: ["Taches brunes", "Feuilles molles", "Duvet clair sous feuille"],
    causes: ["Humidite prolongee", "Manque d'aeration", "Eclaboussures de sol"],
    prevention: ["Espacer les plants", "Arroser au pied", "Eviter traitements avant pluie"],
  },
  {
    id: "fall-armyworm",
    name: "Chenilles legionnaires",
    scientificName: "Spodoptera frugiperda",
    risk: "risk",
    crops: ["Mais", "Piment", "Aubergine"],
    imageUrl: images.field,
    description: "Ravageur pouvant perforer feuilles et jeunes pousses en quelques jours.",
    symptoms: ["Trous sur feuilles", "Excrements noirs", "Jeunes pousses abimees"],
    causes: ["Pression ravageur saisonniere", "Parcelles proches non traitees"],
    prevention: ["Inspection hebdomadaire", "Retrait manuel precoce", "Pieges de surveillance"],
  },
  {
    id: "nitrogen-deficiency",
    name: "Carence azote",
    scientificName: "Nutrient deficiency",
    risk: "watch",
    crops: ["Cacao", "Taro", "Igname"],
    imageUrl: images.healthyLeaf,
    description: "Feuilles pales et croissance lente lorsque l'azote disponible devient insuffisant.",
    symptoms: ["Feuilles vert pale", "Croissance lente", "Tiges fines"],
    causes: ["Sol pauvre", "Lessivage apres pluie", "Fertilisation insuffisante"],
    prevention: ["Apport organique", "Paillage", "Analyse du sol si possible"],
  },
];

export const sickDiagnosis: DiagnosisResult = {
  id: "diagnosis-sick",
  variant: "sick",
  cropName: "Manioc",
  issue: "Suspicion de mosaique du manioc",
  score: 64,
  confidence: 78,
  badge: "Risque modere",
  imageUrl: images.leafDisease,
  symptoms: ["Jaunissement irregulier", "Deformation legere", "Motifs en mosaique"],
  recommendations: ["Isoler les plants fortement atteints", "Eviter les boutures infectees", "Surveiller les jeunes feuilles", "Contacter un technicien si propagation"],
};

export const healthyDiagnosis: DiagnosisResult = {
  id: "diagnosis-healthy",
  variant: "healthy",
  cropName: "Bananier",
  issue: "Culture en bon etat",
  score: 91,
  confidence: 86,
  badge: "Culture en bon etat",
  imageUrl: images.healthyLeaf,
  symptoms: ["Feuillage dense", "Couleur homogene", "Aucun stress visible"],
  recommendations: ["Maintenir le paillage", "Planifier un rappel d'arrosage", "Observer apres fortes pluies"],
};

export const cropTimeline: TimelineEvent[] = [
  { id: "1", date: "08 JAN", title: "Plant ajoute", description: "Manioc plante sur la parcelle Akanda.", tone: "healthy" },
  { id: "2", date: "25 JAN", title: "Diagnostic effectue", description: "Suspicion de mosaique detectee.", tone: "risk" },
  { id: "3", date: "04 FEV", title: "Traitement recommande", description: "Isolement des plants atteints.", tone: "watch" },
  { id: "4", date: "22 FEV", title: "Rappel planifie", description: "Controle des jeunes feuilles.", tone: "info" },
];

export const assistantSeedMessages: AssistantMessage[] = [
  {
    id: "welcome",
    role: "assistant",
    content:
      "Bonjour. Je peux expliquer votre dernier diagnostic, comparer des symptômes ou vous aider à préparer une action terrain. Décrivez simplement ce que vous observez.",
  },
];
