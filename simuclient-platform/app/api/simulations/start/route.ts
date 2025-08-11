import { NextRequest, NextResponse } from "next/server";
import { AgentFactory, MeetingContext, ClientProfile } from "@/lib/ai-agents";

// Données des clients depuis les fichiers JSON
const clientProfiles: Record<string, ClientProfile> = {
  millesima: {
    name: "Millésima",
    sector: "4634Z – commerce de gros (commerce interentreprises) de boissons",
    products: "Vente en ligne de grands vins et champagnes fins (grands crus classés, vins primeurs), achat direct auprès des propriétés, environ 2,5 millions de bouteilles stockées. Fiches produits détaillées (dégustation, millésimes, notes presse), formats rares via la 'Bibliothèque impériale'. Services : conseils œnologiques (7 conseillers), coffrets cadeaux d'affaires sur mesure, événements de dégustation 'Panorama'.",
    news: [
      "Collaboration avec Talan (2022-2023) : intégration IA pour prédiction des ventes et tarification dynamique, portée : 234 000 références produits, 15 000 clients dans 18 pays. Résultat : amélioration gestion des stocks, hausse CA (~70 M€).",
      "Lancement en 2023 d'une gamme de spiritueux haut de gamme (~175 références), avec objectif de diversification.",
      "Ouverture d'une nouvelle boutique à New York (Upper East Side) en février 2024 (1257 2nd Avenue, 5200 sqft)."
    ],
    revenue: "≈55 M€ (exercice 2023)",
    employees: "68 (2023)",
    location: [
      "Siège : Bordeaux (87 quai de Paludate)",
      "USA : Boutique à New York (1257 2nd Avenue, Upper East Side)",
      "France : Saint-Tropez, Millésima La Plage au Cap Ferret"
    ],
    linkedin: [
      "https://www.linkedin.com/in/hortense-bernard-3026519",
      "https://www.linkedin.com/in/philippinedunoyer"
    ],
    talanHistory: "Depuis 2022, collaboration avec Talan sur des projets IA (prédiction des ventes, tarification dynamique), portant sur 234 000 références produits et 15 000 clients dans 18 pays. Objectif : optimisation des stocks et augmentation du CA. Projet d'une durée d'environ 18 mois, résultats positifs et perspectives de poursuite.",
    competitors: [
      "SQLI (refonte e-commerce avec architecture headless, ReactJS + Spring Boot, performance site web)",
      "Sensefuel (moteur de recherche intelligent basé sur IA pour conversion e-commerce)"
    ]
  },
  altyn: {
    name: "ALTYN",
    sector: "Conseil en systèmes et logiciels informatiques",
    products: "Solutions de conseil et d'accompagnement digital, transformation numérique, développement d'applications, cloud computing, cybersécurité",
    news: [
      "Expansion internationale avec ouverture de bureaux en Europe",
      "Développement de solutions IA pour l'industrie 4.0",
      "Partenariat stratégique avec des éditeurs de logiciels"
    ],
    revenue: "≈25 M€",
    employees: "150+",
    location: ["France", "Europe"],
    linkedin: ["https://www.linkedin.com/company/altyn"],
    talanHistory: "Client prospect, première approche commerciale",
    competitors: ["Capgemini", "Accenture", "Atos"]
  },
  bouygues_telecom: {
    name: "Bouygues Telecom",
    sector: "Télécommunications",
    products: "Services de télécommunications fixes et mobiles, fibre optique, 5G, solutions B2B",
    news: [
      "Déploiement accéléré de la fibre optique",
      "Lancement de nouveaux services 5G",
      "Expansion des solutions cloud pour entreprises"
    ],
    revenue: "≈6,5 Md€",
    employees: "10 000+",
    location: ["France", "Europe"],
    linkedin: ["https://www.linkedin.com/company/bouygues-telecom"],
    talanHistory: "Partenariat sur des projets de transformation digitale",
    competitors: ["Orange", "SFR", "Free"]
  },
  bpifrance: {
    name: "BPI France",
    sector: "Finance et investissement",
    products: "Financement, garanties, investissements, accompagnement des entreprises françaises",
    news: [
      "Plan France 2030 : 54 milliards d'euros d'investissements",
      "Accompagnement renforcé des PME et ETI",
      "Nouveaux dispositifs de financement vert"
    ],
    revenue: "≈63 Md€ d'investissements annuels",
    employees: "4 500",
    location: ["France", "International"],
    linkedin: ["https://www.linkedin.com/company/bpifrance"],
    talanHistory: "Collaboration sur des projets d'innovation et de transformation digitale",
    competitors: ["Autres banques d'investissement publiques"]
  },
  distalmotion: {
    name: "Distalmotion",
    sector: "Médical et robotique",
    products: "Robots chirurgicaux, solutions médicales innovantes, technologies de pointe",
    news: [
      "Développement de nouvelles technologies robotiques",
      "Expansion internationale",
      "Partenariats avec des hôpitaux de référence"
    ],
    revenue: "≈15 M€",
    employees: "80+",
    location: ["Suisse", "Europe"],
    linkedin: ["https://www.linkedin.com/company/distalmotion"],
    talanHistory: "Première approche pour projets d'innovation technologique",
    competitors: ["Intuitive Surgical", "Medtronic", "Stryker"]
  }
};

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { clientId, meetingType, projectDescription, userId } = body;

    if (!clientId || !meetingType || !userId) {
      return NextResponse.json(
        { error: "Paramètres manquants" },
        { status: 400 }
      );
    }

    // Récupérer le profil client
    const clientProfile = clientProfiles[clientId];
    if (!clientProfile) {
      return NextResponse.json(
        { error: "Client non trouvé" },
        { status: 404 }
      );
    }

    // Créer le contexte de la réunion
    const meetingContext: MeetingContext = {
      clientName: clientProfile.name,
      meetingType,
      projectDescription: projectDescription || "Projet de collaboration avec Talan",
      clientProfile
    };

    // Créer l'agent digital twin
    const digitalTwinAgent = AgentFactory.createDigitalTwin(meetingContext);

    // Générer le message d'accueil
    const welcomeResponse = await digitalTwinAgent.generateResponse(
      "Bonjour, je suis ravi de vous rencontrer pour cette réunion."
    );

    // Créer la session de simulation
    const simulationId = `sim_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    
    const simulation = {
      id: simulationId,
      userId,
      clientId,
      meetingType,
      projectDescription,
      startTime: new Date().toISOString(),
      status: "active",
      messages: [
        {
          id: 1,
          speaker: "ai",
          text: welcomeResponse.text,
          emotion: welcomeResponse.emotion,
          gesture: welcomeResponse.gesture,
          timestamp: new Date().toISOString()
        }
      ],
      context: meetingContext
    };

    // En production, sauvegarder en base de données
    // await saveSimulation(simulation);

    return NextResponse.json({
      success: true,
      simulationId,
      welcomeMessage: welcomeResponse,
      clientProfile,
      meetingContext
    });

  } catch (error) {
    console.error("Erreur démarrage simulation:", error);
    return NextResponse.json(
      { error: "Erreur interne du serveur" },
      { status: 500 }
    );
  }
}

