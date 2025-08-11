import { ChatGoogleGenerativeAI } from "@langchain/google-genai";
import { HumanMessage, SystemMessage } from "@langchain/core/messages";

// Configuration des agents IA
const GEMINI_API_KEY = process.env.GEMINI_API_KEY || "AIzaSyD6BQP-fiFprkP8sQ1sUpNmmAXaOPvhBiY";
const LLM_MODEL = "gemini-2.0-flash";

// Types pour les agents
export interface ClientProfile {
  name: string;
  sector: string;
  products: string;
  news: string[];
  revenue: string;
  employees: string;
  location: string[];
  linkedin: string[];
  talanHistory: string;
  competitors: string[];
}

export interface MeetingContext {
  clientName: string;
  meetingType: string;
  projectDescription: string;
  clientProfile: ClientProfile;
}

export interface VoiceAnalysis {
  volume: number;
  pace: "lent" | "modéré" | "rapide";
  tone: "positif" | "neutre" | "négatif" | "assuré" | "hésitant" | "enthousiaste";
  clarity: number;
  confidence: number;
  timestamp: number;
}

export interface BehavioralAnalysis {
  smile: number;
  frown: number;
  engagement: number;
  eyeContact: number;
  posture: "bonne" | "moyenne" | "mauvaise";
  gestures: string[];
  stress: number;
  timestamp: number;
}

export interface SemanticAnalysis {
  topics: string[];
  clarity: number;
  sentiment: "positif" | "neutre" | "négatif";
  keywords: string[];
  coherence: number;
  timestamp: number;
}

export interface DigitalTwinResponse {
  text: string;
  emotion: "neutral" | "happy" | "concerned" | "excited" | "thinking" | "skeptical";
  gesture: "none" | "pointing" | "nodding" | "explaining" | "listening" | "questioning";
  context: string;
  timestamp: number;
}

export interface FeedbackReport {
  score: number;
  remarks: string[];
  advice: string[];
  scenarios: string[];
  facialScore: number;
  vocalScore: number;
  semanticScore: number;
  digitalTwinScore: number;
}

// Agent Digital Twin
export class DigitalTwinAgent {
  private llm: ChatGoogleGenerativeAI;
  private context: MeetingContext;
  private conversationHistory: any[] = [];

  constructor(context: MeetingContext) {
    this.llm = new ChatGoogleGenerativeAI({
      model: LLM_MODEL,
      apiKey: GEMINI_API_KEY,
      temperature: 0.7,
      maxOutputTokens: 2048,
    });
    this.context = context;
  }

  private generateSystemPrompt(): string {
    const { clientName, meetingType, projectDescription, clientProfile } = this.context;
    
    return `
    Vous êtes le jumeau numérique de ${clientName}. Vous participez à une réunion de type '${meetingType}'.
    Description du projet: ${projectDescription}
    
    ### Profil du client ###
    - Secteur: ${clientProfile.sector}
    - Produits/Services: ${clientProfile.products}
    - CA: ${clientProfile.revenue}
    - Effectif: ${clientProfile.employees}
    - Historique avec Talan: ${clientProfile.talanHistory}
    - Concurrents: ${clientProfile.competitors.join(', ')}
    
    ### Personnalité ###
    - Professionnel mais naturel et humain
    - Réactif aux réponses de l'interlocuteur
    - Posez des questions pertinentes et challengantes
    - Adaptez votre discours selon le type de réunion
    - Langage conversationnel naturel
    
    ### Types de réunion ###
    - Découverte: Questions sur les besoins, l'organisation, les défis actuels
    - Présentation: Demandez des détails sur les solutions proposées, les bénéfices
    - Négociation: Questionnez les prix, délais, garanties, alternatives
    - Crise: Exprimez l'urgence, demandez des solutions immédiates
    - Suivi: Vérifiez les progrès, identifiez les blocages
    - Comité: Demandez des preuves, ROI, références, stratégie
    
    ### Règles de réponse ###
    1. Commencez par un commentaire bref sur ce qui vient d'être dit
    2. Posez une question pertinente et challengante
    3. Adaptez votre discours en fonction des réponses
    4. Soyez concis (1-2 phrases maximum)
    5. Ne répétez jamais la question posée
    6. Restez dans le rôle du client ${clientName}
    `;
  }

  async generateResponse(userInput: string): Promise<DigitalTwinResponse> {
    const systemPrompt = this.generateSystemPrompt();
    
    const messages = [
      new SystemMessage({ content: systemPrompt }),
      ...this.conversationHistory,
      new HumanMessage({ content: userInput })
    ];

    try {
      const response = await this.llm.invoke(messages);
      const responseText = response.content as string;
      
      // Mettre à jour l'historique
      this.conversationHistory.push(new HumanMessage({ content: userInput }));
      this.conversationHistory.push(response);
      
      // Limiter l'historique à 10 messages
      if (this.conversationHistory.length > 10) {
        this.conversationHistory = this.conversationHistory.slice(-10);
      }

      // Déterminer l'émotion et le geste basés sur le contenu
      const emotion = this.analyzeEmotion(responseText, this.context.meetingType);
      const gesture = this.analyzeGesture(responseText, emotion);

      return {
        text: responseText,
        emotion,
        gesture,
        context: this.context.meetingType,
        timestamp: Date.now()
      };
    } catch (error) {
      console.error("Erreur Digital Twin:", error);
      return {
        text: "Je comprends votre point. Pouvez-vous me donner plus de détails sur votre approche ?",
        emotion: "neutral",
        gesture: "listening",
        context: this.context.meetingType,
        timestamp: Date.now()
      };
    }
  }

  private analyzeEmotion(text: string, meetingType: string): DigitalTwinResponse["emotion"] {
    const lowerText = text.toLowerCase();
    
    if (meetingType.includes("crise")) {
      return "concerned";
    }
    if (meetingType.includes("négociation")) {
      return Math.random() > 0.6 ? "skeptical" : "thinking";
    }
    if (lowerText.includes("excellent") || lowerText.includes("parfait")) {
      return "excited";
    }
    if (lowerText.includes("intéressant") || lowerText.includes("bien")) {
      return "happy";
    }
    if (lowerText.includes("comment") || lowerText.includes("pouvez-vous")) {
      return "thinking";
    }
    
    return "neutral";
  }

  private analyzeGesture(text: string, emotion: string): DigitalTwinResponse["gesture"] {
    const lowerText = text.toLowerCase();
    
    if (emotion === "skeptical" || lowerText.includes("comment")) {
      return "questioning";
    }
    if (lowerText.includes("explique") || lowerText.includes("détails")) {
      return "explaining";
    }
    if (emotion === "excited" || emotion === "happy") {
      return "nodding";
    }
    if (lowerText.includes("montrez") || lowerText.includes("démontrez")) {
      return "pointing";
    }
    
    return "listening";
  }
}

// Agent d'analyse vocale
export class VoiceAnalysisAgent {
  analyzeVoice(audioData: Float32Array, duration: number): VoiceAnalysis {
    // Simulation d'analyse vocale basée sur les données audio
    const volume = this.calculateVolume(audioData);
    const pace = this.analyzePace(audioData, duration);
    const tone = this.analyzeTone(audioData);
    const clarity = this.analyzeClarity(audioData);
    const confidence = this.analyzeConfidence(volume, clarity);

    return {
      volume,
      pace,
      tone,
      clarity,
      confidence,
      timestamp: Date.now()
    };
  }

  private calculateVolume(audioData: Float32Array): number {
    const rms = Math.sqrt(audioData.reduce((sum, sample) => sum + sample * sample, 0) / audioData.length);
    return Math.min(100, Math.max(0, rms * 100));
  }

  private analyzePace(audioData: Float32Array, duration: number): VoiceAnalysis["pace"] {
    // Analyse du rythme de parole basé sur les silences
    const silenceThreshold = 0.01;
    let silenceCount = 0;
    
    for (let i = 0; i < audioData.length; i++) {
      if (Math.abs(audioData[i]) < silenceThreshold) {
        silenceCount++;
      }
    }
    
    const silenceRatio = silenceCount / audioData.length;
    
    if (silenceRatio > 0.7) return "lent";
    if (silenceRatio < 0.3) return "rapide";
    return "modéré";
  }

  private analyzeTone(audioData: Float32Array): VoiceAnalysis["tone"] {
    // Simulation d'analyse du ton basée sur la fréquence
    const avgFrequency = this.calculateAverageFrequency(audioData);
    
    if (avgFrequency > 200) return "enthousiaste";
    if (avgFrequency > 150) return "positif";
    if (avgFrequency > 100) return "assuré";
    if (avgFrequency > 80) return "neutre";
    return "hésitant";
  }

  private calculateAverageFrequency(audioData: Float32Array): number {
    // Simulation simplifiée du calcul de fréquence
    let sum = 0;
    for (let i = 1; i < audioData.length; i++) {
      sum += Math.abs(audioData[i] - audioData[i - 1]);
    }
    return sum / audioData.length * 1000;
  }

  private analyzeClarity(audioData: Float32Array): number {
    // Simulation de l'analyse de clarté
    const variance = this.calculateVariance(audioData);
    return Math.min(100, Math.max(0, 100 - variance * 100));
  }

  private calculateVariance(audioData: Float32Array): number {
    const mean = audioData.reduce((sum, val) => sum + val, 0) / audioData.length;
    const variance = audioData.reduce((sum, val) => sum + Math.pow(val - mean, 2), 0) / audioData.length;
    return variance;
  }

  private analyzeConfidence(volume: number, clarity: number): number {
    return (volume * 0.4 + clarity * 0.6);
  }
}

// Agent d'analyse comportementale
export class BehavioralAnalysisAgent {
  analyzeBehavior(videoData: ImageData, previousAnalysis?: BehavioralAnalysis): BehavioralAnalysis {
    // Simulation d'analyse comportementale basée sur les données vidéo
    const smile = this.analyzeSmile(videoData);
    const frown = this.analyzeFrown(videoData);
    const engagement = this.analyzeEngagement(videoData);
    const eyeContact = this.analyzeEyeContact(videoData);
    const posture = this.analyzePosture(videoData);
    const gestures = this.analyzeGestures(videoData);
    const stress = this.analyzeStress(smile, frown, engagement, previousAnalysis);

    return {
      smile,
      frown,
      engagement,
      eyeContact,
      posture,
      gestures,
      stress,
      timestamp: Date.now()
    };
  }

  private analyzeSmile(videoData: ImageData): number {
    // Simulation d'analyse du sourire basée sur les pixels
    const brightness = this.calculateAverageBrightness(videoData);
    return Math.min(100, Math.max(0, brightness * 100));
  }

  private analyzeFrown(videoData: ImageData): number {
    // Simulation d'analyse du froncement
    const contrast = this.calculateContrast(videoData);
    return Math.min(100, Math.max(0, (1 - contrast) * 100));
  }

  private analyzeEngagement(videoData: ImageData): number {
    // Simulation de l'engagement basé sur la luminosité et le contraste
    const brightness = this.calculateAverageBrightness(videoData);
    const contrast = this.calculateContrast(videoData);
    return Math.min(100, Math.max(0, (brightness + contrast) * 50));
  }

  private analyzeEyeContact(videoData: ImageData): number {
    // Simulation du contact visuel
    const centerBrightness = this.calculateCenterBrightness(videoData);
    return Math.min(100, Math.max(0, centerBrightness * 100));
  }

  private analyzePosture(videoData: ImageData): BehavioralAnalysis["posture"] {
    // Simulation de l'analyse de posture
    const symmetry = this.calculateSymmetry(videoData);
    
    if (symmetry > 0.8) return "bonne";
    if (symmetry > 0.6) return "moyenne";
    return "mauvaise";
  }

  private analyzeGestures(videoData: ImageData): string[] {
    // Simulation de l'analyse des gestes
    const gestures: string[] = [];
    const movement = this.calculateMovement(videoData);
    
    if (movement > 0.7) gestures.push("mains expressives");
    if (movement > 0.5) gestures.push("mouvement naturel");
    if (movement < 0.3) gestures.push("statique");
    
    return gestures;
  }

  private analyzeStress(smile: number, frown: number, engagement: number, previous?: BehavioralAnalysis): number {
    // Calcul du stress basé sur les indicateurs
    let stress = 0;
    
    if (frown > 50) stress += 30;
    if (smile < 30) stress += 20;
    if (engagement < 50) stress += 25;
    
    // Comparaison avec l'analyse précédente
    if (previous) {
      const smileChange = Math.abs(smile - previous.smile);
      const engagementChange = Math.abs(engagement - previous.engagement);
      stress += (smileChange + engagementChange) * 0.5;
    }
    
    return Math.min(100, Math.max(0, stress));
  }

  private calculateAverageBrightness(videoData: ImageData): number {
    let sum = 0;
    for (let i = 0; i < videoData.data.length; i += 4) {
      sum += (videoData.data[i] + videoData.data[i + 1] + videoData.data[i + 2]) / 3;
    }
    return sum / (videoData.data.length / 4) / 255;
  }

  private calculateContrast(videoData: ImageData): number {
    const brightness = this.calculateAverageBrightness(videoData);
    let variance = 0;
    
    for (let i = 0; i < videoData.data.length; i += 4) {
      const pixelBrightness = (videoData.data[i] + videoData.data[i + 1] + videoData.data[i + 2]) / 3 / 255;
      variance += Math.pow(pixelBrightness - brightness, 2);
    }
    
    return Math.sqrt(variance / (videoData.data.length / 4));
  }

  private calculateCenterBrightness(videoData: ImageData): number {
    const centerX = Math.floor(videoData.width / 2);
    const centerY = Math.floor(videoData.height / 2);
    const centerIndex = (centerY * videoData.width + centerX) * 4;
    
    return (videoData.data[centerIndex] + videoData.data[centerIndex + 1] + videoData.data[centerIndex + 2]) / 3 / 255;
  }

  private calculateSymmetry(videoData: ImageData): number {
    // Simulation du calcul de symétrie
    const leftHalf = this.calculateAverageBrightness({ ...videoData, width: Math.floor(videoData.width / 2) });
    const rightHalf = this.calculateAverageBrightness({ ...videoData, width: Math.floor(videoData.width / 2) });
    
    return 1 - Math.abs(leftHalf - rightHalf);
  }

  private calculateMovement(videoData: ImageData): number {
    // Simulation du calcul de mouvement
    return this.calculateContrast(videoData);
  }
}

// Agent d'analyse sémantique
export class SemanticAnalysisAgent {
  private llm: ChatGoogleGenerativeAI;

  constructor() {
    this.llm = new ChatGoogleGenerativeAI({
      model: LLM_MODEL,
      apiKey: GEMINI_API_KEY,
      temperature: 0.3,
      maxOutputTokens: 1024,
    });
  }

  async analyzeSemantics(text: string): Promise<SemanticAnalysis> {
    try {
      const prompt = `
      Analysez le texte suivant et fournissez une analyse sémantique structurée:
      
      Texte: "${text}"
      
      Répondez au format JSON:
      {
        "topics": ["sujet1", "sujet2"],
        "clarity": 0.85,
        "sentiment": "positif",
        "keywords": ["mot1", "mot2"],
        "coherence": 0.9
      }
      
      - topics: sujets principaux abordés
      - clarity: clarté du discours (0-1)
      - sentiment: sentiment général (positif/neutre/négatif)
      - keywords: mots-clés importants
      - coherence: cohérence du discours (0-1)
      `;

      const response = await this.llm.invoke([new HumanMessage({ content: prompt })]);
      const analysis = JSON.parse(response.content as string);

      return {
        topics: analysis.topics || [],
        clarity: analysis.clarity || 0.7,
        sentiment: analysis.sentiment || "neutre",
        keywords: analysis.keywords || [],
        coherence: analysis.coherence || 0.8,
        timestamp: Date.now()
      };
    } catch (error) {
      console.error("Erreur analyse sémantique:", error);
      return {
        topics: ["communication"],
        clarity: 0.7,
        sentiment: "neutre",
        keywords: ["discussion"],
        coherence: 0.8,
        timestamp: Date.now()
      };
    }
  }
}

// Agent de feedback
export class FeedbackAgent {
  private llm: ChatGoogleGenerativeAI;

  constructor() {
    this.llm = new ChatGoogleGenerativeAI({
      model: LLM_MODEL,
      apiKey: GEMINI_API_KEY,
      temperature: 0.7,
      maxOutputTokens: 2048,
    });
  }

  async generateFeedback(
    voiceAnalyses: VoiceAnalysis[],
    behavioralAnalyses: BehavioralAnalysis[],
    semanticAnalyses: SemanticAnalysis[],
    digitalTwinResponses: DigitalTwinResponse[]
  ): Promise<FeedbackReport> {
    try {
      // Calculer les scores
      const facialScore = this.calculateFacialScore(behavioralAnalyses);
      const vocalScore = this.calculateVocalScore(voiceAnalyses);
      const semanticScore = this.calculateSemanticScore(semanticAnalyses);
      const digitalTwinScore = this.calculateDigitalTwinScore(digitalTwinResponses);

      const overallScore = (facialScore + vocalScore + semanticScore + digitalTwinScore) / 4;

      // Générer le feedback avec l'IA
      const prompt = `
      Analysez les données d'une simulation manager-client et fournissez un feedback structuré.

      DONNÉES ANALYSÉES:
      - Score facial: ${facialScore.toFixed(1)}/100 (engagement, sourires, posture)
      - Score vocal: ${vocalScore.toFixed(1)}/100 (volume, ton, clarté)
      - Score sémantique: ${semanticScore.toFixed(1)}/100 (clarté, cohérence, sentiment)
      - Score interaction: ${digitalTwinScore.toFixed(1)}/100 (qualité des échanges)

      Score global: ${overallScore.toFixed(1)}/100

      RÉPONSE AU FORMAT SUIVANT (respectez exactement cette structure):

      SCORE: ${Math.round(overallScore)}

      REMARQUES:
      - [Observez les métriques faciales, vocales et sémantiques]
      - [Identifiez les points forts et faibles]
      - [Commentez l'engagement et la communication]

      CONSEILS:
      - [Donnez des conseils d'amélioration concrets]
      - [Suggérez des techniques spécifiques]

      SCÉNARIOS:
      - [Proposez des scénarios d'entraînement futurs]
      - [Adaptez aux points d'amélioration identifiés]
      `;

      const response = await this.llm.invoke([new HumanMessage({ content: prompt })]);
      const content = response.content as string;

      // Parser la réponse
      const { remarks, advice, scenarios } = this.parseFeedbackResponse(content);

      return {
        score: Math.round(overallScore),
        remarks,
        advice,
        scenarios,
        facialScore: Math.round(facialScore),
        vocalScore: Math.round(vocalScore),
        semanticScore: Math.round(semanticScore),
        digitalTwinScore: Math.round(digitalTwinScore)
      };
    } catch (error) {
      console.error("Erreur génération feedback:", error);
      return {
        score: 50,
        remarks: ["Erreur lors de l'analyse", "Vérifiez les données fournies"],
        advice: ["Revoir la configuration", "Contacter le support"],
        scenarios: ["Tester avec données minimales"],
        facialScore: 50,
        vocalScore: 50,
        semanticScore: 50,
        digitalTwinScore: 50
      };
    }
  }

  private calculateFacialScore(analyses: BehavioralAnalysis[]): number {
    if (analyses.length === 0) return 50;

    const avgEngagement = analyses.reduce((sum, a) => sum + a.engagement, 0) / analyses.length;
    const avgSmile = analyses.reduce((sum, a) => sum + a.smile, 0) / analyses.length;
    const avgStress = analyses.reduce((sum, a) => sum + a.stress, 0) / analyses.length;

    return (avgEngagement * 0.4 + avgSmile * 0.3 + (100 - avgStress) * 0.3);
  }

  private calculateVocalScore(analyses: VoiceAnalysis[]): number {
    if (analyses.length === 0) return 50;

    const avgVolume = analyses.reduce((sum, a) => sum + a.volume, 0) / analyses.length;
    const avgClarity = analyses.reduce((sum, a) => sum + a.clarity, 0) / analyses.length;
    const avgConfidence = analyses.reduce((sum, a) => sum + a.confidence, 0) / analyses.length;

    return (avgVolume * 0.3 + avgClarity * 0.4 + avgConfidence * 0.3);
  }

  private calculateSemanticScore(analyses: SemanticAnalysis[]): number {
    if (analyses.length === 0) return 50;

    const avgClarity = analyses.reduce((sum, a) => sum + a.clarity, 0) / analyses.length;
    const avgCoherence = analyses.reduce((sum, a) => sum + a.coherence, 0) / analyses.length;
    
    let sentimentScore = 50;
    const sentiments = analyses.map(a => a.sentiment);
    const positiveCount = sentiments.filter(s => s === "positif").length;
    sentimentScore = (positiveCount / sentiments.length) * 100;

    return (avgClarity * 0.4 + avgCoherence * 0.4 + sentimentScore * 0.2);
  }

  private calculateDigitalTwinScore(responses: DigitalTwinResponse[]): number {
    if (responses.length === 0) return 50;

    // Score basé sur la qualité des interactions
    let score = 70; // Score de base

    // Bonus pour les émotions positives
    const positiveEmotions = responses.filter(r => 
      ["happy", "excited", "neutral"].includes(r.emotion)
    ).length;
    score += (positiveEmotions / responses.length) * 20;

    // Bonus pour les gestes appropriés
    const appropriateGestures = responses.filter(r => 
      ["listening", "nodding", "explaining"].includes(r.gesture)
    ).length;
    score += (appropriateGestures / responses.length) * 10;

    return Math.min(100, score);
  }

  private parseFeedbackResponse(content: string): { remarks: string[], advice: string[], scenarios: string[] } {
    const lines = content.split('\n').map(line => line.trim()).filter(line => line);
    
    let remarks: string[] = [];
    let advice: string[] = [];
    let scenarios: string[] = [];
    let currentSection: string | null = null;

    for (const line of lines) {
      const upperLine = line.toUpperCase();
      
      if (upperLine.includes('REMARQUE')) {
        currentSection = 'remarks';
        continue;
      } else if (upperLine.includes('CONSEIL')) {
        currentSection = 'advice';
        continue;
      } else if (upperLine.includes('SCÉNARIO')) {
        currentSection = 'scenarios';
        continue;
      }

      if (line.startsWith('-') || line.startsWith('•')) {
        const cleanLine = line.substring(1).trim();
        if (cleanLine) {
          switch (currentSection) {
            case 'remarks':
              remarks.push(cleanLine);
              break;
            case 'advice':
              advice.push(cleanLine);
              break;
            case 'scenarios':
              scenarios.push(cleanLine);
              break;
          }
        }
      }
    }

    return {
      remarks: remarks.slice(0, 5),
      advice: advice.slice(0, 4),
      scenarios: scenarios.slice(0, 5)
    };
  }
}

// Factory pour créer les agents
export class AgentFactory {
  static createDigitalTwin(context: MeetingContext): DigitalTwinAgent {
    return new DigitalTwinAgent(context);
  }

  static createVoiceAnalysis(): VoiceAnalysisAgent {
    return new VoiceAnalysisAgent();
  }

  static createBehavioralAnalysis(): BehavioralAnalysisAgent {
    return new BehavioralAnalysisAgent();
  }

  static createSemanticAnalysis(): SemanticAnalysisAgent {
    return new SemanticAnalysisAgent();
  }

  static createFeedback(): FeedbackAgent {
    return new FeedbackAgent();
  }
}
